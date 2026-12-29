# About this build

This documentation was built on **2026-12-29 21:00 UTC** from commit be07551 on branch main, for **griot 0.0.9** (from pyproject.toml).

#### WARNING
The documentation and the package may be misaligned:

- The documented version (0.0.9) is behind the latest release on PyPI (0.0.10): `pip install griot` gives newer code than these docs describe.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | be07551bfb11f45902b1eec7eb197ac069a5d783 |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/thorwhalen/griot      |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | thorwhalen/griot                                                              |
| Run          | 52612396749                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | be07551bfb11f45902b1eec7eb197ac069a5d783 (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.36  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                                         |
|---------------|-----------------------------------------|
| theme         | auto (Sphinx theme sphinxawesome_theme) |
| accent        | #006e5b                                 |
| api_generator | autosummary                             |
| ignore        | tests/, scrap/, examples/               |
| agent_outputs | true                                    |
| aggregates    | md                                      |
| ai_artifacts  | true                                    |

## Package on PyPI

Latest release: 0.0.10, newer than the documented version (0.0.9).

## Reproduce

```bash
git clone https://github.com/thorwhalen/griot && cd griot
git checkout be07551bfb11f45902b1eec7eb197ac069a5d783
pip install "epythet==0.2.36"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
