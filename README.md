# BLS12-381 and BN254 (`alt_bn128`) ZK Pairing Prime-Field Zero-NOT Boolean Circuits (39 Circuits + 12 Kissat SAT Miters)

Thirty-nine verified, zero-NOT, zero-dead-gate straight-line Boolean circuits over `{AND, XOR, XNOR}` implementing canonical modular arithmetic (`ModAdd`, `ModSub`, `ModNeg`, `ModSqr`, `ModMul`) across all four prime fields of the two dominant zero-knowledge pairing-friendly elliptic curves — **BN254 (`alt_bn128`, Ethereum EIP-196/197 & Groth16)** and **BLS12-381 (Ethereum 2.0, Zcash, Filecoin, BLS signatures)**:

- **BN254 Base Field `Fp` (`254`-bit, 10 circuits):** `ModMul` at **`70,364` AND** (`min_and`) and **`AD = 54`** (`min_ad`, `GD = 140`); `ModSqr` at **`48,522` AND** (`min_and`) and **`AD = 53`** (`min_ad`); `ModAdd`/`ModSub`/`ModNeg` at `761`/`759`/`756` AND (`min_and`) and **`AD = 10`/`10`/`9`** (`min_ad`).
- **BN254 Scalar Field `Fr` (`254`-bit, 10 circuits):** `ModMul` at **`68,774` AND** (`min_and`) and **`AD = 54`** (`min_ad`); `ModSqr` at **`46,910` AND** (`min_and`) and **`AD = 53`** (`min_ad`); `ModAdd`/`ModSub`/`ModNeg` at `761`/`759`/`758` AND and **`AD = 10`/`10`/`9`**.
- **BLS12-381 Scalar Field `Fr` (`255`-bit, 10 circuits):** `ModMul` at **`67,589` AND** (`min_and`) and **`AD = 54`** (`min_ad`); `ModSqr` at **`45,570` AND** (`min_and`) and **`AD = 53`** (`min_ad`); `ModAdd`/`ModSub`/`ModNeg` at `764`/`762`/`761` AND and **`AD = 10`/`10`/`9`**.
- **BLS12-381 Base Field `Fp` (`381`-bit, 9 circuits):** `ModMul` at **`134,831` AND** (`min_and`); `ModSqr` at **`92,087` AND** (`min_and`) and **`AD = 56`** (`min_ad`, `GD = 144`); `ModAdd`/`ModSub`/`ModNeg` at `1,142`/`1,140`/`1,138` AND and **`AD = 11`/`11`/`10`**. *(To keep the repository lightweight, `bls12_381_fp_modmul_min_ad` is omitted; all other 39 circuits are included.)*

## Complete Circuit Tables (`0` NOT, `0` dead gates)

All metrics below are computed directly from `circuits/index.json` and independently verified by `verify_pairing_fields.py`:

### BN254 (`alt_bn128`, EIP-196/197) Base Field `Fp` (`254`-bit)

Modulus: `p = 0x30644e72e131a029b85045b68181585d97816a916871ca8d3c208c16d87cfd47` (`36u^4 + 36u^3 + 24u^2 + 6u + 1`, `u = 4965661367192848881`)

