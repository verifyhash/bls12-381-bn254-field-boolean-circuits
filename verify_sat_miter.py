#!/usr/bin/env python3
"""
verify_sat_miter.py

Standalone zero-dependency formal Tseitin SAT miter verifier for all 12 linear
canonical prime-field equivalence pairs (min_and === min_ad) in this repository:
  - BN254 Fp (254-bit):     modadd (all canonical [0, p-1]^2), modsub (all 2^508), modneg (all 2^254)
  - BN254 Fr (254-bit):     modadd (all canonical [0, r-1]^2), modsub (all 2^508), modneg (all 2^254)
  - BLS12-381 Fr (255-bit): modadd (all canonical [0, r-1]^2), modsub (all 2^510), modneg (all 2^255)
  - BLS12-381 Fp (381-bit): modadd (all canonical [0, p-1]^2), modsub (all 2^762), modneg (all 2^381)

Usage:
  python3 verify_sat_miter.py [path/to/kissat_or_cadical]
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
CIRCUITS_DIR = os.path.join(ROOT, "circuits")

FIELDS = [
    ("bn254_fp",     254, 21888242871839275222246405745257275088696311157297823662689037894645226208583),
    ("bn254_fr",     254, 21888242871839275222246405745257275088548364400416034343698204186575808495617),
    ("bls12_381_fr", 255, 52435875175126190479447740508185965837690552500527637822603658699938581184513),
    ("bls12_381_fp", 381, 4002409555221667393417789825735904156556882819939007885332058136124031650490837864442687629129015664037894272559787),
]


def parse_slp(path):
    ins = outs = None
    gates = []
    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("Inputs:"):
                ins = line.split()[1:]
            elif line.startswith("Outputs:"):
                outs = line.split()[1:]
            else:
                op, out, a, b = line.split()
                gates.append((op, out, a, b))
    return ins, outs, gates


def find_one(prefix):
    hits = sorted(glob.glob(os.path.join(CIRCUITS_DIR, f"{prefix}_a*.slp")))
    if len(hits) != 1:
        raise FileNotFoundError(f"Expected 1 file for {prefix}, got {hits}")
    return hits[0]


class CNF:
    def __init__(self):
        self.nvars = 0
        self.clauses = []

    def new_var(self):
        self.nvars += 1
        return self.nvars

    def add(self, *lits):
        self.clauses.append(lits)

    def add_and(self, y, a, b):
        self.add(-y, a)
        self.add(-y, b)
        self.add(y, -a, -b)

    def add_xor(self, y, a, b):
        self.add(-y, a, b)
        self.add(-y, -a, -b)
        self.add(y, -a, b)
        self.add(y, a, -b)

    def add_xnor(self, y, a, b):
        self.add(y, a, b)
        self.add(y, -a, -b)
        self.add(-y, -a, b)
        self.add(-y, a, -b)

    def add_or2(self, y, a, b):
        self.add(y, -a)
        self.add(y, -b)
        self.add(-y, a, b)

    def encode_circuit(self, ins, outs, gates, in_vars):
        assert len(ins) == len(in_vars)
        vmap = dict(zip(ins, in_vars))
        for op, out, a, b in gates:
            va, vb = vmap[a], vmap[b]
            vy = self.new_var()
            if op == "AND":
                self.add_and(vy, va, vb)
            elif op == "XOR":
                self.add_xor(vy, va, vb)
            elif op == "XNOR":
                self.add_xnor(vy, va, vb)
            else:
                raise ValueError(f"Unsupported op {op}")
            vmap[out] = vy
        return [vmap[o] for o in outs]

    def add_lt_const(self, xs, P):
        """Enforce unsigned integer xs (LSB-first) < P via exact borrow chain."""
        borrow = None
        for i, x in enumerate(xs):
            pbit = (P >> i) & 1
            nb = self.new_var()
            if borrow is None:
                if pbit == 1:
                    # x < 1 iff ~x
                    self.add(-nb, -x)
                    self.add(nb, x)
                else:
                    # x < 0 impossible -> nb = 0
                    self.add(-nb)
            else:
                if pbit == 1:
                    # nb = (~x) | borrow
                    self.add_or2(nb, -x, borrow)
                else:
                    # nb = (~x) & borrow
                    self.add_and(nb, -x, borrow)
            borrow = nb
        self.add(borrow)

    def add_miter_neq(self, o1, o2):
        assert len(o1) == len(o2)
        diffs = []
        for a, b in zip(o1, o2):
            d = self.new_var()
            self.add_xor(d, a, b)
            diffs.append(d)
        self.add(*diffs)

    def solve(self, solver_bin, label):
        t0 = time.time()
        with tempfile.NamedTemporaryFile("w", suffix=".cnf", delete=False) as tf:
            tf.write(f"p cnf {self.nvars} {len(self.clauses)}\n")
            for cl in self.clauses:
                tf.write(" ".join(str(x) for x in cl) + " 0\n")
            cnf_path = tf.name
        try:
            proc = subprocess.run(
                [solver_bin, cnf_path],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=120,
            )
        finally:
            os.remove(cnf_path)
        dt = time.time() - t0
        if proc.returncode != 20:
            raise AssertionError(f"[FAIL] {label}: solver rc={proc.returncode} (expected 20 UNSAT)")
        print(f"[UNSAT] {label:48s} | vars={self.nvars:5d} clauses={len(self.clauses):6d} ({dt:.2f}s)")


def find_solver():
    if len(sys.argv) > 1:
        return sys.argv[1]
    for name in ("kissat", "cadical", "cryptominisat5"):
        p = shutil.which(name)
        if p:
            return p
    return None


def main():
    solver = find_solver()
    if not solver:
        print("No SAT solver (kissat/cadical) found on PATH; pass path as argv[1].")
        return

    t0 = time.time()
    n_ok = 0
    for fid, k, P in FIELDS:
        # 1. ModAdd on canonical [0, P-1]^2
        c1 = parse_slp(find_one(f"{fid}_modadd_min_and"))
        c2 = parse_slp(find_one(f"{fid}_modadd_min_ad"))
        cnf = CNF()
        xs = [cnf.new_var() for _ in range(2 * k)]
        cnf.add_lt_const(xs[:k], P)
        cnf.add_lt_const(xs[k:], P)
        cnf.add_miter_neq(cnf.encode_circuit(*c1, xs), cnf.encode_circuit(*c2, xs))
        cnf.solve(solver, f"{fid}_modadd (canonical [0, p-1]^2)")
        n_ok += 1

        # 2. ModSub (unconstrained all 2^(2k))
        c1 = parse_slp(find_one(f"{fid}_modsub_min_and"))
        c2 = parse_slp(find_one(f"{fid}_modsub_min_ad"))
        cnf = CNF()
        xs = [cnf.new_var() for _ in range(2 * k)]
        cnf.add_miter_neq(cnf.encode_circuit(*c1, xs), cnf.encode_circuit(*c2, xs))
        cnf.solve(solver, f"{fid}_modsub (all 2^{2*k})")
        n_ok += 1

        # 3. ModNeg (unconstrained all 2^k)
        c1 = parse_slp(find_one(f"{fid}_modneg_min_and"))
        c2 = parse_slp(find_one(f"{fid}_modneg_min_ad"))
        cnf = CNF()
        xs = [cnf.new_var() for _ in range(k)]
        cnf.add_miter_neq(cnf.encode_circuit(*c1, xs), cnf.encode_circuit(*c2, xs))
        cnf.solve(solver, f"{fid}_modneg (all 2^{k})")
        n_ok += 1

    print(f"\nALL {n_ok} FORMAL SAT MITERS PROVEN UNSAT in {time.time() - t0:.2f}s!")


if __name__ == "__main__":
    main()
