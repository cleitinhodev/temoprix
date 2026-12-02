from temoprix.core.history import History


def test_history_add_limit_and_repeat():
    h = History(limit=3)
    for i in range(5):
        h.add("calc", f"{i}h", f"0{i}:00:00")
    assert len(h.entries) == 3 and h.entries[0].expression == "4h"
    h.add("calc", "4h", "04:00:00")
    assert len(h.entries) == 3


def test_csv_and_json_roundtrip():
    h = History()
    h.add("Conversor", "1 h", "60 min")
    h.add("Datas", "a; b", "x")
    text = h.to_csv()
    assert text.splitlines()[0] == "Data/hora;Ferramenta;Cálculo;Resultado"
    assert '"a; b"' in text
    h2 = History()
    h2.load_json(h.to_json())
    assert h2.entries == h.entries
    h2.load_json("garbage")
    assert h2.entries == []
