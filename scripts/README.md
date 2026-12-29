# Parameter generation

`generate_constants.sage` derives the field constants for Ethereum BN254 and writes
them to `tests/vectors/bn254_constants.json`.

It covers two fields and keeps them explicitly apart:
- Fp: base field for curve coordinates.
- Fr: scalar field / circuit field.

For each modulus it records the source and derives:
- 64-bit limb layout and limb count.
- Montgomery R = 2^(64 * limb_count) mod p, R^2 mod p,
  and n0 = -p^(-1) mod 2^64.
- Two-adicity and a root of exact order 2^s.

Sage verifies primality, the modular identities and the exact root order. The JSON
output is reproducible and is the single source for the Python and C++ tests. Do not
manually copy constants between implementations.

SageMath is not part of the pip dependencies. It is pinned in `environment.yml`
and installed from conda-forge with micromamba:

```bash
micromamba create -f environment.yml
micromamba run -n sage sage scripts/generate_constants.sage
```

Generated vectors are committed under tests/vectors/, so building, testing and
CI do not need Sage.

The field arithmetic vectors do not need Sage. They are produced from the constants
above by the Python reference package:

```bash
python -m tacit_ref.field_vectors   # bn254_field_ops.json: Fp and Fr
python -m tacit_ref.tower_vectors   # bn254_tower_ops.json: Fp2, Fp6 and Fp12
python -m tacit_ref.g1_vectors      # bn254_g1_ops.json: G1
```

`tests/vectors/bn254_g1_eip196.json` holds the EIP-196 precompile tests from go-ethereum,
decoded into points and scalars. The file records the go-ethereum commit it comes from.
To refresh it, download `bn256Add.json` and `bn256ScalarMul.json` from that commit's
`core/vm/testdata/precompiles` and run:

```bash
python -m tacit_ref.eip196_vectors bn256Add.json bn256ScalarMul.json
```

The devcontainer ships micromamba but not Sage. Run the first command above once
inside it; the environment is kept in the `tacit-micromamba` Docker volume, so it
survives container rebuilds.

## Timing reports

From the repository root, install the optional reporting dependencies and
collect raw repetitions with the release benchmark target:

```sh
python -m pip install -e '.[bench]'
mkdir -p results
./build/release/benchmarks/tacit_bench --benchmark_repetitions=10 \
  --benchmark_out_format=json --benchmark_out=results/run1.json
python -m tacit_ref.bench_report results/run*.json --metric cpu_time --out results
```

Open `results/cpu_time.csv` and `results/cpu_time.png`, or select `real_time`
for wall time. Pool only comparable runs (same machine, build and flags).
Each raw row of the same benchmark name counts once, regardless of iteration
count. Summary rows are ignored. The two-sided 95% Student t interval uses
the sample standard deviation and assumes independent, approximately normal
run times. Correlated repetitions may understate uncertainty. A single
observation has blank bounds and a cross on the plot.
