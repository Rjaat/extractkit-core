# Scoring structured extraction: the three numbers

`extractkit-core` scores one JSON extraction against a gold object and the source page.
Three numbers come out, and they answer three different questions:

| Number | Question | Range |
|---|---|---|
| `valid` | Is there a parseable JSON object that passes the family schema? | `True` / `False` |
| `f1` | How many leaf values match the gold object? | 0–1 |
| `fabrication` | How many predicted values have no lexical support in the page? | 0–1 |

The training reward combines them: `0.4·valid + 0.5·f1 − 0.1·fabrication`, clipped to
`[0, 1]`.

## 1. `valid` — schema validity

`extract_json` returns the first balanced `{...}` object in the completion, so a model may
wrap the object in prose or a Markdown fence. The object is then checked against the family
schema (`product`, `job`, `financial`, `recipe`): required keys, types, enums. `valid` is
`True` only when the object parses **and** the schema returns no errors.

A completion with no JSON object gets `valid=False`, `f1=0`, and `fabrication=1.0`: there is
nothing to match and nothing that can be supported. That is deliberate — a missing answer
must not look cheaper than a wrong one.

## 2. `f1` — micro field-F1 over leaf values

Both objects are flattened to `(path, value)` pairs. Scalars compare on normalized equality:

- numbers: `math.isclose(rel_tol=1e-6, abs_tol=1e-9)`, so `100`, `100.0` and `100.0000001`
  match;
- strings: casefolded, `-`/`_` become spaces, whitespace collapsed, so `In Stock` and
  `in_stock` match;
- lists of strings: compared as **sets** at their path, so reordering requirements or
  ingredients costs nothing;
- `null` vs `null`: a true positive; gold value vs `null`: a false negative; gold `null` vs a
  value: a false positive.

The count is micro-F1: `2·TP / (2·TP + FP + FN)` over every leaf, not an average of per-field
F1s. A wrong revenue therefore costs the same as a wrong currency; a missing optional field
costs one negative, not a whole field. When both objects are empty, F1 is defined as 1.0.

What F1 does **not** capture: whether a wrong value is plausible, and whether the model
followed the requested units. A prediction in raw dollars against a gold in millions is
simply a mismatch, not a separate error class.

## 3. `fabrication` — lexical support in the page

For every non-null predicted value, `fabrication_rate` asks whether the value can be found in
`source_text`:

- numbers are matched by their digits after removing commas, spaces and dots, with `K`
  shorthand expanded, so `$92,279 million` supports `92279` and `$60-120K` supports `60000`
  and `120000`;
- strings are normalized like F1 and pass on a substring match, or when at least 80% of their
  tokens occur in the page;
- a few fields have phrase lists: `currency` accepts the symbol, `salary_period` accepts
  "per hour"/"annual", `availability` accepts "in stock"/"sold out"/"preorder".

The rate is `unsupported / total`, over all non-null leaves.

**The ISO-date caveat.** The check is lexical. A correct date normalized to `2026-09-30`
against a page that writes "September 30, 2026" is usually counted as unsupported: the
normalized form is not a substring, and the token overlap (`2026`, `30`) is below 0.8. On
earnings releases this single field contributes about one fifth of a five-field object, which
is why the competition results report fabrication around 0.19 without claiming the numbers
are invented. The numeric fields are grounded by their digits. Conversely, a **wrong** value
copied from elsewhere on the page is not fabricated by this definition. This is a lexical
heuristic, not a semantic honesty check.

## 4. The reward

```python
r = clip(0.4 * valid + 0.5 * f1 - 0.1 * fabrication, 0, 1)
```

The weights are frozen in the training recipe:

- **0.5 on F1** — the task is extraction, so matching the gold is the main signal;
- **0.4 on validity** — an unparseable object is a failed extraction, not a near miss, so
  validity carries almost as much as the fields;
- **0.1 on fabrication** — a penalty, not a gate: a correct value reformatted (the ISO date)
  should lose a little, not zero the sample. The term exists to make copying unsupported
  numbers unattractive, not to adjudicate truth.

Because the reward is clipped, an unparseable completion scores 0 and a perfect extraction
with one reformatted date scores 0.98. The White Circle policy term used during training is a
separate semantic-honesty signal and is not part of this package.

## Reproduce

```python
from extractkit.scorer import score_item
from extractkit.reward import reward

score_item(completion, item)
# {'id': ..., 'valid': True, 'f1': 1.0, 'fabrication': 0.2, 'parsed': True, 'errors': []}

reward(completion, item)
# {'reward': 0.88, 'id': ..., 'valid': True, 'f1': 1.0, 'fabrication': 0.2, ...}
```

`tests/test_extractkit.py` pins the normalization, the set behavior, the ISO-date caveat and
the reward bounds. The definitions were used unchanged for the six Halo competition entries
listed in the README.
