"""Command line: first-order-check demo | screen | cost."""

from __future__ import annotations

import argparse
import json
from importlib import resources
from pathlib import Path

from first_order_check import __version__
from first_order_check.cost import Order, full_cost, payment_note
from first_order_check.screen import read_list, screen


def show_cost(order: Order) -> str:
    r = full_cost(order)
    rows = [f"  {label:<42}{value:>12,.0f}" for label, value in r.lines]
    rows.append(f"  {'Total cost to serve':<42}{r.total_cost:>12,.0f}")
    rows.append(f"  {'Revenue':<42}{order.revenue:>12,.0f}")
    rows.append(f"  {'Margin':<42}{r.margin:>12,.0f}  ({r.margin_rate:.1%})")
    return "\n".join(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="first-order-check")
    parser.add_argument("--version", action="version", version=f"first-order-check {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("demo", help="run the three checks on a MODEL order")
    s = sub.add_parser("screen", help="screen a name against a downloaded list (CSV)")
    s.add_argument("name")
    s.add_argument("--list", type=Path, required=True)
    c = sub.add_parser("cost", help="full cost to serve from an order JSON")
    c.add_argument("order", type=Path)
    c.add_argument("--terms", default="open-account")
    args = parser.parse_args(argv)

    base = resources.files("first_order_check").joinpath("examples")
    if args.command == "screen":
        hits = screen(args.name, read_list(args.list))
        for h in hits:
            print(
                f"REVIEW  {h.entry.name} ({h.entry.source}) via {h.matched_name!r}, score {h.score}"
            )
        print(f"{len(hits)} candidates to review by a person")
        return 1 if hits else 0
    if args.command == "cost":
        order = Order(**json.loads(args.order.read_text()))
        print(show_cost(order))
        rank, note = payment_note(args.terms)
        print(f"Payment terms {args.terms} (seller risk {rank} of 4): {note}")
        return 0
    with resources.as_file(base) as folder:
        entries = read_list(folder / "model_list.csv")
        order = Order(**json.loads((folder / "model_order.json").read_text()))
    print("MODEL data: an invented buyer, an invented screening list and an invented order.")
    print("1. Screening the buyer 'Blue Harbor Trading Co.'")
    for h in screen("Blue Harbor Trading Co.", entries):
        print(f"   REVIEW {h.entry.name} ({h.entry.source}), score {h.score}")
    print("2. Full cost to serve")
    print(show_cost(order))
    for terms in ("open-account", "letter-of-credit"):
        rank, note = payment_note(terms)
        print(f"3. {terms} (seller risk {rank} of 4): {note}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