| Circuit | I/O Bits | `#AND` | `AD` | Total Gates | `GD` | Verification |
| --- | :---: | ---: | ---: | ---: | ---: | --- |
| `bn254_fp_modadd_min_and` | `508 -> 254` | **`761`** | **`256`** | `3,183` | `766` | Kissat SAT `UNSAT` (`min_and === min_ad`) |
| `bn254_fp_modadd_min_ad` | `508 -> 254` | **`4,256`** | **`10`** | `8,216` | `22` | Kissat SAT `UNSAT` (`min_and === min_ad`) |
| `bn254_fp_modsub_min_and` | `508 -> 254` | **`759`** | **`255`** | `3,147` | `764` | Kissat SAT `UNSAT` (`min_and === min_ad`) |
| `bn254_fp_modsub_min_ad` | `508 -> 254` | **`4,235`** | **`10`** | `8,614` | `23` | Kissat SAT `UNSAT` (`min_and === min_ad`) |
| `bn254_fp_modneg_min_and` | `254 -> 254` | **`756`** | **`250`** | `2,015` | `751` | Kissat SAT `UNSAT` (`min_and === min_ad`) |
| `bn254_fp_modneg_min_ad` | `254 -> 254` | **`1,939`** | **`9`** | `3,768` | `19` | Kissat SAT `UNSAT` (`min_and === min_ad`) |
| `bn254_fp_modsqr_min_and` | `254 -> 254` | **`48,522`** | **`1,275`** | `199,396` | `3,859` | 128 exact big-int vecs + neg-ctrl |
| `bn254_fp_modsqr_min_ad` | `254 -> 254` | **`110,401`** | **`53`** | `380,661` | `135` | 128 exact big-int vecs + neg-ctrl |
| `bn254_fp_modmul_min_and` | `508 -> 254` | **`70,364`** | **`1,276`** | `262,835` | `3,863` | 128 exact big-int vecs + neg-ctrl |
| `bn254_fp_modmul_min_ad` | `508 -> 254` | **`175,405`** | **`54`** | `575,090` | `140` | 128 exact big-int vecs + neg-ctrl |

### BN254 (`alt_bn128`, Groth16 / Circom) Scalar Field `Fr` (`254`-bit)

Modulus: `r = 0x30644e72e131a029b85045b68181585d2833e84879b9709143e1f593f0000001` (`36u^4 + 36u^3 + 18u^2 + 6u + 1`)

| Circuit | I/O Bits | `#AND` | `AD` | Total Gates | `GD` | Verification |
| --- | :---: | ---: | ---: | ---: | ---: | --- |
| `bn254_fr_modadd_min_and` | `508 -> 254` | **`761`** | **`256`** | `3,193` | `766` | Kissat SAT `UNSAT` (`min_and === min_ad`) |
| `bn254_fr_modadd_min_ad` | `508 -> 254` | **`4,256`** | **`10`** | `8,245` | `22` | Kissat SAT `UNSAT` (`min_and === min_ad`) |
| `bn254_fr_modsub_min_and` | `508 -> 254` | **`759`** | **`255`** | `3,137` | `764` | Kissat SAT `UNSAT` (`min_and === min_ad`) |
| `bn254_fr_modsub_min_ad` | `508 -> 254` | **`4,228`** | **`10`** | `8,611` | `23` | Kissat SAT `UNSAT` (`min_and === min_ad`) |
| `bn254_fr_modneg_min_and` | `254 -> 254` | **`758`** | **`252`** | `2,021` | `757` | Kissat SAT `UNSAT` (`min_and === min_ad`) |
| `bn254_fr_modneg_min_ad` | `254 -> 254` | **`1,913`** | **`9`** | `3,690` | `18` | Kissat SAT `UNSAT` (`min_and === min_ad`) |
| `bn254_fr_modsqr_min_and` | `254 -> 254` | **`46,910`** | **`1,275`** | `191,262` | `3,848` | 128 exact big-int vecs + neg-ctrl |
| `bn254_fr_modsqr_min_ad` | `254 -> 254` | **`107,124`** | **`53`** | `365,032` | `134` | 128 exact big-int vecs + neg-ctrl |
| `bn254_fr_modmul_min_and` | `508 -> 254` | **`68,774`** | **`1,276`** | `254,794` | `3,851` | 128 exact big-int vecs + neg-ctrl |
| `bn254_fr_modmul_min_ad` | `508 -> 254` | **`172,110`** | **`54`** | `559,413` | `140` | 128 exact big-int vecs + neg-ctrl |

### BLS12-381 (Ethereum 2.0 / Zcash / Filecoin) Scalar Field `Fr` (`255`-bit)

Modulus: `r = 0x73eda753299d7d483339d80809a1d80553bda402fffe5bfeffffffff00000001` (`x^4 - x^2 + 1`, `x = -0xd201000000010000`)

