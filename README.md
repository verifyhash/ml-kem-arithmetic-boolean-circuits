# NIST FIPS 203 ML-KEM (q = 3329) Zero-NOT Boolean Circuits

Twenty verified, zero-NOT, zero-dead-gate straight-line Boolean circuits over `{AND, XOR, XNOR}` implementing the complete suite of core arithmetic, NTT, compression/decompression, and centered binomial sampling primitives of **NIST FIPS 203 ML-KEM** ($q = 3329$), designed for **Threshold ML-KEM**, MPC, FHE, and garbled-circuit post-quantum protocols.

## Summary of Verified Circuits

All 20 circuits operate strictly over `{AND, XOR, XNOR}` with `0` NOT gates and `0` dead gates. Every single-input gadget (`CBD_2`, `CBD_3`, `Compress_1/4/10`, `Decompress_4/10`) is verified **exhaustively** across its entire valid FIPS 203 input domain; every multi-input arithmetic/NTT circuit (`ModAdd`, `ModSub`, `ModMul`, `NTT Butterfly`, `BaseCaseMultiply`) is verified on the boundary grid plus 8,192 random valid inputs in `[0, 3328]`:

- **Centered Binomial Sampling (`SamplePolyCBD`):**
  - `mlkem_cbd2` (`4 -> 12` bits): **`8` AND**, `AD = 3`, `30` gates, `GD = 5` (exhaustive `16/16`).
  - `mlkem_cbd3` (`6 -> 12` bits): **`8` AND**, `AD = 4`, `38` gates, `GD = 11` (exhaustive `64/64`).
- **Compression & Decompression (`Compress_d` / `Decompress_d`, FIPS 203 Section 4.2.1):**
  - `mlkem_compress_1` (`12 -> 1` bit, exact range `833 <= x <= 2496`): **`20` AND**, `AD = 5`, `44` gates, `GD = 10` (exhaustive `3,329/3,329`).
  - `mlkem_compress_4` (`12 -> 4` bits): **`36` AND** (`min_and`) / **`AD = 7`** (`min_ad`, `73` AND, `GD = 16`) (exhaustive `3,329/3,329`).
  - `mlkem_compress_10` (`12 -> 10` bits): **`85` AND** (`min_and`) / **`AD = 8`** (`min_ad`, `177` AND, `GD = 19`) (exhaustive `3,329/3,329`).
  - `mlkem_decompress_4` (`4 -> 12` bits): **`8` AND**, `AD = 5`, `37` gates, `GD = 14` (exhaustive `16/16`).
  - `mlkem_decompress_10` (`10 -> 12` bits): **`24` AND** (`min_and`) / **`AD = 5`** (`min_ad`, `55` AND, `GD = 12`) (exhaustive `1,024/1,024`).
- **Modular Arithmetic & NTT Core (`q = 3329`):**
  - `mlkem_modadd` / `mlkem_modsub` (`24 -> 12` bits): **`35` / `33` AND** (`min_and`) and **`AD = 6`** (`min_ad`, `GD = 14` / `15`).
  - `mlkem_modmul` (`24 -> 12` bits): **`432` AND** (`min_and`, `AD = 71`) vs **`AD = 23`** (`min_ad`, `GD = 58`, `806` AND — a `3.09x` AND-depth reduction within this release).
  - `mlkem_ntt_butterfly` (`36 -> 24` bits, Cooley–Tukey `(a + zeta*b, a - zeta*b) mod 3329`): **`499` AND** (`min_and`) vs **`AD = 29`** (`min_ad`, `GD = 73`).
  - `mlkem_ntt_basecase` (`60 -> 24` bits, FIPS 203 Alg. 12 `BaseCaseMultiply` in `F_3329[X]/(X^2 - zeta)`): **`1,901` AND** (`min_and`, 4-multiplication Karatsuba) vs **`AD = 48`** (`min_ad`, `GD = 122`, fused 2-product Wallace reduction — a `3.23x` AND-depth reduction within this release).

## Complete Circuit Table

All metrics below are computed directly from `circuits/index.json`:

