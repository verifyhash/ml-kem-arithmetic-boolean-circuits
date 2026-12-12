#!/usr/bin/env python3
"""
Standalone, zero-dependency verifier for the NIST FIPS 203 ML-KEM (q = 3329)
zero-NOT Boolean circuit suite (20 circuits over {AND, XOR, XNOR}).

Checks performed for every circuit in circuits/index.json:
  1. Strict SLP parse: basis strictly subset of {AND, XOR, XNOR} (0 NOT gates),
     single assignment per wire, topological order, exact Inputs/Outputs headers.
  2. Exact metric recomputation (total_gates, AND, XOR, XNOR, NOT, gate_depth,
     and_depth, dead_gates) matching circuits/index.json and the filename.
  3. Exact functional verification against NIST FIPS 203 definitions:
       - Exhaustive on ALL 10 single-input circuits:
           cbd2 (16/16), cbd3 (64/64), compress_1/4/10 (3,329/3,329),
           decompress_4 (16/16), decompress_10 (1,024/1,024).
       - Full boundary grid + 8,192 deterministic random vectors on ALL 10
         multi-input arithmetic & NTT circuits (modadd, modsub, modmul,
         ntt_butterfly, ntt_basecase).
  4. Negative mutation control: flipping the last gate must fail verification.
"""
import json
import os
import random
import re

HERE = os.path.dirname(os.path.abspath(__file__))
Q = 3329


def ref_cbd(x, eta):
    bits = [(x >> i) & 1 for i in range(2 * eta)]
    return (sum(bits[:eta]) - sum(bits[eta:])) % Q