| Circuit | I/O Bits | `#AND` | `AD` | Total Gates | `GD` | Verification |
| --- | :---: | ---: | ---: | ---: | ---: | --- |
| `bls12_381_fr_modadd_min_and` | `510 -> 255` | **`764`** | **`257`** | `3,173` | `769` | Kissat SAT `UNSAT` (`min_and === min_ad`) |
| `bls12_381_fr_modadd_min_ad` | `510 -> 255` | **`4,261`** | **`10`** | `8,174` | `22` | Kissat SAT `UNSAT` (`min_and === min_ad`) |
| `bls12_381_fr_modsub_min_and` | `510 -> 255` | **`762`** | **`256`** | `3,182` | `767` | Kissat SAT `UNSAT` (`min_and === min_ad`) |
| `bls12_381_fr_modsub_min_ad` | `510 -> 255` | **`4,266`** | **`10`** | `8,756` | `23` | Kissat SAT `UNSAT` (`min_and === min_ad`) |
| `bls12_381_fr_modneg_min_and` | `255 -> 255` | **`761`** | **`253`** | `2,029` | `760` | Kissat SAT `UNSAT` (`min_and === min_ad`) |
| `bls12_381_fr_modneg_min_ad` | `255 -> 255` | **`1,951`** | **`9`** | `3,787` | `19` | Kissat SAT `UNSAT` (`min_and === min_ad`) |
| `bls12_381_fr_modsqr_min_and` | `255 -> 255` | **`45,570`** | **`1,278`** | `182,490` | `3,855` | 128 exact big-int vecs + neg-ctrl |
| `bls12_381_fr_modsqr_min_ad` | `255 -> 255` | **`103,725`** | **`53`** | `349,382` | `132` | 128 exact big-int vecs + neg-ctrl |
| `bls12_381_fr_modmul_min_and` | `510 -> 255` | **`67,589`** | **`1,279`** | `246,505` | `3,858` | 128 exact big-int vecs + neg-ctrl |
| `bls12_381_fr_modmul_min_ad` | `510 -> 255` | **`169,130`** | **`54`** | `544,970` | `138` | 128 exact big-int vecs + neg-ctrl |

### BLS12-381 (Ethereum 2.0 / Zcash / Filecoin) Base Field `Fp` (`381`-bit)

Modulus: `p = 0x1a0111ea397fe69a4b1ba7b6434bacd764774b84f38512bf6730d2a0f6b0f6241eabfffeb153ffffb9feffffffffaaab` (`(x-1)^2(x^4-x^2+1)/3 + x`)

| Circuit | I/O Bits | `#AND` | `AD` | Total Gates | `GD` | Verification |
| --- | :---: | ---: | ---: | ---: | ---: | --- |
| `bls12_381_fp_modadd_min_and` | `762 -> 381` | **`1,142`** | **`383`** | `4,715` | `1,147` | Kissat SAT `UNSAT` (`min_and === min_ad`) |
| `bls12_381_fp_modadd_min_ad` | `762 -> 381` | **`6,610`** | **`11`** | `12,495` | `24` | Kissat SAT `UNSAT` (`min_and === min_ad`) |
| `bls12_381_fp_modsub_min_and` | `762 -> 381` | **`1,140`** | **`382`** | `4,790` | `1,145` | Kissat SAT `UNSAT` (`min_and === min_ad`) |
| `bls12_381_fp_modsub_min_ad` | `762 -> 381` | **`6,645`** | **`11`** | `13,501` | `25` | Kissat SAT `UNSAT` (`min_and === min_ad`) |
| `bls12_381_fp_modneg_min_and` | `381 -> 381` | **`1,138`** | **`378`** | `3,033` | `1,134` | Kissat SAT `UNSAT` (`min_and === min_ad`) |
| `bls12_381_fp_modneg_min_ad` | `381 -> 381` | **`3,093`** | **`10`** | `6,039` | `21` | Kissat SAT `UNSAT` (`min_and === min_ad`) |
| `bls12_381_fp_modsqr_min_and` | `381 -> 381` | **`92,087`** | **`1,907`** | `377,673` | `5,757` | 128 exact big-int vecs + neg-ctrl |
| `bls12_381_fp_modsqr_min_ad` | `381 -> 381` | **`228,277`** | **`56`** | `787,002` | `144` | 128 exact big-int vecs + neg-ctrl |
| `bls12_381_fp_modmul_min_and` | `762 -> 381` | **`134,831`** | **`1,908`** | `501,761` | `5,761` | 128 exact big-int vecs + neg-ctrl |