| Circuit | I/O Bits | Profile | `#AND` | `AD` | Total Gates | `#XOR` | `#XNOR` | `#NOT` | `GD` | Verification |
| --- | :---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `mlkem_cbd2` | `4 -> 12` | `exact` | **`8`** | **`3`** | `30` | `19` | `3` | `0` | `5` | exhaustive 16/16 |
| `mlkem_cbd3` | `6 -> 12` | `exact` | **`8`** | **`4`** | `38` | `27` | `3` | `0` | `11` | exhaustive 64/64 |
| `mlkem_compress_1` | `12 -> 1` | `exact` | **`20`** | **`5`** | `44` | `20` | `4` | `0` | `10` | exhaustive 3329/3329 |
| `mlkem_compress_4_min_and` | `12 -> 4` | `min_and` | **`36`** | **`18`** | `152` | `100` | `16` | `0` | `58` | exhaustive 3329/3329 |
| `mlkem_compress_4_min_ad` | `12 -> 4` | `min_ad` | **`73`** | **`7`** | `202` | `92` | `37` | `0` | `16` | exhaustive 3329/3329 |
| `mlkem_compress_10_min_and` | `12 -> 10` | `min_and` | **`85`** | **`29`** | `380` | `235` | `60` | `0` | `89` | exhaustive 3329/3329 |
| `mlkem_compress_10_min_ad` | `12 -> 10` | `min_ad` | **`177`** | **`8`** | `487` | `220` | `90` | `0` | `19` | exhaustive 3329/3329 |
| `mlkem_decompress_4` | `4 -> 12` | `exact` | **`8`** | **`5`** | `37` | `29` | `0` | `0` | `14` | exhaustive 16/16 |
| `mlkem_decompress_10_min_and` | `10 -> 12` | `min_and` | **`24`** | **`13`** | `103` | `78` | `1` | `0` | `37` | exhaustive 1024/1024 |
| `mlkem_decompress_10_min_ad` | `10 -> 12` | `min_ad` | **`55`** | **`5`** | `132` | `76` | `1` | `0` | `12` | exhaustive 1024/1024 |
| `mlkem_modadd_min_and` | `24 -> 12` | `min_and` | **`35`** | **`14`** | `137` | `76` | `26` | `0` | `41` | 8241 vecs |
| `mlkem_modadd_min_ad` | `24 -> 12` | `min_ad` | **`88`** | **`6`** | `218` | `107` | `23` | `0` | `14` | 8241 vecs |
| `mlkem_modsub_min_and` | `24 -> 12` | `min_and` | **`33`** | **`13`** | `136` | `87` | `16` | `0` | `38` | 8241 vecs |
| `mlkem_modsub_min_ad` | `24 -> 12` | `min_ad` | **`82`** | **`6`** | `221` | `104` | `35` | `0` | `15` | 8241 vecs |
| `mlkem_modmul_min_and` | `24 -> 12` | `min_and` | **`432`** | **`71`** | `1,472` | `887` | `153` | `0` | `224` | 8241 vecs |
| `mlkem_modmul_min_ad` | `24 -> 12` | `min_ad` | **`806`** | **`23`** | `2,673` | `1,477` | `390` | `0` | `58` | 8241 vecs |
| `mlkem_ntt_butterfly_min_and` | `36 -> 24` | `min_and` | **`499`** | **`84`** | `1,758` | `1,035` | `224` | `0` | `264` | 8228 vecs |
| `mlkem_ntt_butterfly_min_ad` | `36 -> 24` | `min_ad` | **`988`** | **`29`** | `3,102` | `1,671` | `443` | `0` | `73` | 8228 vecs |
| `mlkem_ntt_basecase_min_and` | `60 -> 24` | `min_and` | **`1,901`** | **`155`** | `6,623` | `3,945` | `777` | `0` | `488` | 8195 vecs |
| `mlkem_ntt_basecase_min_ad` | `60 -> 24` | `min_ad` | **`3,429`** | **`48`** | `11,896` | `6,707` | `1,760` | `0` | `122` | 8195 vecs |

> **Bit-ordering convention:** Every integer field (input or output) is encoded in unsigned little-endian (LSB-first) bit order: bit `0` is the least significant bit. Multi-operand inputs and outputs are concatenated in the order listed in the circuit header:
> - `mlkem_cbd2` (`4 -> 12`): `a0, a1, b0, b1` -> `(a0+a1-b0-b1) mod 3329`
> - `mlkem_cbd3` (`6 -> 12`): `a0, a1, a2, b0, b1, b2` -> `(a0+a1+a2-b0-b1-b2) mod 3329`
> - `mlkem_modadd`, `mlkem_modsub`, `mlkem_modmul` (`24 -> 12`): `a[0..11] || b[0..11]` -> `c[0..11]`
> - `mlkem_ntt_butterfly` (`36 -> 24`): `a[0..11] || b[0..11] || zeta[0..11]` -> `(a + zeta*b)[0..11] || (a - zeta*b)[0..11]`
> - `mlkem_ntt_basecase` (`60 -> 24`): `a0 || a1 || b0 || b1 || zeta` -> `(a0*b0 + a1*b1*zeta) || (a0*b1 + a1*b0)`

## Algebraic Constructions

> **Scope and attribution note:** The circuits below instantiate well-known arithmetic techniques—invariant-integer multiply-shift division (Granlund–Montgomery 1994, as also used in the Kyber/ML-KEM reference implementations), Karatsuba multiplication (1962), Wallace carry-save trees (1964), Sklansky parallel-prefix adders (1960), canonical signed-digit / NAF constant folding (Reitwiesner 1960), and shift-add reduction modulo `3329`—as concrete, self-contained zero-NOT straight-line Boolean netlists over `{AND, XOR, XNOR}`. Prior Boolean/bitsliced Kyber compression and masking gadgets include Bos et al. (TCHES 2021 / ePrint 2021/483) and Bronchain & Cassiers (TCHES 2022). Our contribution is the concrete verified 20-circuit netlist suite and `(AND, AD, Gates, GD)` trade-off frontier.

