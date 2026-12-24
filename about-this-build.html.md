# About this build

This documentation was built on **2026-12-24 07:46 UTC** from commit 72ea27e on branch main, for **griot 0.0.7** (from pyproject.toml).

#### WARNING
The documentation and the package may be misaligned:

- The documented version (0.0.7) is behind the latest release on PyPI (0.0.8): `pip install griot` gives newer code than these docs describe.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 72ea27e28f1040388784b5736cc1072df17bdc9d |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/thorwhalen/griot      |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | thorwhalen/griot                                                              |
| Run          | 51538610919                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | 72ea27e28f1040388784b5736cc1072df17bdc9d (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.32  |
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

Latest release: 0.0.8, newer than the documented version (0.0.7).

## Reproduce

```bash
git clone https://github.com/thorwhalen/griot && cd griot
git checkout 72ea27e28f1040388784b5736cc1072df17bdc9d
pip install "epythet==0.2.32"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
