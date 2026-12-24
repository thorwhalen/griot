# About this build

This documentation was built on **2026-12-24 05:16 UTC** from commit 3e10f8a on branch main, for **griot 0.0.7** (from pyproject.toml).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | 3e10f8a3a6fa151c6c522d609bfcb16722b78f80 |
| Branch              | main                                     |
| Tags at this commit | none                                     |
| Working tree        | clean                                    |
| Remote              | https://github.com/thorwhalen/griot      |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | thorwhalen/griot                                                              |
| Run          | 51515892548                                                                   |
| Ref          | refs/heads/main                                                               |
| Event commit | b7d88d17970124856664ebf95a50ac3f230113af (in the history of the built commit) |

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

Latest release: 0.0.7, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/thorwhalen/griot && cd griot
git checkout 3e10f8a3a6fa151c6c522d609bfcb16722b78f80
pip install "epythet==0.2.32"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
