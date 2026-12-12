#!/usr/bin/env python3
"""
Standalone zero-dependency verifier for BLS12-381 (Fp 381-bit, Fr 255-bit) and
BN254 / alt_bn128 (Fp 254-bit, Fr 254-bit) zero-NOT {AND, XOR, XNOR} canonical
prime-field Boolean circuits.

Checks on all 39 circuits in circuits/index.json:
  1. Strict SLP syntax, basis restricted to {AND, XOR, XNOR} (0 NOT gates),
     topological acyclicity, and 0 dead gates.
  2. Exact parity of AND/XOR/XNOR/total gates, gate depth, and AND-depth against
     both circuits/index.json and the filename metric tags.
  3. Bit-parallel functional equivalence against Python exact big-integer
     modular arithmetic over boundary grids + deterministic random canonical
     field elements in [0, p - 1], plus bit-for-bit min_and === min_ad parity.
  4. Negative control: flipping the final gate in every circuit triggers failure.
"""
import json
import os
import random
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
ALLOWED_OPS = {"AND", "XOR", "XNOR"}
TAG_RE = re.compile(r"_a(\d+)_ad(\d+)_g(\d+)_gd(\d+)\.slp$")

MODULI = {
    "bn254_fp":     (254, 21888242871839275222246405745257275088696311157297823662689037894645226208583),
    "bn254_fr":     (254, 21888242871839275222246405745257275088548364400416034343698204186575808495617),
    "bls12_381_fr": (255, 52435875175126190479447740508185965837690552500527637822603658699938581184513),
    "bls12_381_fp": (381, 4002409555221667393417789825735904156556882819939007885332058136124031650490837864442687629129015664037894272559787),
}


