from fractions import Fraction
from types import SimpleNamespace

import av
import pytest

from attendance_camera.capture import LatestFrame


@pytest.mark.parametrize("fps", [30, 46, 58, 60, 90])
def test_burst_keeps_source_timing_and_drops_oldest_on_overflow(monkeypatch, fps):
    camera = LatestFrame("rtsp://test/cam", capacity=3, max_width=1280)

    class Source:
        streams = SimpleNamespace(video=[SimpleNamespace(average_rate=Fraction(fps, 1))])

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def decode(self, video):
            for i in range(5):
                frame = av.VideoFrame(1920, 1080, "yuv420p")
                frame.pts = i
                frame.time_base = Fraction(1, fps)
                yield frame
            camera.stop_event.set()

    monkeypatch.setattr(av, "open", lambda *args, **kwargs: Source())
    # Five camera frames arrive together in a single TCP burst.
    monkeypatch.setattr("attendance_camera.capture.time.monotonic", lambda: 42)
    camera._read()
    packets = [camera.read()[0] for _ in range(3)]
    assert camera.source_fps == fps
    assert [p.sequence for p in packets] == [3, 4, 5]
    assert packets[0].image.shape == (720, 1280, 3)
    assert packets[2].media_time - packets[0].media_time == pytest.approx(2 / fps)
    assert camera.read() == (None, None)


def test_latest_only_for_low_rate_profiles():
    camera = LatestFrame("rtsp://test/cam")
    camera._push(None, 0.1, 0.1)
    camera._push(None, 0.2, 0.2)
    assert camera.read(timeout=0)[0].sequence == 2
    assert camera.read(timeout=0) == (None, None)
