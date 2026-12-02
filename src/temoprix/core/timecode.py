"""SMPTE timecode (HH:MM:SS:FF) with drop-frame support, exact frame rates."""

from __future__ import annotations

import re
from dataclasses import dataclass
from fractions import Fraction

from .parsing import ParseError


@dataclass(frozen=True)
class FrameRate:
    key: str
    label: str
    fps: Fraction           # exact rate, e.g. 30000/1001
    drop_frame: bool = False

    @property
    def nominal(self) -> int:
        """Integer frame count used by the timecode labels (30 for 29.97)."""
        return round(self.fps)


FRAME_RATES: tuple[FrameRate, ...] = (
    FrameRate("23.976", "23,976 (24000/1001)", Fraction(24000, 1001)),
    FrameRate("24", "24", Fraction(24)),
    FrameRate("25", "25 (PAL)", Fraction(25)),
    FrameRate("29.97df", "29,97 drop-frame (NTSC)", Fraction(30000, 1001), True),
    FrameRate("29.97", "29,97 non-drop", Fraction(30000, 1001)),
    FrameRate("30", "30", Fraction(30)),
    FrameRate("48", "48", Fraction(48)),
    FrameRate("50", "50", Fraction(50)),
    FrameRate("59.94df", "59,94 drop-frame", Fraction(60000, 1001), True),
    FrameRate("59.94", "59,94 non-drop", Fraction(60000, 1001)),
    FrameRate("60", "60", Fraction(60)),
    FrameRate("120", "120", Fraction(120)),
)
RATES = {r.key: r for r in FRAME_RATES}

_TC_RE = re.compile(r"^\s*(-)?\s*(\d+)[:;.](\d{1,2})[:;.](\d{1,2})[:;.,](\d{1,3})\s*$")


def _drop_per_minute(rate: FrameRate) -> int:
    return 2 * (rate.nominal // 30)  # 2 for 29.97, 4 for 59.94


def frames_to_timecode(frames: int, rate: FrameRate) -> str:
    """Frame number -> ``HH:MM:SS:FF`` (``;`` before frames for drop-frame)."""
    sign = "-" if frames < 0 else ""
    frames = abs(int(frames))
    fps = rate.nominal
    if rate.drop_frame:
        drop = _drop_per_minute(rate)
        per_10min = fps * 600 - drop * 9
        per_min = fps * 60 - drop
        d, m = divmod(frames, per_10min)
        if m > drop:
            frames += drop * 9 * d + drop * ((m - drop) // per_min)
        else:
            frames += drop * 9 * d
    ff = frames % fps
    ss = (frames // fps) % 60
    mm = (frames // (fps * 60)) % 60
    hh = frames // (fps * 3600)
    sep = ";" if rate.drop_frame else ":"
    return f"{sign}{hh:02d}:{mm:02d}:{ss:02d}{sep}{ff:02d}"


def timecode_to_frames(tc: str, rate: FrameRate) -> int:
    m = _TC_RE.match(tc or "")
    if not m:
        raise ParseError("invalid_timecode", tc)
    neg, hh, mm, ss, ff = m.group(1), *(int(g) for g in m.groups()[1:])
    fps = rate.nominal
    if mm > 59 or ss > 59 or ff >= fps:
        raise ParseError("invalid_timecode", tc)
    total = ((hh * 60 + mm) * 60 + ss) * fps + ff
    if rate.drop_frame:
        drop = _drop_per_minute(rate)
        if ss == 0 and ff < drop and mm % 10 != 0:
            raise ParseError("invalid_timecode", tc)  # label skipped in drop-frame
        total_minutes = hh * 60 + mm
        total -= drop * (total_minutes - total_minutes // 10)
    return -total if neg else total


def frames_to_seconds(frames: int, rate: FrameRate) -> Fraction:
    return Fraction(frames) / rate.fps


def seconds_to_frames(seconds, rate: FrameRate) -> int:
    """Nearest frame (halves rounded up)."""
    x = Fraction(seconds) * rate.fps
    return int((abs(x) + Fraction(1, 2)).__floor__()) * (1 if x >= 0 else -1)


def convert_timecode(tc: str, src: FrameRate, dst: FrameRate) -> str:
    """Same real time expressed at another frame rate (nearest frame)."""
    secs = frames_to_seconds(timecode_to_frames(tc, src), src)
    return frames_to_timecode(seconds_to_frames(secs, dst), dst)


def add_timecodes(a: str, b: str, rate: FrameRate, subtract: bool = False) -> str:
    fa, fb = timecode_to_frames(a, rate), timecode_to_frames(b, rate)
    return frames_to_timecode(fa - fb if subtract else fa + fb, rate)