def parse_and_check_slp(path):
    ins = outs = None
    gates = []
    with open(path, "r", encoding="utf-8") as f:
        for lineno, raw in enumerate(f, 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("Inputs:"):
                ins = line.split()[1:]
            elif line.startswith("Outputs:"):
                outs = line.split()[1:]
            else:
                parts = line.split()
                if len(parts) != 4:
                    raise ValueError(f"{path}:{lineno}: malformed gate: {line}")
                op, out, a, b = parts
                if op not in ALLOWED_OPS:
                    raise ValueError(f"{path}:{lineno}: disallowed op {op!r}")
                gates.append((op, out, a, b))
    if ins is None or outs is None:
        raise ValueError(f"{path}: missing Inputs/Outputs header")

    gd = {w: 0 for w in ins}
    ad = {w: 0 for w in ins}
    used = set(outs)
    counts = {"AND": 0, "XOR": 0, "XNOR": 0}
    idx_map = {w: i for i, w in enumerate(ins)}
    g_idx = []

    for op, out, a, b in gates:
        if out in gd:
            raise ValueError(f"{path}: duplicate wire {out}")
        if a not in gd or b not in gd:
            raise ValueError(f"{path}: undefined operand in {op} {out} {a} {b}")
        counts[op] += 1
        gd[out] = max(gd[a], gd[b]) + 1
        ad[out] = max(ad[a], ad[b]) + (1 if op == "AND" else 0)
        idx_map[out] = len(idx_map)
        g_idx.append((op, idx_map[out], idx_map[a], idx_map[b]))

    for _, out, a, b in reversed(gates):
        if out in used:
            used.add(a)
            used.add(b)
    dead = sum(1 for _, out, _, _ in gates if out not in used)
    if dead != 0:
        raise ValueError(f"{path}: found {dead} dead gates")

    stats = {
        "inputs": len(ins),
        "outputs": len(outs),
        "and": counts["AND"],
        "xor": counts["XOR"],
        "xnor": counts["XNOR"],
        "total_gates": len(gates),
        "gate_depth": max((gd[o] for o in outs), default=0),
        "and_depth": max((ad[o] for o in outs), default=0),
    }
    return len(ins), [idx_map[o] for o in outs], g_idx, stats


def eval_batch(n_in, out_idx, g_idx, vecs):
    n = len(vecs)
    ones = (1 << n) - 1
    vals = [0] * (n_in + len(g_idx))
    for bit in range(n_in):
        acc = 0
        for k, v in enumerate(vecs):
            if (v >> bit) & 1:
                acc |= 1 << k
        vals[bit] = acc
    for op, oi, ai, bi in g_idx:
        va, vb = vals[ai], vals[bi]
        if op == "AND":
            vals[oi] = va & vb
        elif op == "XOR":
            vals[oi] = va ^ vb
        else:
            vals[oi] = (va ^ vb) ^ ones
    res = [0] * n
    for bit, oi in enumerate(out_idx):
        w = vals[oi]
        for k in range(n):
            if (w >> k) & 1:
                res[k] |= 1 << bit
    return res


def make_vecs(p, k, rng, n_bin=128, n_un=128):
    edges = [0, 1, 2, 3, p - 1, p - 2, p - 3, p // 2, (p + 1) // 2, 1 << (k - 2)]
    isq = int(p ** 0.5)
    for d in (-1, 0, 1):
        if 0 <= isq + d < p:
            edges.append(isq + d)
    edges = [x % p for x in edges]
    v_un = list(edges) + [rng.randrange(p) for _ in range(n_un - len(edges))]
    b_edges = [
        (0, 0), (0, 1), (1, 0), (1, 1), (0, p - 1), (p - 1, 0),
        (1, p - 1), (p - 1, 1), (p - 1, p - 1), (p - 1, p - 2), (p - 2, p - 2),
        (p // 2, p // 2), (p // 2, (p + 1) // 2), (p - 1, 2), (2, p - 1),
    ]
    b_pairs = b_edges + [(rng.randrange(p), rng.randrange(p)) for _ in range(n_bin - len(b_edges))]
    v_bin = [a | (b << k) for a, b in b_pairs]
    return v_un, b_pairs, v_bin


def main():
    with open(os.path.join(ROOT, "circuits", "index.json"), "r", encoding="utf-8") as f:
        index = json.load(f)

    rng = random.Random(20261212)
    vec_cache = {}
    for fid, (k, p) in MODULI.items():
        vec_cache[fid] = make_vecs(p, k, rng, n_bin=128, n_un=128)

    by_key = {}
    for rec in index:
        rel = rec["file"]
        full = os.path.join(ROOT, rel)
        n_in, out_idx, g_idx, st = parse_and_check_slp(full)
        for key in ("inputs", "outputs", "and", "xor", "xnor", "total_gates", "gate_depth", "and_depth"):
            if st[key] != rec[key]:
                raise AssertionError(f"{rel}: stat mismatch on {key}")
        m = TAG_RE.search(rel)
        if not m or tuple(map(int, m.groups())) != (st["and"], st["and_depth"], st["total_gates"], st["gate_depth"]):
            raise AssertionError(f"{rel}: filename tag mismatch")

        fid = rec["field"]
        op = rec["operation"]
        k, p = MODULI[fid]
        v_un, b_pairs, v_bin = vec_cache[fid]

        if op in ("modneg", "modsqr"):
            in_v = v_un
            exp_v = [(-a) % p for a in v_un] if op == "modneg" else [(a * a) % p for a in v_un]
        else:
            in_v = v_bin
            if op == "modadd":
                exp_v = [(a + b) % p for a, b in b_pairs]
            elif op == "modsub":
                exp_v = [(a - b) % p for a, b in b_pairs]
            else:
                exp_v = [(a * b) % p for a, b in b_pairs]

        got = eval_batch(n_in, out_idx, g_idx, in_v)
        for i, (g, e) in enumerate(zip(got, exp_v)):
            if g != e:
                raise AssertionError(f"{rel}: vector {i} mismatch got={g} exp={e}")

        by_key.setdefault((fid, op), []).append((rec["profile"], got))

        mut = list(g_idx)
        mop, oi, ai, bi = mut[-1]
        mut[-1] = ("XNOR" if mop == "XOR" else "XOR", oi, ai, bi)
        if eval_batch(n_in, out_idx, mut, in_v[:32]) == got[:32]:
            raise AssertionError(f"{rel}: negative mutation control failed")

        print(
            f"[PASS] {rec['name']:28s} | A={st['and']:6d} AD={st['and_depth']:4d} "
            f"G={st['total_gates']:6d} GD={st['gate_depth']:4d} | {len(in_v)}/{len(in_v)} EXACT + neg-ctrl OK"
        )

    for (fid, op), outs_list in by_key.items():
        if len(outs_list) == 2 and outs_list[0][1] != outs_list[1][1]:
            raise AssertionError(f"{fid}_{op}: min_and != min_ad output mismatch")
    print(f"\nALL {len(index)} BLS12-381 & BN254 PRIME-FIELD CIRCUITS VERIFIED 100% EXACT (0 NOT, 0 dead gates).")


if __name__ == "__main__":
    main()
