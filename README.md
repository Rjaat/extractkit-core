# extractkit-core

`pip install extractkit-core` → `import extractkit`

Schema-driven extraction for LLM output: four JSON schemas, field-F1 scoring against gold
objects, a fabrication heuristic, and a stdlib-only reward for SFT/GRPO. **No dependencies** —
it runs on a bare Python image, which is why the eval commands in the Halo competition
submissions can score a model without installing anything.

```python
from extractkit.schemas import SCHEMAS, validate
from extractkit.scorer import score_item, extract_json
from extractkit.reward import reward
```

## Quick start

```python
item = {
    "id": "MSFT-2026-10-28",
    "family": "financial",
    "gold": {
        "period_end": "2026-09-30", "revenue": 92279.0,
        "net_income": 36629.0, "eps_diluted": 4.92, "currency": "USD",
    },
    "source_text": "Revenue was $92,279 million ... net income $36,629 million ... diluted EPS $4.92 ...",
}

out = '{"period_end": "2026-09-30", "revenue": 92279, "net_income": 36629, "eps_diluted": 4.92, "currency": "USD"}'

score_item(out, item)
# {'id': 'MSFT-2026-10-28', 'valid': True, 'f1': 1.0, 'fabrication': 0.2,
#  'parsed': True, 'errors': []}

reward(out, item)
# {'reward': 0.88, 'id': ..., 'valid': True, 'f1': 1.0, 'fabrication': 0.2, ...}
```

`valid` means a parseable JSON object that passes the family schema. `f1` is micro field-F1
over leaf values (numbers with tolerance, string lists as sets). `fabrication` is the share of
non-null predicted values with no lexical support in `source_text` — an ISO date scores as
fabricated when the page writes "September 30, 2026", which is why the reward keeps it a
small term rather than a gate.

## What is in the box

| Module | Purpose |
|---|---|
| `extractkit.schemas` | `SCHEMAS` (product/job/financial/recipe), `validate`, currency list |
| `extractkit.scorer` | `extract_json`, `score_item`, `fabrication_rate`, normalization helpers |
| `extractkit.reward` | `reward(completion, item, weights)` = clip(0.4·valid + 0.5·F1 − 0.1·fabrication, 0, 1) |
| `extractkit.generator` | deterministic synthetic items and schema-conforming JSON |
| `extractkit.dedup` | near-duplicate detection over source text |
| `extractkit.general` | 40-item general-ability check (math/knowledge/instruction/tool use) |
| `extractkit.discover`, `scrape`, `augment`, `augment_prog`, `label` | optional data-pipeline helpers (network/LLM calls only where named) |

The core scoring path is pure stdlib and side-effect free; the pipeline helpers are included
for reproducibility of the datasets, not needed to score a model.

## Tests

```bash
python -m unittest discover -s tests
# 28 tests
```

## Provenance

This is the evaluator behind the financial-extraction and web-extraction entries in the Halo
competition (`ft-hf`, `ft-gpt-oss`, `ft-nemotron`, `ft-meta`, `ft-gemma`, `ft-qwen4`). The
scoring definitions are documented in the repository's `docs/project/DATA-DESIGN.md`.

## License

Halo License: Apache License 2.0 plus supplemental terms (training-as-a-service threshold and
attribution). A complete copy is in `LICENSE`; the Apache text is in `APACHE-2.0.txt`. Any
redistribution must carry the same terms.
