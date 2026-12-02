"""List Portuguese UI strings that have no English translation yet.

Usage: python scripts/check_i18n.py   (exit code 1 when something is missing)
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

UI = ROOT / "src" / "temoprix" / "ui"


def collect() -> list[str]:
    found: list[str] = []
    for path in sorted(UI.rglob("*.py")):
        if path.name == "strings_en.py":
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if (isinstance(node, ast.Call) and getattr(node.func, "id", None) in ("tr", "plural")):
                for arg in node.args:
                    if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                        found.append(arg.value)
            if isinstance(node, ast.ClassDef):
                for stmt in node.body:
                    if (isinstance(stmt, ast.Assign) and isinstance(stmt.value, ast.Constant)
                            and getattr(stmt.targets[0], "id", "") in ("title", "subtitle")):
                        found.append(stmt.value.value)
    from temoprix.ui.i18n import ERRORS_PT
    from temoprix.ui.pages.age import PLANETS
    from temoprix.ui.pages.converter import YEAR_MODE_LABELS
    from temoprix.ui.pages.timesheet import DAYS
    found += list(ERRORS_PT.values()) + [p for p, _ in PLANETS] + list(YEAR_MODE_LABELS.values())
    found += list(DAYS)
    seen, out = set(), []
    for s in found:
        if s and s not in seen:
            seen.add(s)
            out.append(s)
    return out


def main() -> int:
    from temoprix.ui.strings_en import EN
    missing = [s for s in collect() if s not in EN]
    for s in missing:
        print(repr(s))
    print(f"{len(missing)} missing", file=sys.stderr)
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
