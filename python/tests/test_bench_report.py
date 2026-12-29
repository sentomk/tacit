import json
import math
import unittest
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory

from tacit_ref.bench_report import collect, plot, summarize


@unittest.skipUnless(find_spec("scipy") and find_spec("matplotlib"), "requires the bench extra")
def test_multiple_runs():
    with TemporaryDirectory() as tmp:
        first, second = Path(tmp) / "a.json", Path(tmp) / "b.json"
        row = dict(name="mul", cpu_time=1000, real_time=5, time_unit="ns")
        first.write_text(json.dumps({"benchmarks": [row, dict(row, run_type="aggregate")]}))
        second.write_text(json.dumps({"benchmarks": [
            dict(row, time_unit="us", cpu_time=2), dict(row, cpu_time=3000)
        ]}))
        groups = collect([first, second], "cpu_time")
        assert groups == {"mul": [1000, 2000, 3000]}
        assert collect([first], "real_time") == {"mul": [5]}
        groups["single"] = [5]
        rows = list(summarize(groups))
        name, n, center, low, high = rows[0]
        assert (name, n, center) == ("mul", 3, 2000)
        assert math.isclose(high - center, 2484.1377, rel_tol=1e-6)
        assert math.isclose(center - low, high - center)
        assert rows[1] == ("single", 1, 5, None, None)
        image = Path(tmp) / "report.png"
        plot(rows, "cpu_time", image)
        assert image.read_bytes().startswith(b"\x89PNG")


def test_no_raw_timings():
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "aggregate.json"
        path.write_text('{"benchmarks":[{"run_type":"aggregate"}]}')
        try:
            collect([path], "cpu_time")
        except ValueError as exc:
            assert "no raw samples" in str(exc)
        else:
            raise AssertionError("accepted aggregate-only JSON")