1. **Exact Constant-Multiplier `Compress_d` (No General Divider or Multiplier):**
   - `Compress_1(x)` is evaluated directly as the exact balanced 12-bit range test `833 <= x <= 2496` (`20` AND, `AD = 5`).
   - `Compress_4(x)` uses the exact identity `((315 * x + 2^15) >> 16) mod 16` verified for all `x in [0, 3328]`, factored as `315 = 5 * 63 = (2^2 + 1)(2^6 - 1)` for `min_and` (`36` AND) and as a single 4-term signed-NAF Wallace tree (`256 + 64 - 4 - 1`) + Sklansky adder for `min_ad` (`AD = 7`).
   - `Compress_10(x)` uses the exact identity `((645083 * x + 1049728) >> 21) mod 1024` verified for all `x in [0, 3328]`, exploiting `645083 = 315 * 2^11 - 37` (`7` signed-NAF terms) to reach `85` AND (`min_and`) and `AD = 8` (`min_ad`).
2. **Exact Shift-Add `Decompress_d`:**
   - `Decompress_4(y) = (3329 * y + 8) >> 4` simplifies identically for 4-bit `y` to `((13 * y) << 4) | y_3`, yielding `8` AND gates total (`AD = 5`).
   - `Decompress_10(y) = (3329 * y + 512) >> 10` exploits `3329 = 2^11 + 2^10 + 2^8 + 1` (Hamming weight 4) in a single Wallace tree (`24` AND `min_and` / `AD = 5` `min_ad`).
3. **Signed-NAF Constant-Folded Reduction Modulo `q = 3329` (Zero Barrett/Montgomery Multiplications):**
   - Expressing `2^k mod 3329` (`k = 12..24`) in minimal signed NAF cuts total residue bit weight from `89` (unsigned) to `43` (`2^12 ≡ 767 = 2^10 - 2^8 - 1`, `2^15 ≡ -522 = -(2^9 + 2^3 + 2)`, `2^20 ≡ -59 = -(2^6 - 2^2 - 1)`).
   - For `min_and`, `mlkem_modmul` combines 6+6 Karatsuba multiplication (`121` partial-product ANDs) with ripple-reduced NAF folding (`432` AND total).
   - For `min_ad`, `mlkem_modmul` folds all `66` upper partial products (`i + j >= 12`) directly into a single Wallace tree at `AD = 1`, followed by one carry-save fold, one Sklansky adder, and parallel multi-multiple subtraction `S - k*q` with binary-tree mux selection (`AD = 23`, `GD = 58`).
4. **NTT `BaseCaseMultiply` (`F_3329[X]/(X^2 - zeta)`):**
   - `min_and` uses 4-multiplication Karatsuba (`p0 = a0*b0`, `p1 = a1*b1`, `p2 = (a0+a1)*(b0+b1)`, `p1*zeta`) instead of 5 schoolbook multiplications (`1,901` AND).
   - `min_ad` fuses both two-product sums `a0*b0 + (a1*b1)*zeta` and `a0*b1 + a1*b0` directly inside the partial-product NAF Wallace tree prior to modular reduction (`AD = 48`, `GD = 122`).

## Verification

Run the standalone, zero-dependency verifier:

```bash
python3 verify_mlkem.py
sha256sum -c SHA256SUMS
```

## References

- NIST, *Module-Lattice-Based Key-Encapsulation Mechanism Standard (ML-KEM)*, FIPS PUB 203 (August 2024).
- J. Bos, L. Ducas, E. Kiltz, T. Lepoint, V. Lyubashevsky, J. M. Schanck, P. Schwabe, G. Seiler, D. Stehlé, *CRYSTALS – Kyber: A CCA-Secure Module-Lattice-Based KEM*, IEEE EuroS&P 2018.
- J. W. Bos, M. Gourjon, J. Renes, T. Schneider, C. van Vredendaal, *Masking Kyber: First- and Higher-Order Implementations*, IACR TCHES 2021(4) / IACR ePrint 2021/483.
- O. Bronchain, G. Cassiers, *Bitslicing Arithmetic/Boolean Masking Conversions for Fun and Profit with Application to Lattice-Based KEMs*, IACR TCHES 2022(4).
- T. Granlund, P. L. Montgomery, *Division by Invariant Integers using Multiplication*, ACM SIGPLAN PLDI 1994.
- A. Karatsuba, Y. Ofman, *Multiplication of Multidigit Numbers on Automata*, Soviet Physics Doklady 7 (1962); C. S. Wallace, *A Suggestion for a Fast Multiplier*, IEEE Trans. EC 1964; J. Sklansky, *Conditional-Sum Addition Logic*, IRE Trans. EC 1960; G. W. Reitwiesner, *Binary Arithmetic*, Advances in Computers 1 (1960).

## License

MIT License — see [LICENSE](LICENSE).