> **Canonical domain & I/O convention:** All field elements are encoded in LSB-first unsigned little-endian binary (`k = 254, 255, 381` bits) over the canonical domain `[0, p - 1]`. Binary circuits concatenate `a || b` (`x0..x(k-1) = a`, `xk..x(2k-1) = b`).

## Constructions and Attribution

> **Scope and attribution note:** While neither Bristol Fashion (`nigelsmart.github.io/MPC-Circuits`) nor `encryptogroup/ABY` publishes standalone gate-level Boolean circuits for the dense pairing prime fields of BN254 or BLS12-381, BN254 `Fq`/`Fr` garbled-circuit field gadgets appear in `BitVM/garbled-snark-verifier` (`https://github.com/BitVM/garbled-snark-verifier`, used in Mosaic, IACR ePrint 2026/812) and the BitVM3 design document (`bitvm.org/bitvm3-rsa.pdf`, which estimates ~700,000 gates per 256-bit modular multiplication; by comparison, `bn254_fp_modmul_min_and` here uses `70,364` AND / `262,835` total gates, `0` NOTs). This release provides a self-contained zero-NOT `{AND, XOR, XNOR}` netlist archive for both BN254 (`Fp`, `Fr`) and BLS12-381 (`Fr`, `Fp`). The constructions instantiate established binary arithmetic techniques:
> - **`min_and` profiles:** Recursive Karatsuba multiplication and symmetric Karatsuba squaring (Karatsuba & Ofman 1962, `base_case = 12`) paired with **folded windowed-NAF (`w=4/5`) half-triangle Barrett reduction** (Barrett 1986), where the upper-half quotient `q = floor((T_hi * mu) / 2^(k+1))` uses strictly underestimating signed-digit truncation (guaranteeing `0 <= T - q*p < 4p` with zero overshoot) and `T[:k+2] - q*p` is folded into a single lower-half Wallace tree (Wallace 1964) followed by two conditional subtractions.
> - **`min_ad` profiles:** Direct **carry-save-to-CSD Barrett reduction** feeding the two carry-save output rows `(p0, p1)` of a Wallace multiplier / symmetric squarer directly into a zero-precomputation `w=2` CSD quotient estimator and a single folded remainder Wallace tree, followed by parallel CSA-folded subtractions (`R`, `R-p`, `R-2p`, `R-3p`) via Sklansky (1960) parallel-prefix adders — achieving **`AD = 53–54`** (`ModSqr` `53`, `ModMul` `54`) on dense 254/255-bit pairing fields and **`AD = 56`** on 381-bit `BLS12-381 Fp ModSqr` (compared to `AD = 48` for Solinas NIST P-256 `ModMul` and `AD = 47` for P-384 `ModSqr` in companion release `verifyhash/nist-p256-p384-field-boolean-circuits`, `doi:10.5281/zenodo.25110207`).
> - No claim of global gate-count or depth optimality is made.

## Formal Kissat 4.0.4 SAT Equivalence Proofs (12 Self-Contained Miters)

All 12 linear `min_and === min_ad` circuit pairs (`ModAdd` over canonical `[0, p-1]^2`, `ModSub` over all `2^(2k)` inputs, and `ModNeg` over all `2^k` inputs across all four fields) are formally proven bit-for-bit identical (`UNSAT`, exit code `20`) via the bundled `verify_sat_miter.py`:

