"""Summarize raw Google Benchmark timing samples in nanoseconds."""

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

SCALE = {"ns": 1, "us": 1_000, "ms": 1_000_000, "s": 1_000_000_000}


def collect(paths, metric):
    groups = defaultdict(list)
    for path in paths:
        for row in json.loads(path.read_text())["benchmarks"]:
            if row.get("error_occurred") or row.get("skipped"):
                raise ValueError(f"{path}: failed or skipped benchmark {row['name']}")
            if row.get("run_type", "iteration") != "iteration" or "aggregate_name" in row:
                continue
            value = row[metric] * SCALE[row["time_unit"]]
            if not math.isfinite(value) or value < 0:
                raise ValueError(f"{path}: invalid timing for {row['name']}")
            groups[row["name"]].append(value)
    if not groups:
        raise ValueError("no raw samples; disable aggregate-only output")
    return groups


def summarize(groups):
    from scipy.stats import t

    for name, values in sorted(groups.items()):
        n = len(values)
        center = mean(values)
        if n == 1:
            yield name, n, center, None, None
            continue
        margin = float(t.ppf(0.975, n - 1)) * stdev(values) / math.sqrt(n)
        yield name, n, center, center - margin, center + margin


def plot(rows, metric, path):
    from matplotlib.figure import Figure

    fig = Figure(figsize=(11, 2 + 0.4 * len(rows)), layout="constrained")
    ax = fig.subplots()
    labels = []
    for i, (name, n, center, low, high) in enumerate(rows):
        labels.append(f"{name}  (n={n})")
        ax.errorbar(center, i, xerr=None if low is None else high - center,
                    fmt="o" if n > 1 else "x", color="#006b75", capsize=4)
    ax.set_yticks(range(len(rows)), labels)
    ax.invert_yaxis()
    # Additions and scalar multiplications span several orders of magnitude.
    # A linear region around zero also accommodates negative interval bounds.
    ax.set_xscale("symlog", linthresh=1)
    ax.set_xlabel(f"{metric} (ns, symmetric log scale)")
    ax.set_title("Mean and 95% Student t interval  ·  × = one sample, no interval")
    ax.grid(axis="x", alpha=0.25)
    fig.savefig(path, dpi=160)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs="+", type=Path)
    parser.add_argument("--metric", choices=("cpu_time", "real_time"), default="cpu_time")
    parser.add_argument("--out", type=Path, default=Path("results"))
    args = parser.parse_args()
    try:
        if len(set(p.resolve() for p in args.inputs)) != len(args.inputs):
            parser.error("duplicate input file")
        rows = list(summarize(collect(args.inputs, args.metric)))
        args.out.mkdir(parents=True, exist_ok=True)
        plot(rows, args.metric, args.out / f"{args.metric}.png")
        with (args.out / f"{args.metric}.csv").open("w", newline="") as output:
            writer = csv.writer(output)
            writer.writerow(["name", "n", "mean_ns", "lower95_ns", "upper95_ns"])
            writer.writerows(rows)
    except (OSError, KeyError, ValueError, TypeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
