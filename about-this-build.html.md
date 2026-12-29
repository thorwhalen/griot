# About this build

This documentation was built on **2026-12-29 20:55 UTC** from commit 35786a4 on branch main, for **griot 0.0.8** (from pyproject.toml).

#### WARNING
The documentation and the package may be misaligned:

- The documented version (0.0.8) is behind the latest release on PyPI (0.0.9): `pip install griot` gives newer code than these docs describe.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 35786a460c47915af900121d1c90f29b147f99ce |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/thorwhalen/griot      |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | thorwhalen/griot                                                              |
| Run          | 52611539265                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | 35786a460c47915af900121d1c90f29b147f99ce (in the history of the built commit) |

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

Latest release: 0.0.9, newer than the documented version (0.0.8).

## Reproduce

```bash
git clone https://github.com/thorwhalen/griot && cd griot
git checkout 35786a460c47915af900121d1c90f29b147f99ce
pip install "epythet==0.2.36"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
