# For AI agents

`griot` ships artifacts for coding agents alongside its code. This page lists
them, says where each lives in the repository, and points at the
machine-readable copies of this documentation.

## Skills

Skills are folders holding a `SKILL.md` (the [Agent Skills](https://agentskills.io) format): a description that tells an agent when to use it and a body with the procedure. Install one into your agent with `gh skill` (any host: `--agent claude-code`, `copilot`, `cursor`, `codex`, `gemini`), or use the copy bundled in the wheel.

### `griot`

Research a subject and write the spoken commentary script about it, with a reusable writer (general, technical, song) — the step BEFORE a braidio production is voiced. Use when someone wants a script written from a topic: “write a commentary about <song/book/film/idea>”, “research X and draft the narration”, “what would this cost to write and voice”, “give me a dossier on X”, “which writer should do this”, “add a writer”. Free, tokenless research (Wikipedia, Genius, LRCLIB) into a sourced dossier; one priced, cached LLM call into a gated braidio.Script plus a picture hint per beat. Not for voicing (braidio), pictures (illustration) or the film (braidio-commentary-video).

```bash
gh skill install thorwhalen/griot griot --agent claude-code
```

Source: [`griot/data/skills/griot`](https://github.com/thorwhalen/griot/tree/HEAD/griot/data/skills/griot) (bundled with the pip package).

The bundled skills are also on disk after `pip install griot`, under the package’s `data/skills/` directory; link them into an agent without network access with `skill link-skills <that directory>`.

## Machine-readable documentation

This site publishes the same documentation in forms that fit an agent’s context window:

- [`llms.txt`](https://thorwhalen.github.io/griot/llms.txt): an index of every page with a one-line description ([llms.txt](https://llmstxt.org) format)
- [`griot.md`](https://thorwhalen.github.io/griot/griot.md): the whole documentation as one Markdown file
- `<page>.html.md`: a rendered Markdown twin of every page, advertised from each page’s `<head>` with `<link rel="alternate" type="text/markdown">`
- [`objects.inv`](https://thorwhalen.github.io/griot/objects.inv): the Sphinx inventory: a symbol-to-URL index (`sphobjinv convert plain objects.inv -`)
