from pathlib import Path

import pytest

from first_order_check.cli import main
from first_order_check.cost import Order, full_cost, payment_note
from first_order_check.screen import Entry, normalize, screen

ORDER = Order(100.0, 60.0, 5.0, 0.0, 5.0, 2.0, 1.0, 73, 0.10, 0.0, 0.0)


def test_normalize_drops_legal_forms_and_accents() -> None:
    assert normalize("Société Générale Ltd.") == "societe generale"


def test_screen_finds_alias_and_ignores_distant_names() -> None:
    entries = [
        Entry("Alpha Trading Company Limited", ("Alfa Trading",), "X"),
        Entry("Zeta", (), "Y"),
    ]
    hits = screen("Alpha Trading Co", entries)
    assert [h.entry.source for h in hits] == ["X"]
    assert screen("Completely Different", entries) == []


def test_full_cost_includes_financing() -> None:
    r = full_cost(ORDER)
    financing = dict(r.lines)["Financing 73 days to cash"]
    assert financing == pytest.approx(2.0)
    assert r.margin == pytest.approx(100 - 60 - 5 - 5 - 2 - 1 - 2)


def test_payment_terms_rank_and_reject_unknown() -> None:
    assert payment_note("cash-in-advance")[0] < payment_note("open-account")[0]
    with pytest.raises(ValueError):
        payment_note("handshake")


def test_screen_command_exit_code(tmp_path: Path) -> None:
    lst = tmp_path / "list.csv"
    lst.write_text("name,alt_names,source\nAlpha Trading Limited,,X\n")
    assert main(["screen", "Alpha Trading", "--list", str(lst)]) == 1
    assert main(["screen", "Omega", "--list", str(lst)]) == 0


def test_demo(capsys) -> None:  # type: ignore[no-untyped-def]
    assert main(["demo"]) == 0
    out = capsys.readouterr().out
    assert "REVIEW" in out and "Margin" in out
