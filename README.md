# extractkit-core

[![CI](https://github.com/Rjaat/extractkit-core/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Rjaat/extractkit-core/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/extractkit-core.svg)](https://pypi.org/project/extractkit-core/)
[![Python](https://img.shields.io/pypi/pyversions/extractkit-core.svg)](https://pypi.org/project/extractkit-core/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

`pip install extractkit-core` → `import extractkit`

Schema-driven evaluation for structured extraction from LLM output: four JSON schemas,
micro field-F1 against a gold object, a lexical fabrication check, and a stdlib-only reward
for SFT/GRPO. **Zero dependencies** — it runs on a bare Python image, so an evaluation command
can score a model without installing anything else.

```python
from extractkit.schemas import SCHEMAS, validate
from extractkit.scorer import score_item, extract_json
from extractkit.reward import reward
```

## Why this exists

The package started as the evaluator for a set of model post-training experiments. The
constraint was hard: the scoring command had to run on a machine where nothing could be
installed, so the scorer had to be importable with no third-party packages — and it had to
report more than accuracy, because an extraction that is schema-valid but invents a number
should not look as good as one that matches the page.

The result is small on purpose. The scoring path is stdlib only; the pipeline helpers
(synthetic data, scraping, augmentation) are included for reproducibility, not required to
score a model.

## Quick start

```python
from extractkit.scorer import score_item
from extractkit.reward import reward

item = {
    "id": "MSFT-2026-10-28",
    "family": "financial",
    "gold": {
        "period_end": "2026-09-30", "revenue": 92279.0, "net_income": 36629.0,
        "eps_diluted": 4.92, "currency": "USD",
    },
    "source_text": "Revenue was $92,279 million ... net income $36,629 million ... diluted EPS $4.92 ...",
}

completion = '{"period_end": "2026-09-30", "revenue": 92279, "net_income": 36629, "eps_diluted": 4.92, "currency": "USD"}'

score_item(completion, item)
# {'id': 'MSFT-2026-10-28', 'valid': True, 'f1': 1.0, 'fabrication': 0.2, 'parsed': True, 'errors': []}

reward(completion, item)
# {'reward': 0.88, 'id': ..., 'valid': True, 'f1': 1.0, 'fabrication': 0.2, ...}
```

A runnable version is in [`examples/earnings_release.py`](examples/earnings_release.py):

```text
$ python examples/earnings_release.py
normalized output (ISO date, USD millions)
  valid=True  f1=1.00  fabrication=0.20  reward=0.88
page-formatted output (long date, raw dollars)
  valid=True  f1=0.40  fabrication=0.40  reward=0.56
```

The second line is the useful one: the model copied the page faithfully, so the date is
supported, but it ignored the requested units and the ISO format — F1 drops and the reward
drops with it.

## The three numbers

| Number | Question | Range |
|---|---|---|
| `valid` | Parseable JSON object that passes the family schema? | `True` / `False` |
| `f1` | Micro field-F1 over leaf values (numbers with tolerance, string lists as sets) | 0–1 |
| `fabrication` | Share of non-null predicted values with no lexical support in the page | 0–1 |

The reward is `clip(0.4·valid + 0.5·f1 − 0.1·fabrication, 0, 1)`.

The definitions, the normalization rules, the exact ISO-date caveat and what each number
does **not** capture are in [`docs/METRICS.md`](docs/METRICS.md). Read that before comparing
scores across tasks.

## What is in the box

| Module | Purpose |
|---|---|
| `extractkit.schemas` | `SCHEMAS` (product / job / financial / recipe), `validate`, currencies |
| `extractkit.scorer` | `extract_json`, `score_item`, `field_f1`, `fabrication_rate`, normalization |
| `extractkit.reward` | `reward(completion, item, weights)` with the frozen 0.4/0.5/0.1 weights |
| `extractkit.generator` | deterministic synthetic items and schema-conforming JSON |
| `extractkit.dedup` | near-duplicate detection over source text |
| `extractkit.general` | 40-item general-ability check (math / knowledge / instruction / tool use) |
| `extractkit.discover`, `scrape`, `augment`, `augment_prog`, `label` | optional pipeline helpers (network or LLM calls only where named) |

## Used by

The same definitions scored these six Halo competition entries, so their base/tuned numbers
are directly comparable:

| Track | Model | Task | Writeup |
|---|---|---|---|
| `ft-hf` | Qwen3-4B-Instruct-2507 | web → JSON | [writeup](https://rjaat-qwen3-4b-web-extract-writeup.static.hf.space/) |
| `ft-gpt-oss` | GPT-OSS-20B | web → JSON | [writeup](https://rjaat-qwen3-4b-web-extract-writeup.static.hf.space/gpt-oss.html) |
| `ft-nemotron` | Nemotron-3.5-Lightning | web → JSON | [writeup](https://rjaat-qwen3-4b-web-extract-writeup.static.hf.space/nemotron.html) |
| `ft-meta` | Muse-Glimmer-30B | web → JSON | [writeup](https://rjaat-qwen3-4b-web-extract-writeup.static.hf.space/muse-glimmer.html) |
| `ft-gemma` | Gemma-4-26B-A4B | earnings release → metrics | [writeup](https://rjaat-qwen3-4b-web-extract-writeup.static.hf.space/gemma-fin.html) |
| `ft-qwen4` | Qwen4-35B-A3B | earnings release → metrics | [writeup](https://rjaat-qwen3-4b-web-extract-writeup.static.hf.space/qwen4.html) |

## Development

```bash
python -m venv .venv && . .venv/bin/activate
python -m pip install -e .
python -m unittest discover -s tests -v      # 28 tests, no network
python -m build                              # wheel + sdist
```

CI runs the suite on Python 3.9, 3.10, 3.11, 3.12 and 3.13, then builds and installs the
wheel in a clean environment.

## License

MIT — see [`LICENSE`](LICENSE).

The code was written for this project and has no runtime dependency on Halo; the copy inside the
Halo competition fork is distributed under that repository's own license, which is separate from
this package.

The PyPI name is `extractkit-core` because `extractkit` was already taken; the import name is
`extractkit`.
