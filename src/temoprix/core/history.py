"""Calculation history (pure model + CSV/JSON helpers)."""

from __future__ import annotations

import csv
import io
import json
from dataclasses import asdict, dataclass, field
from datetime import datetime


@dataclass(frozen=True)
class HistoryEntry:
    tool: str
    expression: str
    result: str
    timestamp: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


class History:
    def __init__(self, limit: int = 500):
        self.limit = limit
        self.entries: list[HistoryEntry] = []

    def add(self, tool: str, expression: str, result: str) -> HistoryEntry:
        entry = HistoryEntry(tool, expression, result)
        if self.entries and (self.entries[0].tool, self.entries[0].expression,
                             self.entries[0].result) == (tool, expression, result):
            return self.entries[0]  # ignore exact repeats
        self.entries.insert(0, entry)
        del self.entries[self.limit:]
        return entry

    def clear(self) -> None:
        self.entries.clear()

    def to_csv(self, delimiter: str = ";", headers=("Data/hora", "Ferramenta", "Cálculo",
                                                    "Resultado")) -> str:
        buf = io.StringIO()
        w = csv.writer(buf, delimiter=delimiter, lineterminator="\r\n")
        w.writerow(headers)
        for e in self.entries:
            w.writerow([e.timestamp, e.tool, e.expression, e.result])
        return buf.getvalue()

    def to_json(self) -> str:
        return json.dumps([asdict(e) for e in self.entries], ensure_ascii=False)

    def load_json(self, text: str) -> None:
        try:
            data = json.loads(text or "[]")
            self.entries = [HistoryEntry(**d) for d in data if isinstance(d, dict)][: self.limit]
        except (ValueError, TypeError):
            self.entries = []
