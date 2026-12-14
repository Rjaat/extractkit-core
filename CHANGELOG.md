# Changelog

## 0.2.0 — 2026-12-14

- **License changed to MIT.** The package is original code with no runtime dependency on Halo;
  the copy inside the competition fork keeps that repository's license, which is separate.
  No scoring changes, so 0.1.1 and 0.2.0 produce identical numbers.

## 0.1.1 — 2026-12-14

- Standalone repository: CI on Python 3.9–3.13, build/install job, badges.
- `docs/METRICS.md`: the definitions, normalization rules and the ISO-date caveat.
- `examples/earnings_release.py`: normalized vs page-formatted output side by side.
- Project URLs point at this repository instead of the competition branch.
- No scoring changes; 0.1.0 and 0.1.1 produce identical numbers.

## 0.1.0 — 2026-12-14

- First release: `schemas`, `scorer`, `reward`, plus the data-pipeline helpers.
- Four families (product, job, financial, recipe), micro field-F1, lexical fabrication rate,
  reward `clip(0.4·valid + 0.5·f1 − 0.1·fabrication, 0, 1)`.
