import csv
from io import StringIO
from pathlib import Path
import runpy
from types import SimpleNamespace


def test_trace_attributes_calls_by_detector_and_keeps_capture_order(monkeypatch):
    script = Path(__file__).resolve().parents[1] / "scripts" / "benchmark_pipeline.py"
    trace_class = runpy.run_path(str(script))["TimingTrace"]
    primary = SimpleNamespace(detect=lambda image: image)
    fallback = SimpleNamespace(detector=SimpleNamespace(detect=lambda image: image), active=False)
    trace = trace_class(SimpleNamespace(fallback=fallback), SimpleNamespace(start=0, epoch=7, fps=90))
    clock = iter((0.002, 0.008, 0.013, 0.019))
    monkeypatch.setitem(
        trace.timed_detect.__globals__, "time",
        SimpleNamespace(monotonic=clock.__next__, thread_time=lambda: 0),
    )
    first, second = object(), object()
    # Record two completions before the consumer catches up. A mode switch
    # before the first result is consumed must not change its attribution.
    trace.timed_detect(primary, first)
    trace.timed_detect(fallback.detector, second)
    fallback.active = True
    trace.record(first, 0.001, 0, 10.0)
    trace.record(second, 0.012, 1 / 90, 9.99)
    output = StringIO()
    trace.write(output)
    rows = list(csv.DictReader(output.getvalue().splitlines()))
    assert [row["mode"] for row in rows] == ["primary", "fallback"]
    assert [row["input_index"] for row in rows] == ["0", "1"]
    assert [row["missed_10ms"] for row in rows] == ["1", "0"]
    assert float(rows[0]["delivery_decode_ms"]) == 1
    assert float(rows[0]["convert_queue_ms"]) == 1
    assert float(rows[0]["detector_ms"]) == 6
    assert float(rows[0]["ordered_result_tracking_count_ms"]) == 2
    assert not trace.pending
