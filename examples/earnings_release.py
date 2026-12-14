"""Score two extractor outputs against one earnings release.

Run:  python examples/earnings_release.py
No network, no API key, no dependencies beyond the package.
"""

from __future__ import annotations

import json

from extractkit.reward import reward
from extractkit.scorer import score_item

SOURCE = """Microsoft Corporation (NASDAQ: MSFT) today announced results for the quarter
ended September 30, 2026. Revenue was $92,279 million, an increase of 18% year over year.
Net income was $36,629 million and diluted earnings per share was $4.92. All figures are in
US dollars."""

ITEM = {
    "id": "MSFT-2026-10-28",
    "family": "financial",
    "gold": {
        "period_end": "2026-09-30",
        "revenue": 92279.0,
        "net_income": 36629.0,
        "eps_diluted": 4.92,
        "currency": "USD",
    },
    "source_text": SOURCE,
}

GOOD = json.dumps(ITEM["gold"])  # normalized: ISO date, USD millions

RAW = json.dumps(
    {
        "period_end": "September 30, 2026",  # page wording, not ISO
        "revenue": 92279000000,  # raw dollars, not millions
        "net_income": 36629000000,
        "eps_diluted": 4.92,
        "currency": "USD",
    }
)


def show(label: str, completion: str) -> None:
    s = score_item(completion, ITEM)
    r = reward(completion, ITEM)
    print(f"{label}")
    print(f"  valid={s['valid']}  f1={s['f1']:.2f}  fabrication={s['fabrication']:.2f}  reward={r['reward']:.2f}")


if __name__ == "__main__":
    show("normalized output (ISO date, USD millions)", GOOD)
    show("page-formatted output (long date, raw dollars)", RAW)