- `[UNSAT] bn254_fp_modadd (canonical [0, p-1]^2) | vars=12669 clauses=43120 (4.73s)`
- `[UNSAT] bn254_fp_modsub (all 2^508) | vars=12523 clauses=43067 (4.48s)`
- `[UNSAT] bn254_fp_modneg (all 2^254) | vars=6291 clauses=21454 (0.87s)`
- `[UNSAT] bn254_fr_modadd (canonical [0, r-1]^2) | vars=12708 clauses=43276 (4.91s)`
- `[UNSAT] bn254_fr_modsub (all 2^508) | vars=12510 clauses=43022 (4.39s)`
- `[UNSAT] bn254_fr_modneg (all 2^254) | vars=6219 clauses=21190 (0.81s)`
- `[UNSAT] bls12_381_fr_modadd (canonical [0, r-1]^2) | vars=12622 clauses=42914 (4.72s)`
- `[UNSAT] bls12_381_fr_modsub (all 2^510) | vars=12703 clauses=43745 (4.83s)`
- `[UNSAT] bls12_381_fr_modneg (all 2^255) | vars=6326 clauses=21573 (0.88s)`
- `[UNSAT] bls12_381_fp_modadd (canonical [0, p-1]^2) | vars=19115 clauses=64899 (10.24s)`
- `[UNSAT] bls12_381_fp_modsub (all 2^762) | vars=19434 clauses=66904 (7.92s)`
- `[UNSAT] bls12_381_fp_modneg (all 2^381) | vars=9834 clauses=33582 (1.66s)`

## Verification

```bash
# 1. Fast standalone Python check (all 39 circuits, exact big-int arithmetic, stats, filename parity, negative controls):
python3 verify_pairing_fields.py
sha256sum -c SHA256SUMS

# 2. Reproduce all 12 formal Tseitin SAT miters (requires kissat or cadical):
python3 verify_sat_miter.py /path/to/kissat
```

## References

- P. S. L. M. Barreto and M. Naehrig, *Pairing-Friendly Elliptic Curves of Prime Order*, SAC 2005 (BN254 / `alt_bn128`); Ethereum EIP-196 & EIP-197.
- P. S. L. M. Barreto, B. Lynn, and M. Scott, *Constructing Elliptic Curves with Prescribed Embedding Degrees*, SCN 2002; S. Bowe, *BLS12-381: New zk-SNARK Elliptic Curve Construction*, Zcash Blog, 2017; IETF CFRG `draft-irtf-cfrg-pairing-friendly-curves`.
- P. Barrett, *Implementing the Rivest Shamir and Adleman Public Key Encryption Algorithm on a Standard Digital Signal Processor*, CRYPTO 1986.
- A. Karatsuba and Y. Ofman, *Multiplication of Many-Digital Numbers by Automatic Computers*, Doklady Akad. Nauk SSSR, 1962.
- C. S. Wallace, *A Suggestion for a Fast Multiplier*, IEEE Trans. Electronic Computers, 1964.
- J. Sklansky, *Conditional-Sum Addition Logic*, IRE Trans. Electronic Computers, 1960.
- N. P. Smart et al., *Bristol Fashion MPC Circuits*, [https://nigelsmart.github.io/MPC-Circuits/](https://nigelsmart.github.io/MPC-Circuits/); D. Demmler et al., *ABY*, ACM CCS 2015.
- BitVM, *Garbled SNARK Verifier* (`https://github.com/BitVM/garbled-snark-verifier`) & BitVM3 (`https://bitvm.org/bitvm3-rsa.pdf`); *Mosaic* (IACR ePrint 2026/812).
- D. Heath, *Efficient Arithmetic in Garbled Circuits* (IACR ePrint 2024/139); R. Canetti et al. (IACR ePrint 2019/1098).
- VerifyHash, *NIST FIPS 186-5 P-256 and P-384 Zero-NOT Prime-Field Boolean Circuits*, `doi:10.5281/zenodo.25110207`.

## License

MIT License — see [LICENSE](LICENSE).
