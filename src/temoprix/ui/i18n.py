"""Tiny translation layer: Portuguese source strings, English dictionary."""

from __future__ import annotations

from .strings_en import EN

_lang = "pt"


def set_language(lang: str) -> None:
    global _lang
    _lang = "en" if lang == "en" else "pt"


def language() -> str:
    return _lang


def tr(text: str) -> str:
    if _lang == "en":
        return EN.get(text, text)
    return text


ERRORS_PT = {
    "empty": "Campo vazio.",
    "invalid": "Não entendi: “{d}”.",
    "invalid_number": "Número inválido: “{d}”.",
    "unknown_unit": "Unidade desconhecida: “{d}”.",
    "invalid_clock": "Horário inválido: “{d}”.",
    "invalid_time": "Horário inválido: “{d}”. Use 08:30, 8h30 ou 0830.",
    "invalid_timecode": "Timecode inválido: “{d}”.",
    "incomplete_pair": "Par de batidas incompleto: “{d}”.",
    "division_by_zero": "Divisão por zero.",
}


def error_text(exc: Exception) -> str:
    code = getattr(exc, "code", None)
    detail = getattr(exc, "detail", "")
    if code in ERRORS_PT:
        return tr(ERRORS_PT[code]).format(d=detail)
    if isinstance(exc, ZeroDivisionError):
        return tr("Divisão por zero.")
    if isinstance(exc, OverflowError):
        return tr("Data fora do intervalo suportado (anos 1 a 9999).")
    return tr("Erro: {d}").format(d=exc)
