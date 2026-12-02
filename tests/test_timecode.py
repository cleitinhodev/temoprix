from fractions import Fraction as F

import pytest

from temoprix.core.parsing import ParseError
from temoprix.core.timecode import (RATES, add_timecodes, convert_timecode, frames_to_seconds,
                                    frames_to_timecode, seconds_to_frames, timecode_to_frames)


@pytest.mark.parametrize("frames,tc", [
    (0, "00:00:00;00"), (1799, "00:00:59;29"), (1800, "00:01:00;02"), (17982, "00:10:00;00"),
    (107892, "01:00:00;00"), (17981, "00:09:59;29"), (3596, "00:01:59;28"), (3598, "00:02:00;02"),
])
def test_drop_frame_2997(frames, tc):
    r = RATES["29.97df"]
    assert frames_to_timecode(frames, r) == tc
    assert timecode_to_frames(tc, r) == frames


def test_drop_frame_roundtrip_exhaustive():
    for key in ("29.97df", "59.94df"):
        r = RATES[key]
        for f in range(0, 300000, 7):
            assert timecode_to_frames(frames_to_timecode(f, r), r) == f


def test_drop_frame_5994():
    r = RATES["59.94df"]
    assert frames_to_timecode(3600, r) == "00:01:00;04"
    assert frames_to_timecode(215784, r) == "01:00:00;00"


def test_non_drop():
    r = RATES["25"]
    assert frames_to_timecode(25 * 3600 + 12, r) == "01:00:00:12"
    assert timecode_to_frames("01:00:00:12", r) == 90012
    assert timecode_to_frames("-00:00:01:00", r) == -25


def test_invalid():
    with pytest.raises(ParseError):
        timecode_to_frames("00:01:00;00", RATES["29.97df"])  # skipped label
    with pytest.raises(ParseError):
        timecode_to_frames("00:00:00:25", RATES["25"])
    with pytest.raises(ParseError):
        timecode_to_frames("abc", RATES["24"])


def test_seconds_exact():
    r = RATES["23.976"]
    assert frames_to_seconds(24, r) == F(1001, 1000)
    assert seconds_to_frames(F(1001, 1000), r) == 24
    assert frames_to_seconds(107892, RATES["29.97df"]) == F(107892 * 1001, 30000)


def test_convert_and_add():
    assert convert_timecode("00:00:01:00", RATES["25"], RATES["50"]) == "00:00:01:00"
    assert convert_timecode("01:00:00:00", RATES["24"], RATES["25"]) == "01:00:00:00"
    assert add_timecodes("00:00:10:20", "00:00:05:10", RATES["24"]) == "00:00:16:06"
    assert add_timecodes("00:00:10:20", "00:00:15:00", RATES["24"], subtract=True) == "-00:00:04:04"