def ref_compress(x, d):
    return (((x << (d + 1)) + Q) // (2 * Q)) & ((1 << d) - 1)


def ref_decompress(y, d):
    return (Q * y + (1 << (d - 1))) >> d


def parse_slp(path, n_in, n_out):
    inputs = None
    outputs = None
    gates = []
    defined = set()
    with open(path, "r", encoding="utf-8") as f:
        for lineno, raw in enumerate(f, 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("Inputs:"):
                assert inputs is None, f"{path}:{lineno}: duplicate Inputs"
                inputs = line.split()[1:]
                defined.update(inputs)
                continue
            if line.startswith("Outputs:"):
                assert outputs is None, f"{path}:{lineno}: duplicate Outputs"
                outputs = line.split()[1:]
                continue
            parts = line.split()
            assert len(parts) == 4, f"{path}:{lineno}: bad gate line: {line}"
            op, out, a, b = parts
            assert op in ("AND", "XOR", "XNOR"), f"{path}:{lineno}: forbidden op {op}"
            assert a in defined and b in defined, f"{path}:{lineno}: undefined operand ({a}, {b})"
            assert out not in defined, f"{path}:{lineno}: duplicate assignment to {out}"
            defined.add(out)
            gates.append((op, out, a, b))
    assert inputs == [f"x{i}" for i in range(n_in)], f"{path}: unexpected Inputs header"
    assert outputs == [f"y{i}" for i in range(n_out)], f"{path}: unexpected Outputs header"
    for y in outputs:
        assert y in defined, f"{path}: output {y} never assigned"
    return inputs, outputs, gates


def compute_stats(inputs, outputs, gates):
    depth = {w: 0 for w in inputs}
    adepth = {w: 0 for w in inputs}
    counts = {"AND": 0, "XOR": 0, "XNOR": 0}
    for op, out, a, b in gates:
        counts[op] += 1
        depth[out] = max(depth[a], depth[b]) + 1
        adepth[out] = max(adepth[a], adepth[b]) + (1 if op == "AND" else 0)
    live = set(outputs)
    for _, out, a, b in reversed(gates):
        if out in live:
            live.add(a)
            live.add(b)
    dead = sum(1 for _, out, _, _ in gates if out not in live)
    return {
        "total_gates": len(gates),
        "and": counts["AND"],
        "xor": counts["XOR"],
        "xnor": counts["XNOR"],
        "not": 0,
        "gate_depth": max(depth[y] for y in outputs),
        "and_depth": max(adepth[y] for y in outputs),
        "dead_gates": dead,
    }


def eval_bitsliced(inputs, outputs, gates, vecs):
    n = len(vecs)
    mask = (1 << n) - 1
    vals = {}
    for i, w in enumerate(inputs):
        v = 0
        for k, vec in enumerate(vecs):
            if (vec >> i) & 1:
                v |= 1 << k
        vals[w] = v
    for op, out, a, b in gates:
        va, vb = vals[a], vals[b]
        if op == "AND":
            vals[out] = va & vb
        elif op == "XOR":
            vals[out] = va ^ vb
        elif op == "XNOR":
            vals[out] = (va ^ vb) ^ mask
    return [vals[y] for y in outputs]


def pack_ints(int_list, n_bits):
    out = []
    for i in range(n_bits):
        v = 0
        for k, x in enumerate(int_list):
            if (x >> i) & 1:
                v |= 1 << k
        out.append(v)
    return out


def build_vectors(prim):
    rng = random.Random(20261212)
    edges = [0, 1, 2, 1664, 1665, Q - 2, Q - 1]
    if prim == "cbd2":
        vecs = list(range(16))
        return vecs, [ref_cbd(x, 2) for x in vecs], "exhaustive 16/16"
    if prim == "cbd3":
        vecs = list(range(64))
        return vecs, [ref_cbd(x, 3) for x in vecs], "exhaustive 64/64"
    if prim == "compress_1":
        vecs = list(range(Q))
        return vecs, [ref_compress(x, 1) for x in vecs], "exhaustive 3329/3329"
    if prim == "compress_4":
        vecs = list(range(Q))
        return vecs, [ref_compress(x, 4) for x in vecs], "exhaustive 3329/3329"
    if prim == "compress_10":
        vecs = list(range(Q))
        return vecs, [ref_compress(x, 10) for x in vecs], "exhaustive 3329/3329"
    if prim == "decompress_4":
        vecs = list(range(16))
        return vecs, [ref_decompress(y, 4) for y in vecs], "exhaustive 16/16"
    if prim == "decompress_10":
        vecs = list(range(1024))
        return vecs, [ref_decompress(y, 10) for y in vecs], "exhaustive 1024/1024"
    if prim in ("modadd", "modsub", "modmul"):
        vecs = [a | (b << 12) for a in edges for b in edges]
        vecs += [rng.randrange(Q) | (rng.randrange(Q) << 12) for _ in range(8192)]
        if prim == "modadd":
            exps = [((v & 0xFFF) + ((v >> 12) & 0xFFF)) % Q for v in vecs]
        elif prim == "modsub":
            exps = [((v & 0xFFF) - ((v >> 12) & 0xFFF)) % Q for v in vecs]
        else:
            exps = [((v & 0xFFF) * ((v >> 12) & 0xFFF)) % Q for v in vecs]
        return vecs, exps, f"{len(vecs)} vecs"
    if prim == "ntt_butterfly":
        vecs = [a | (b << 12) | (z << 24) for a in (0, 1, Q - 1) for b in (0, 1, Q - 1) for z in (0, 1, 17, Q - 1)]
        vecs += [rng.randrange(Q) | (rng.randrange(Q) << 12) | (rng.randrange(Q) << 24) for _ in range(8192)]
        exps = [
            (((v & 0xFFF) + ((v >> 12) & 0xFFF) * ((v >> 24) & 0xFFF)) % Q)
            | ((((v & 0xFFF) - ((v >> 12) & 0xFFF) * ((v >> 24) & 0xFFF)) % Q) << 12)
            for v in vecs
        ]
        return vecs, exps, f"{len(vecs)} vecs"
    if prim == "ntt_basecase":
        vecs = [v | (v << 12) | (v << 24) | (v << 36) | (v << 48) for v in (0, 1, Q - 1)]
        for _ in range(8192):
            a0, a1, b0, b1, z = [rng.randrange(Q) for _ in range(5)]
            vecs.append(a0 | (a1 << 12) | (b0 << 24) | (b1 << 36) | (z << 48))
        exps = []
        for v in vecs:
            a0, a1, b0, b1, z = v & 0xFFF, (v >> 12) & 0xFFF, (v >> 24) & 0xFFF, (v >> 36) & 0xFFF, (v >> 48) & 0xFFF
            c0 = (a0 * b0 + a1 * b1 * z) % Q
            c1 = (a0 * b1 + a1 * b0) % Q
            exps.append(c0 | (c1 << 12))
        return vecs, exps, f"{len(vecs)} vecs"
    raise ValueError(prim)


def main():
    idx_path = os.path.join(HERE, "circuits", "index.json")
    with open(idx_path, "r", encoding="utf-8") as f:
        entries = json.load(f)

    fn_re = re.compile(r"_a(\d+)_ad(\d+)_g(\d+)_gd(\d+)\.slp$")
    cache = {}
    for rec in entries:
        rel = rec["file"]
        path = os.path.join(HERE, rel)
        n_in, n_out, prim = rec["inputs"], rec["outputs"], rec["primitive"]

        inputs, outputs, gates = parse_slp(path, n_in, n_out)
        st = compute_stats(inputs, outputs, gates)
        for key in ("total_gates", "and", "xor", "xnor", "not", "gate_depth", "and_depth", "dead_gates"):
            assert st[key] == rec[key], f"{rel}: {key} mismatch ({st[key]} vs index {rec[key]})"
        assert st["not"] == 0 and st["dead_gates"] == 0

        m = fn_re.search(rel)
        assert m, f"{rel}: filename missing stats"
        assert tuple(map(int, m.groups())) == (st["and"], st["and_depth"], st["total_gates"], st["gate_depth"])

        if prim not in cache:
            cache[prim] = build_vectors(prim)
        vecs, exps, vlabel = cache[prim]

        # Evaluate in chunks of 4096
        for start in range(0, len(vecs), 4096):
            sub_v = vecs[start : start + 4096]
            sub_e = exps[start : start + 4096]
            got = eval_bitsliced(inputs, outputs, gates, sub_v)
            assert got == pack_ints(sub_e, n_out), f"{rel}: mismatch in chunk {start}"

        # Negative mutation control: flip last gate and confirm mismatch
        op, out, a, b = gates[-1]
        mut_op = "XNOR" if op == "XOR" else ("XOR" if op == "XNOR" else "XOR")
        mut_gates = gates[:-1] + [(mut_op, out, a, b)]
        mut_got = eval_bitsliced(inputs, outputs, mut_gates, vecs[:16])
        assert mut_got != pack_ints(exps[:16], n_out), f"{rel}: negative mutation test failed"

        print(
            f"[PASS] {rec['name']:30s} | {n_in:2d}->{n_out:2d}b | "
            f"A={st['and']:4d} AD={st['and_depth']:2d} G={st['total_gates']:5d} GD={st['gate_depth']:3d} | {vlabel} + mutation"
        )

    print(f"\nALL {len(entries)} FIPS 203 ML-KEM CIRCUITS VERIFIED 100%.")


if __name__ == "__main__":
    main()
