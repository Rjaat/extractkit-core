# Changelog

## 0.2.1 — 2026-12-14

- Remove internal wording from docstrings and docs (no "judges", no internal document paths,
  no organization-specific policy term). No behavior or scoring change.
- Fix the README license badge, which still said Halo after the 0.2.0 relicensing.
- Replace one tool-use fixture string that named an unrelated project.

## 0.2.0 — 2026-12-14

- **License changed to MIT.** The package is original code with no runtime dependency on Halo;
  the copy inside the repository it was developed in keeps that repository's license, which
  is separate.
  No scoring changes, so 0.1.1 and 0.2.0 produce identical numbers.

## 0.1.1 — 2026-12-14

- Standalone repository: CI on Python 3.9–3.13, build/install job, badges.
- `docs/METRICS.md`: the definitions, normalization rules and the ISO-date caveat.
- `examples/earnings_release.py`: normalized vs page-formatted output side by side.
- Project URLs point at this repository.
- No scoring changes; 0.1.0 and 0.1.1 produce identical numbers.

## 0.1.0 — 2026-12-14

- First release: `schemas`, `scorer`, `reward`, plus the data-pipeline helpers.
- Four families (product, job, financial, recipe), micro field-F1, lexical fabrication rate,
  reward `clip(0.4·valid + 0.5·f1 − 0.1·fabrication, 0, 1)`.
