"""The full cost of serving one order, and what is left of the margin."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Order:
    revenue: float  # price agreed with the buyer, in the seller's currency
    product_cost: float  # cost of the goods sold
    freight_and_insurance: float  # the part the seller pays under the agreed Incoterm
    duties_paid_by_seller: float  # only under DDP; otherwise 0
    distributor_or_agent_fee: float
    standards_and_certification: float  # one-time cost assigned to this order
    documents_and_bank_fees: float  # letter of credit, collection, certificates
    payment_days: int  # days from shipment to cash
    annual_cost_of_capital: float  # e.g. 0.08 for 8 percent a year
    currency_hedge_rate: float  # cost of hedging as a share of revenue; 0 if invoiced in USD
    warranty_and_returns_rate: float  # expected share of revenue


@dataclass(frozen=True)
class Result:
    lines: list[tuple[str, float]]
    total_cost: float
    margin: float
    margin_rate: float


def full_cost(o: Order) -> Result:
    financing = o.revenue * o.annual_cost_of_capital * o.payment_days / 365
    lines = [
        ("Product cost", o.product_cost),
        ("Freight and insurance paid by the seller", o.freight_and_insurance),
        ("Duties paid by the seller", o.duties_paid_by_seller),
        ("Distributor or agent", o.distributor_or_agent_fee),
        ("Standards and certification", o.standards_and_certification),
        ("Documents and bank fees", o.documents_and_bank_fees),
        (f"Financing {o.payment_days} days to cash", financing),
        ("Currency hedge", o.revenue * o.currency_hedge_rate),
        ("Warranty and returns", o.revenue * o.warranty_and_returns_rate),
    ]
    total = sum(v for _, v in lines)
    margin = o.revenue - total
    return Result(lines, total, margin, margin / o.revenue if o.revenue else 0.0)


TERMS = {
    "cash-in-advance": (
        1,
        "The buyer carries the risk that the goods are not delivered as agreed.",
    ),
    "letter-of-credit": (
        2,
        "A bank pays against complying documents; it does not certify the goods. "
        "Discrepant documents can still delay payment.",
    ),
    "documentary-collection": (
        3,
        "Banks hand over documents against payment or acceptance but do not promise to pay.",
    ),
    "open-account": (4, "The seller ships first and carries the full risk of non-payment."),
}


def payment_note(terms: str) -> tuple[int, str]:
    """Seller's risk rank (1 lowest) and what the terms leave uncovered."""
    if terms not in TERMS:
        raise ValueError(f"terms must be one of {sorted(TERMS)}")
    return TERMS[terms]
