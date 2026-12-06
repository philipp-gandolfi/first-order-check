# first-order-check

[![tests](https://github.com/philipp-gandolfi/first-order-check/actions/workflows/tests.yml/badge.svg)](https://github.com/philipp-gandolfi/first-order-check/actions/workflows/tests.yml)

**A first export order can lose money in ways the quote never showed. first-order-check runs three checks before you say yes: screen the buyer against a downloaded screening list, add up the full cost of serving the order, and state what the payment terms leave uncovered.**

Independent open-source project. Not affiliated with or endorsed by the International Trade Administration or any bank. A screening match is a reason to review, not a legal determination; this is not legal or export-control advice.

Status: `alpha` · Apache 2.0 · Python 3.11–3.13 · standard library at runtime

## Try it in two minutes

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/philipp-gandolfi/first-order-check?quickstart=1)

**No install:** open a codespace, wait until the terminal is ready (about two minutes), then run `first-order-check demo`. A codespace runs on the free monthly hours of your own GitHub account.

With pip:

```sh
git clone https://github.com/philipp-gandolfi/first-order-check
cd first-order-check
python3 -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e .
first-order-check demo
```

## What you will see

```text
MODEL data: an invented buyer, an invented screening list and an invented order.
1. Screening the buyer 'Blue Harbor Trading Co.'
   REVIEW MODEL Blue Harbour Trading Company Limited (MODEL list), score 1.0
2. Full cost to serve
  Product cost                                    78,000
  Freight and insurance paid by the seller         6,500
  Duties paid by the seller                            0
  Distributor or agent                             9,600
  Standards and certification                      4,000
  Documents and bank fees                          1,200
  Financing 75 days to cash                        1,973
  Currency hedge                                     480
  Warranty and returns                             1,200
  Total cost to serve                            102,953
  Revenue                                        120,000
  Margin                                          17,047  (14.2%)
3. open-account (seller risk 4 of 4): The seller ships first and carries the full risk of non-payment.
3. letter-of-credit (seller risk 2 of 4): A bank pays against complying documents; it does not certify the goods. Discrepant documents can still delay payment.
```

## The problem

Finding a distributor, meeting a standard, shipping, financing the wait for payment and covering returns can consume the margin that made an order look attractive. Payment risk and sanctions risk come on top. A small exporter often meets all of this for the first time on the first order.

## What it does

1. **Screen:** `first-order-check screen "Buyer Name" --list consolidated.csv` compares the buyer's name with every name and alias in a copy of the Consolidated Screening List that you downloaded from trade.gov. Legal forms and accents are ignored; close matches are listed for a person to review. No name leaves your computer.
2. **Full cost to serve:** `first-order-check cost order.json` adds product cost, freight and insurance under your Incoterm, duties under DDP, the distributor's fee, standards and certification, documents and bank fees, financing for the days until cash, currency hedging, and warranty and returns, and shows the margin that is left.
3. **Payment terms:** ranks cash in advance, letter of credit, documentary collection and open account by the seller's risk, and states what each leaves uncovered; a letter of credit, for example, pays against documents and does not certify the goods.

## Run the checks

```sh
pip install -e ".[test]" ruff==0.16.9 mypy==2.4.1
ruff check . && ruff format --check .
mypy
pytest -q
```

## Status: alpha

The screening is a string match on names; it misses entities listed under names that look different and flags harmless lookalikes. Always check candidates against the full list entry and the agencies' guidance. The cost model only adds what you enter. All demo data is invented and marked MODEL.

## How this was built

Requirements, decision rules and acceptance criteria by Philipp Gandolfi. Implemented with AI coding assistants (Claude, ChatGPT); the model that builds a change never reviews it. Acceptance is based on the tests in this repository.

The review fields this project reports (problem, change, what to check, cost, comparison, review date) follow [progress-test](https://github.com/philipp-gandolfi/progress-test).

## Releases and security

Every release carries the wheel, the source archive, an SBOM and signed build provenance. Verify a download with `gh attestation verify <file> --repo philipp-gandolfi/first-order-check`. Report a security problem privately, see [SECURITY.md](SECURITY.md).

## License

Apache 2.0, see [LICENSE](LICENSE).
