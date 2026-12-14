# Contributing

Small, dependency-free changes are welcome. The project is MIT licensed; by opening a pull
request you agree your contribution is licensed under the same terms.

## Development

```bash
python -m venv .venv && . .venv/bin/activate
python -m pip install -e .
python -m unittest discover -s tests -v
```

There is no linter or formatter to install; keep the code stdlib-only and Python 3.9
compatible. CI runs the same command on 3.9 through 3.13.

## Changing a scoring definition

`field_f1`, `fabrication_rate` and the reward weights are frozen for comparability: published
results were scored with them, and a silent change would make new numbers incomparable. A change to any of those functions needs:

1. a test that pins the old and new behavior,
2. a `CHANGELOG.md` entry calling out that scores are no longer comparable,
3. a minor-version bump.

Adding a schema family is additive and does not need that process.

## Releasing

```bash
python -m build
uv publish            # or: twine upload dist/*
```

The PyPI distribution is `extractkit-core`; the import package is `extractkit`.
