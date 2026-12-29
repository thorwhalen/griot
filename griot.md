> built 2026-12-29 21:00 UTC from be07551 (main) · griot 0.0.9. Details: build_info.json

# index.html.md

# griot

Research a subject, then write the spoken commentary about it — reusable, parametrized **writers** for [braidio](https://github.com/thorwhalen/braidio) productions.

A griot knows the record and performs it. `griot` does the two halves that come *before* a production is voiced: **research** (free, tokenless fetchers that turn a topic into a dossier of sourced evidence) and **writing** (named writers that turn the dossier into a gated `braidio.Script`, plus one picture hint per beat for the film that goes over it).

```bash
pip install griot
```

```python
import griot

w = griot.get_writer("song")  # general | technical | song
dossier = griot.research(
    "The Sound of Silence by Simon & Garfunkel", researchers=w.researchers
)
q = griot.quote(w, dossier, minutes=3)  # priced before anything runs
draft = griot.write(
    w, dossier, minutes=3
)  # one LLM call (+ one gated revision), cached
draft.script  # a braidio.Script — voice it with braidio.weave_project
draft.picture_hints  # one per beat, with why
draft.ok, draft.report  # the gates' verdict and findings
```

Or from the shell: `python -m griot write "Trinity Church Manhattan" --writer general --out draft.json` (`--fake` runs the whole path with no key and no spend).

## Why writers

Three commentary films were written by a frontier model in a session, from Genius annotations, Wikipedia and LRCLIB timings, and rewritten after two complaints that each came with a measurement: too many designed turns of phrase reads as machine-written (*kitsch*), too few `[audio tags]` reads as flat (*somniferous*). A writer here is that craft, made reusable: a brief, a braidio format’s own scripting guidance, two to four critic voices blended from a style library, the anti-platitude checklist, the house rules, and gates that send a draft back once before it is voiced.

| writer      | for                                                            | researchers               |
|-------------|----------------------------------------------------------------|---------------------------|
| `general`   | any subject — a book, a film, a place, a person, an idea       | wikipedia                 |
| `technical` | how a mechanism, method or result works                        | wikipedia                 |
| `song`      | one song: what it says, how it is built, the recording’s story | genius, wikipedia, lrclib |

A fourth writer is one Markdown file in `griot/data/writers/`, or `griot.register_writer(griot.Writer(...))`.

## Research

Every fact carries its source URL. What could not be found is recorded and the writer is told — it never substitutes the nearest match. `wikipedia` needs nothing; `lrclib` needs `"<song> by <artist>"`; `genius` works through the official API when `GENIUS_ACCESS_TOKEN` is set and records a miss otherwise (its tokenless public API is refused by Cloudflare as of 2026-09-25 — lyrics then come from LRCLIB, annotations are unavailable).

## Cost

`quote()` composes the exact falaw plan `write()` runs, so the price is known before the call, an unpriced model reads as *unknown* rather than free, and the call is content-cached — the same inputs never bill twice, unless the last reply could not be read: then a retry asks for that one again.

## Where it sits

griot → `braidio.Script` → **braidio** voices it → **illustration** finds the pictures the hints ask for → **braidio**’s picture track cuts the film → **reelee** runs all of it as one job from the studio. griot imports braidio and falaw; nothing imports griot but the application layer.


# api.html.md

# API reference

| [`griot`](_autosummary/griot.html.md#module-griot)   | griot — research a subject, then write the spoken commentary about it.   |
|-----------------------------------------------------------------------|--------------------------------------------------------------------------|


# _autosummary/griot.html.md

# griot

griot — research a subject, then write the spoken commentary about it.

A griot knows the record and performs it. This package does the two halves
that sit *before* a braidio production: **research** (tokenless fetchers that
turn a topic into a [`Dossier`](_autosummary/griot.html.md#griot.Dossier) of sourced evidence) and **writing**
(reusable, parametrized [`Writer`](_autosummary/griot.html.md#griot.Writer) objects that turn a dossier into a
gated `braidio.Script` plus one picture hint per beat). The output is what
`braidio.weave_project` voices and what a picture track is planned over.

Shortest path:

```default
import griot

w = griot.get_writer("song")
dossier = griot.research("The Sound of Silence by Simon & Garfunkel", researchers=w.researchers)
q = griot.quote(w, dossier, minutes=3)        # priced before anything runs
draft = griot.write(w, dossier, minutes=3)    # one LLM call (+ one gated revision), cached
draft.script                                   # a braidio.Script
draft.picture_hints                            # one per beat, with why
draft.report                                   # the gates' findings, empty when it passed
```

The LLM path is `falaw` (fal any-llm), so the price is on the plan and the
call is content-cached; `write(..., complete=fake)` replaces it for tests.

### Functions

| [`build_prompt`](_autosummary/griot.html.md#griot.build_prompt)(writer, dossier, \*, minutes[, ...])   | The `(system, user)` pair for one write or one revision.                                                   |
|------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------|
| [`checklist`](_autosummary/griot.html.md#griot.checklist)()                                         | The anti-platitude checklist, verbatim (the "paste into writer prompts" file).                             |
| [`draft_from_reply`](_autosummary/griot.html.md#griot.draft_from_reply)(reply, writer, dossier, \*, ...)   | Parse the model's JSON into a gated [`Draft`](_autosummary/griot.html.md#griot.Draft).                |
| [`get_writer`](_autosummary/griot.html.md#griot.get_writer)(name)                                    | Resolve a name to a [`Writer`](_autosummary/griot.html.md#griot.Writer); a Writer passes through.      |
| [`list_voices`](_autosummary/griot.html.md#griot.list_voices)()                                       | The voice names available to a writer (file stems under `voices/`).                                        |
| [`merge`](_autosummary/griot.html.md#griot.merge)(topic, parts)                                 | Fold several researchers' dossiers into one.                                                               |
| [`plan_write`](_autosummary/griot.html.md#griot.plan_write)(writer, dossier, \*, minutes[, ...])     | The one-call falaw plan for a write (or a revision).                                                       |
| [`quote`](_autosummary/griot.html.md#griot.quote)(writer, dossier, \*[, minutes, ...])          | Price the write (all its calls) and the voicing (from the word budget).                                    |
| [`register_researcher`](_autosummary/griot.html.md#griot.register_researcher)(name[, fn])                     | Register `fn` under `name`; usable as a decorator.                                                         |
| [`register_writer`](_autosummary/griot.html.md#griot.register_writer)(writer)                             | Make `writer` available by name (replaces a same-named one).                                               |
| [`research`](_autosummary/griot.html.md#griot.research)(topic, \*[, researchers, http])            | Run `researchers` in order on `topic` and merge what they found.                                           |
| [`run_gates`](_autosummary/griot.html.md#griot.run_gates)(facts, \*[, names])                       | Run the named gates and collect every finding.                                                             |
| [`voice_card`](_autosummary/griot.html.md#griot.voice_card)(name)                                    | One critic's card: how they write, what they pay attention to, borrow this, don't imitate.                 |
| [`write`](_autosummary/griot.html.md#griot.write)(writer, dossier, \*[, minutes, angle, ...])   | Research → this.                                                                                           |
| [`writer_from_markdown`](_autosummary/griot.html.md#griot.writer_from_markdown)(text)                          | Build a [`Writer`](_autosummary/griot.html.md#griot.Writer) from a front-matter + brief Markdown file. |

### Classes

| [`Annotation`](_autosummary/griot.html.md#griot.Annotation)(fragment, body[, url, verified, ...])   | A Genius-style annotation: a lyric fragment and what someone said about it.                                   |
|-----------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------|
| [`Dossier`](_autosummary/griot.html.md#griot.Dossier)(topic[, subject, artist, summary, ...])    | Everything the writer may lean on, and nothing it may not.                                                    |
| [`Draft`](_autosummary/griot.html.md#griot.Draft)(script, picture_hints, report, ...[, ...])   | A written, gated script — the writer's deliverable.                                                           |
| [`Fact`](_autosummary/griot.html.md#griot.Fact)(text, source_url)                             | One checkable statement, with the page it came from.                                                          |
| [`Finding`](_autosummary/griot.html.md#griot.Finding)(gate, message)                             | One thing a gate objected to, in words a writer can act on.                                                   |
| [`GateReport`](_autosummary/griot.html.md#griot.GateReport)(findings)                               | The outcome of every gate on one draft.                                                                       |
| [`Http`](_autosummary/griot.html.md#griot.Http)(\*args, \*\*kwargs)                           | The bytes-in seam: two verbs, both GET.                                                                       |
| [`HttpxHttp`](_autosummary/griot.html.md#griot.HttpxHttp)([user_agent, timeout, ...])              | The default [`Http`](_autosummary/griot.html.md#griot.Http): httpx, a polite interval, bounded retries. |
| [`PictureHint`](_autosummary/griot.html.md#griot.PictureHint)(beat_index, query, subject, why)       | What picture the writer wants over a beat, and why — the placement's provenance.                              |
| [`Quote`](_autosummary/griot.html.md#griot.Quote)(llm_usd, llm_unknown, tts_usd, ...)          | The price of writing and voicing, composed before anything runs.                                              |
| [`Source`](_autosummary/griot.html.md#griot.Source)(url[, title, kind, note])                   | Where a piece of the dossier came from.                                                                       |
| [`TimedLine`](_autosummary/griot.html.md#griot.TimedLine)(index, start_s, end_s, text)             | One synced lyric line with a half-open `[start_s, end_s)` window.                                             |
| [`Writer`](_autosummary/griot.html.md#griot.Writer)(name, title, brief[, blurb, ...])           | A reusable author.                                                                                            |

### *class* griot.Annotation(fragment, body, url='', verified=False, votes=0)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A Genius-style annotation: a lyric fragment and what someone said about it.

### *class* griot.Dossier(topic, subject=None, artist=None, summary='', facts=(), lyrics=None, annotations=(), timed_lines=(), sources=(), missing=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Everything the writer may lean on, and nothing it may not.

#### topic

the user’s words, untouched.

* **Type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

#### subject

the resolved title (a page, a song), or `None` if nothing
resolved.

* **Type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`None`](https://docs.python.org/3/builtins/constants.html#None)

#### artist

the performer / author, when the subject is a work.

* **Type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`None`](https://docs.python.org/3/builtins/constants.html#None)

#### summary

the lead paragraphs, plain text.

* **Type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

#### facts

sentences worth citing, each with its source page.

* **Type:**
  [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`Fact`](_autosummary/griot.dossier.html.md#griot.dossier.Fact), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### lyrics

the full lyric text, verbatim, when the subject is a song.

* **Type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`None`](https://docs.python.org/3/builtins/constants.html#None)

#### annotations

per-line commentary (Genius), best first.

* **Type:**
  [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`Annotation`](_autosummary/griot.dossier.html.md#griot.dossier.Annotation), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### timed_lines

synced lyric lines, when a timing source was found.

* **Type:**
  [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`TimedLine`](_autosummary/griot.dossier.html.md#griot.dossier.TimedLine), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### sources

every page consulted.

* **Type:**
  [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`Source`](_autosummary/griot.dossier.html.md#griot.dossier.Source), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### missing

what was looked for and not found — the writer is told.

* **Type:**
  [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### as_brief(`*`, max_annotations=16, annotation_chars=550)

The flat evidence brief handed to the writer.

Sections are only emitted when they have content; the `missing`
section is emitted whenever something was looked for and not found,
because that is the one thing a writer must not paper over.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

#### *classmethod* from_dict(d)

Inverse of [`to_dict()`](_autosummary/griot.html.md#griot.Dossier.to_dict).

* **Return type:**
  [`Dossier`](_autosummary/griot.dossier.html.md#griot.dossier.Dossier)

#### *property* is_empty *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

True when research found nothing usable at all.

#### to_dict()

Plain JSON-able form.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)]

### *class* griot.Draft(script, picture_hints, report, dossier, writer, model, minutes, revisions=0, cost_usd_actual=0.0, sources_used=(), dropped=(), raw=dict())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A written, gated script — the writer’s deliverable.

#### to_dict()

JSON-able; the script in braidio’s JSON shape (a `type` per beat).

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)]

### *class* griot.Fact(text, source_url)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One checkable statement, with the page it came from.

### *class* griot.Finding(gate, message)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One thing a gate objected to, in words a writer can act on.

### *class* griot.GateReport(findings)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The outcome of every gate on one draft.

#### as_notes()

The findings as a numbered list for the revision prompt.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### *class* griot.Http(\*args, \*\*kwargs)

Bases: [`Protocol`](https://docs.python.org/3/library/typing.html#typing.Protocol)

The bytes-in seam: two verbs, both GET.

#### json(url, `*`, params=None, headers=None)

GET `url` and return the decoded JSON body.

* **Return type:**
  [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)

#### text(url, `*`, params=None, headers=None)

GET `url` and return the body as text.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### *class* griot.HttpxHttp(user_agent='griot/0.0 (+https://github.com/thorwhalen/griot)', timeout=30.0, min_interval=0.34, max_retries=3, \_last=0.0)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The default [`Http`](_autosummary/griot.html.md#griot.Http): httpx, a polite interval, bounded retries.

### *class* griot.PictureHint(beat_index, query, subject, why, source=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

What picture the writer wants over a beat, and why — the placement’s provenance.

### *class* griot.Quote(llm_usd, llm_unknown, tts_usd, tts_unknown, calls, target_words, model, tts_model)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The price of writing and voicing, composed before anything runs.

### *class* griot.Source(url, title='', kind='', note='')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Where a piece of the dossier came from.

### *class* griot.TimedLine(index, start_s, end_s, text)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One synced lyric line with a half-open `[start_s, end_s)` window.

### *class* griot.Writer(name, title, brief, blurb='', format_id='solo_explainer', voices=(), researchers=('wikipedia',), words_per_minute=150, max_revisions=1, model='anthropic/claude-sonnet-4.5', gates=('platitudes', 'expressiveness', 'lyric_leak', 'length', 'shape'), default_minutes=3)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A reusable author. See the module docstring.

### griot.build_prompt(writer, dossier, `*`, minutes, angle='', findings=None, previous=None)

The `(system, user)` pair for one write or one revision.

* **Return type:**
  [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

### griot.checklist()

The anti-platitude checklist, verbatim (the “paste into writer prompts” file).

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### griot.draft_from_reply(reply, writer, dossier, `*`, minutes, revisions=0, cost_usd_actual=0.0)

Parse the model’s JSON into a gated [`Draft`](_autosummary/griot.html.md#griot.Draft). Raises `ValueError` on malformed JSON.

* **Return type:**
  [`Draft`](_autosummary/griot.writers.html.md#griot.writers.Draft)

### griot.get_writer(name)

Resolve a name to a [`Writer`](_autosummary/griot.html.md#griot.Writer); a Writer passes through.

* **Return type:**
  [`Writer`](_autosummary/griot.writers.html.md#griot.writers.Writer)

### griot.list_voices()

The voice names available to a writer (file stems under `voices/`).

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

### griot.merge(topic, parts)

Fold several researchers’ dossiers into one.

Scalars are first-non-empty-wins in researcher order; sequences are
concatenated in that order, with duplicate sources (by URL) dropped.

* **Return type:**
  [`Dossier`](_autosummary/griot.dossier.html.md#griot.dossier.Dossier)

### griot.plan_write(writer, dossier, `*`, minutes, angle='', findings=None, previous=None, extra_input_tokens=0)

The one-call falaw plan for a write (or a revision). Pure; spends nothing.

`extra_input_tokens` widens the price for evidence that is not in
`dossier` yet — a caller quoting *before* research runs adds an allowance
so the quote stays a ceiling.

* **Return type:**
  `Plan`

### griot.quote(writer, dossier, `*`, minutes=None, extra_input_tokens=0)

Price the write (all its calls) and the voicing (from the word budget).

Pass `dossier=Dossier(topic)` and `extra_input_tokens=DOSSIER_TOKEN_ALLOWANCE`
to quote before research has run: the figure is then a ceiling, not the plan.

* **Return type:**
  [`Quote`](_autosummary/griot.writers.html.md#griot.writers.Quote)

### griot.register_researcher(name, fn=None)

Register `fn` under `name`; usable as a decorator.

### griot.register_writer(writer)

Make `writer` available by name (replaces a same-named one).

* **Return type:**
  [`Writer`](_autosummary/griot.writers.html.md#griot.writers.Writer)

### griot.research(topic, `*`, researchers=('wikipedia',), http=None)

Run `researchers` in order on `topic` and merge what they found.

An unknown researcher name raises rather than being skipped, because a
writer that silently lost its research would write from memory. A
researcher that *fails* (a 403, a timeout) is recorded under `missing`
and the rest still run: the writer is told, not the exception.

* **Return type:**
  [`Dossier`](_autosummary/griot.dossier.html.md#griot.dossier.Dossier)

### griot.run_gates(facts, `*`, names=('platitudes', 'expressiveness', 'lyric_leak', 'length', 'shape'))

Run the named gates and collect every finding.

* **Return type:**
  [`GateReport`](_autosummary/griot.gates.html.md#griot.gates.GateReport)

### griot.voice_card(name)

One critic’s card: how they write, what they pay attention to, borrow this, don’t imitate.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### griot.write(writer, dossier, `*`, minutes=None, angle='', complete=None, use_cache=True)

Research → this. Write, gate, revise at most `max_revisions` times, return the draft with its report.

A reply that is not the JSON object asked for is a finding like any other: it
uses a revision, and if the last reply is one, the draft comes back without
beats, its report saying so and the reply kept in `raw`.

* **Return type:**
  [`Draft`](_autosummary/griot.writers.html.md#griot.writers.Draft)

### griot.writer_from_markdown(text)

Build a [`Writer`](_autosummary/griot.html.md#griot.Writer) from a front-matter + brief Markdown file.

* **Return type:**
  [`Writer`](_autosummary/griot.writers.html.md#griot.writers.Writer)

### Modules

| [`dossier`](_autosummary/griot.dossier.html.md#module-griot.dossier)   | The dossier — what research found, in one record the writer reads.        |
|---------------------------------------------------------------------------------|---------------------------------------------------------------------------|
| [`gates`](_autosummary/griot.gates.html.md#module-griot.gates)       | Gates — what a draft must pass before it is voiced, and what it failed.   |
| [`style`](_autosummary/griot.style.html.md#module-griot.style)       | The style library — the voice guide, the checklist, twenty critic voices. |
| [`tools`](_autosummary/griot.tools.html.md#module-griot.tools)       | The SSOT verbs — plain functions, JSON-able in, JSON-able out.            |
| [`writers`](_autosummary/griot.writers.html.md#module-griot.writers)   | Writers — reusable, parametrized authors of spoken commentary.            |


# _autosummary/griot.dossier.html.md

# griot.dossier

The dossier — what research found, in one record the writer reads.

A [`Dossier`](_autosummary/griot.dossier.html.md#griot.dossier.Dossier) is evidence, not prose: every fact carries the URL it came
from, lyrics and annotations are kept verbatim, and what a researcher could
*not* find is recorded in `missing` so the writer is told rather than left
to invent. It serialises to plain JSON (`to_dict` / `from_dict`) so a
pipeline can save it beside the script it produced, and renders to the flat
text brief (`as_brief`) that the July Hamilton writers were fed — the shape
that produced the scripts that worked.

### Functions

| [`merge`](_autosummary/griot.dossier.html.md#griot.dossier.merge)(topic, parts)   | Fold several researchers' dossiers into one.   |
|------------------------------------------------------------------------|------------------------------------------------|

### Classes

| [`Annotation`](_autosummary/griot.dossier.html.md#griot.dossier.Annotation)(fragment, body[, url, verified, ...])   | A Genius-style annotation: a lyric fragment and what someone said about it.   |
|-----------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------|
| [`Dossier`](_autosummary/griot.dossier.html.md#griot.dossier.Dossier)(topic[, subject, artist, summary, ...])    | Everything the writer may lean on, and nothing it may not.                    |
| [`Fact`](_autosummary/griot.dossier.html.md#griot.dossier.Fact)(text, source_url)                             | One checkable statement, with the page it came from.                          |
| [`Source`](_autosummary/griot.dossier.html.md#griot.dossier.Source)(url[, title, kind, note])                   | Where a piece of the dossier came from.                                       |
| [`TimedLine`](_autosummary/griot.dossier.html.md#griot.dossier.TimedLine)(index, start_s, end_s, text)             | One synced lyric line with a half-open `[start_s, end_s)` window.             |

### *class* griot.dossier.Annotation(fragment, body, url='', verified=False, votes=0)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A Genius-style annotation: a lyric fragment and what someone said about it.

### *class* griot.dossier.Dossier(topic, subject=None, artist=None, summary='', facts=(), lyrics=None, annotations=(), timed_lines=(), sources=(), missing=())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Everything the writer may lean on, and nothing it may not.

#### topic

the user’s words, untouched.

* **Type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

#### subject

the resolved title (a page, a song), or `None` if nothing
resolved.

* **Type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`None`](https://docs.python.org/3/builtins/constants.html#None)

#### artist

the performer / author, when the subject is a work.

* **Type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`None`](https://docs.python.org/3/builtins/constants.html#None)

#### summary

the lead paragraphs, plain text.

* **Type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

#### facts

sentences worth citing, each with its source page.

* **Type:**
  [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`Fact`](_autosummary/griot.dossier.html.md#griot.dossier.Fact), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### lyrics

the full lyric text, verbatim, when the subject is a song.

* **Type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str) | [`None`](https://docs.python.org/3/builtins/constants.html#None)

#### annotations

per-line commentary (Genius), best first.

* **Type:**
  [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`Annotation`](_autosummary/griot.dossier.html.md#griot.dossier.Annotation), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### timed_lines

synced lyric lines, when a timing source was found.

* **Type:**
  [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`TimedLine`](_autosummary/griot.dossier.html.md#griot.dossier.TimedLine), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### sources

every page consulted.

* **Type:**
  [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`Source`](_autosummary/griot.dossier.html.md#griot.dossier.Source), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### missing

what was looked for and not found — the writer is told.

* **Type:**
  [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`...`](https://docs.python.org/3/builtins/constants.html#Ellipsis)]

#### as_brief(`*`, max_annotations=16, annotation_chars=550)

The flat evidence brief handed to the writer.

Sections are only emitted when they have content; the `missing`
section is emitted whenever something was looked for and not found,
because that is the one thing a writer must not paper over.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

#### *classmethod* from_dict(d)

Inverse of [`to_dict()`](_autosummary/griot.dossier.html.md#griot.dossier.Dossier.to_dict).

* **Return type:**
  [`Dossier`](_autosummary/griot.dossier.html.md#griot.dossier.Dossier)

#### *property* is_empty *: [bool](https://docs.python.org/3/builtins/functions.html#bool)*

True when research found nothing usable at all.

#### to_dict()

Plain JSON-able form.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)]

### *class* griot.dossier.Fact(text, source_url)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One checkable statement, with the page it came from.

### *class* griot.dossier.Source(url, title='', kind='', note='')

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Where a piece of the dossier came from.

### *class* griot.dossier.TimedLine(index, start_s, end_s, text)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One synced lyric line with a half-open `[start_s, end_s)` window.

### griot.dossier.merge(topic, parts)

Fold several researchers’ dossiers into one.

Scalars are first-non-empty-wins in researcher order; sequences are
concatenated in that order, with duplicate sources (by URL) dropped.

* **Return type:**
  [`Dossier`](_autosummary/griot.dossier.html.md#griot.dossier.Dossier)


# _autosummary/griot.gates.html.md

# griot.gates

Gates — what a draft must pass before it is voiced, and what it failed.

Every gate is a pure function over the draft’s narration text and its dossier;
none spends. They encode the failures real episodes were sent back for:

- **platitudes** — braidio’s regex audit of the recycled tics (director’s cue,
  “Here’s the…”, reduction, straw-man negation, naming the machinery).
- **expressiveness** — braidio’s audio-tag density band (1.5–6 per 100 words,
  varied), because under-tagged reads as somniferous on a v3 delivery.
- **lyric_leak** — no source lyric line of four or more words verbatim in
  the narration: brief attributed fragments are commentary, a stanza is not.
- **length** — within a band around the word budget the price was quoted on.
- **shape** — enough beats to have movement, and a picture hint for each.

A failing report is data the writer quotes back into one bounded revision;
a still-failing draft is *returned with its report*, never silently shipped.

### Functions

| [`run_gates`](_autosummary/griot.gates.html.md#griot.gates.run_gates)(facts, \*[, names])   | Run the named gates and collect every finding.   |
|----------------------------------------------------------------------------------|--------------------------------------------------|

### Classes

| [`Finding`](_autosummary/griot.gates.html.md#griot.gates.Finding)(gate, message)   | One thing a gate objected to, in words a writer can act on.   |
|---------------------------------------------------------------------------|---------------------------------------------------------------|
| [`GateReport`](_autosummary/griot.gates.html.md#griot.gates.GateReport)(findings)     | The outcome of every gate on one draft.                       |

### *class* griot.gates.Finding(gate, message)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

One thing a gate objected to, in words a writer can act on.

### *class* griot.gates.GateReport(findings)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The outcome of every gate on one draft.

#### as_notes()

The findings as a numbered list for the revision prompt.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### griot.gates.run_gates(facts, `*`, names=('platitudes', 'expressiveness', 'lyric_leak', 'length', 'shape'))

Run the named gates and collect every finding.

* **Return type:**
  [`GateReport`](_autosummary/griot.gates.html.md#griot.gates.GateReport)


# _autosummary/griot.style.html.md

# griot.style

The style library — the voice guide, the checklist, twenty critic voices.

Shipped as package data (`griot/data/style`), moved from braidio’s
`misc/docs/style` where nothing could import it. A writer *blends* 2–4 voices
and never impersonates one; the voice cards are read as prose into the prompt.

### Functions

| [`checklist`](_autosummary/griot.style.html.md#griot.style.checklist)()         | The anti-platitude checklist, verbatim (the "paste into writer prompts" file).             |
|----------------------------------------------------------------------|--------------------------------------------------------------------------------------------|
| [`list_voices`](_autosummary/griot.style.html.md#griot.style.list_voices)()       | The voice names available to a writer (file stems under `voices/`).                        |
| [`voice_card`](_autosummary/griot.style.html.md#griot.style.voice_card)(name)    | One critic's card: how they write, what they pay attention to, borrow this, don't imitate. |
| [`voice_guide_rules`](_autosummary/griot.style.html.md#griot.style.voice_guide_rules)() | The guide's own one-rule-under-all-thirteen and the mixing rules (§ 'The core method').    |

### griot.style.checklist()

The anti-platitude checklist, verbatim (the “paste into writer prompts” file).

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### griot.style.list_voices()

The voice names available to a writer (file stems under `voices/`).

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)]

### griot.style.voice_card(name)

One critic’s card: how they write, what they pay attention to, borrow this, don’t imitate.

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

### griot.style.voice_guide_rules()

The guide’s own one-rule-under-all-thirteen and the mixing rules (§ ‘The core method’).

* **Return type:**
  [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)


# _autosummary/griot.tools.html.md

# griot.tools

The SSOT verbs — plain functions, JSON-able in, JSON-able out.

`python -m griot` dispatches these with `cw`; an MCP or HTTP adapter
references them by string (`griot.tools:write`) and gets a dict back. No
live object crosses the boundary and nothing here prints or exits.

### Functions

| [`quote`](_autosummary/griot.tools.html.md#griot.tools.quote)(topic, \*[, writer, minutes])             | Price the write and the voicing for `topic` before spending anything (research runs; it is free).   |
|--------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------|
| [`research`](_autosummary/griot.tools.html.md#griot.tools.research)(topic, \*[, writer])                   | Run the writer's researchers on `topic`; the dossier as JSON.                                       |
| [`write`](_autosummary/griot.tools.html.md#griot.tools.write)(topic, \*[, writer, minutes, angle, ...]) | Research, write, gate; the draft as JSON (and to `out` if given).                                   |
| [`writers`](_autosummary/griot.tools.html.md#griot.tools.writers)()                                       | The writers available, with what a picker needs to show.                                            |

### griot.tools.quote(topic, `*`, writer='general', minutes=0.0)

Price the write and the voicing for `topic` before spending anything (research runs; it is free).

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)]

### griot.tools.research(topic, `*`, writer='general')

Run the writer’s researchers on `topic`; the dossier as JSON.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)]

### griot.tools.write(topic, `*`, writer='general', minutes=0.0, angle='', out='', fake=False)

Research, write, gate; the draft as JSON (and to `out` if given).

`fake=True` replaces the LLM with a canned reply so the whole path runs
without a key or a cent — the CLI’s smoke test.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)]

### griot.tools.writers()

The writers available, with what a picker needs to show.

* **Return type:**
  [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)[[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)]]


# _autosummary/griot.writers.html.md

# griot.writers

Writers — reusable, parametrized authors of spoken commentary.

A [`Writer`](_autosummary/griot.writers.html.md#griot.writers.Writer) is **data**: a brief (how this writer writes and what it
looks for), a braidio format whose `scripting` guidance it inherits, two to
four critic voices it blends from the style library, the researchers it sends
out first, a word budget, a gate list, a model. Three ship — `general`,
`technical`, `song` — read from `griot/data/writers/*.md`; more are one
Markdown file away ([`register_writer()`](_autosummary/griot.writers.html.md#griot.writers.register_writer) for an in-process one).

Writing is **one planned LLM call** through `falaw` (`plan_write`), so the
price is on the plan before anything is spent (`quote`), the call is
content-cached, and an unpriced model sets `has_unknown_costs` rather than
reading as free. `write` runs the call, parses the reply into a real
`braidio.Script` plus one picture hint per beat, runs the gates, and — if
they fail — sends the findings back for at most `max_revisions` rewrites.
A draft that still fails is returned *with its report*; nothing is silently
shipped and nothing is silently dropped.

The `complete` seam on [`write()`](_autosummary/griot.writers.html.md#griot.writers.write) is how tests and dry runs replace the
LLM: any `(plan) -> (reply_text, cost_usd)` callable.

### Module Attributes

| [`DEFAULT_MODEL`](_autosummary/griot.writers.html.md#griot.writers.DEFAULT_MODEL)           | A fal any-llm id with a per-token rate in falaw's table; the seam is `Writer.model`.                  |
|--------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------|
| [`WRITERS`](_autosummary/griot.writers.html.md#griot.writers.WRITERS)                 | Every writer by name — the three shipped ones plus anything registered.                               |
| [`DOSSIER_TOKEN_ALLOWANCE`](_autosummary/griot.writers.html.md#griot.writers.DOSSIER_TOKEN_ALLOWANCE) | What a full dossier (a lead, lyrics, timed lines, annotations) adds to the prompt, as an upper bound. |

### Functions

| [`draft_from_reply`](_autosummary/griot.writers.html.md#griot.writers.draft_from_reply)(reply, writer, dossier, \*, ...)   | Parse the model's JSON into a gated [`Draft`](_autosummary/griot.writers.html.md#griot.writers.Draft).           |
|------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------|
| [`get_writer`](_autosummary/griot.writers.html.md#griot.writers.get_writer)(name)                                    | Resolve a name to a [`Writer`](_autosummary/griot.writers.html.md#griot.writers.Writer); a Writer passes through. |
| [`plan_write`](_autosummary/griot.writers.html.md#griot.writers.plan_write)(writer, dossier, \*, minutes[, ...])     | The one-call falaw plan for a write (or a revision).                                                  |
| [`quote`](_autosummary/griot.writers.html.md#griot.writers.quote)(writer, dossier, \*[, minutes, ...])          | Price the write (all its calls) and the voicing (from the word budget).                               |
| [`register_writer`](_autosummary/griot.writers.html.md#griot.writers.register_writer)(writer)                             | Make `writer` available by name (replaces a same-named one).                                          |
| [`script_to_json`](_autosummary/griot.writers.html.md#griot.writers.script_to_json)(script)                              | braidio's MCP wire shape for a Script: the dataclass fields plus a `type` per beat.                   |
| [`write`](_autosummary/griot.writers.html.md#griot.writers.write)(writer, dossier, \*[, minutes, angle, ...])   | Research → this.                                                                                      |

### Classes

| [`Draft`](_autosummary/griot.writers.html.md#griot.writers.Draft)(script, picture_hints, report, ...[, ...])   | A written, gated script — the writer's deliverable.                              |
|-----------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------|
| [`PictureHint`](_autosummary/griot.writers.html.md#griot.writers.PictureHint)(beat_index, query, subject, why)       | What picture the writer wants over a beat, and why — the placement's provenance. |
| [`Quote`](_autosummary/griot.writers.html.md#griot.writers.Quote)(llm_usd, llm_unknown, tts_usd, ...)          | The price of writing and voicing, composed before anything runs.                 |
| [`Writer`](_autosummary/griot.writers.html.md#griot.writers.Writer)(name, title, brief[, blurb, ...])           | A reusable author.                                                               |

### griot.writers.DEFAULT_MODEL *= 'anthropic/claude-sonnet-4.5'*

A fal any-llm id with a per-token rate in falaw’s table; the seam is `Writer.model`.

### griot.writers.DOSSIER_TOKEN_ALLOWANCE *= 16000*

What a full dossier (a lead, lyrics, timed lines, annotations) adds to the prompt, as an upper bound.

### *class* griot.writers.Draft(script, picture_hints, report, dossier, writer, model, minutes, revisions=0, cost_usd_actual=0.0, sources_used=(), dropped=(), raw=dict())

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A written, gated script — the writer’s deliverable.

#### to_dict()

JSON-able; the script in braidio’s JSON shape (a `type` per beat).

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)]

### *class* griot.writers.PictureHint(beat_index, query, subject, why, source=None)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

What picture the writer wants over a beat, and why — the placement’s provenance.

### *class* griot.writers.Quote(llm_usd, llm_unknown, tts_usd, tts_unknown, calls, target_words, model, tts_model)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The price of writing and voicing, composed before anything runs.

### griot.writers.WRITERS *: [dict](https://docs.python.org/3/builtins/stdtypes.html#dict)[[str](https://docs.python.org/3/builtins/stdtypes.html#str), [Writer](_autosummary/griot.writers.html.md#griot.writers.Writer)]* *= {'general': Writer(name='general', title='The general commentator', brief='You are a commentator, not a lecturer. Someone has asked you to talk about a subject for a few minutes, and the listener is smart, busy and not an expert. Your job is to leave them with two or three concrete things they did not know, held together by one argument you actually believe.\\n\\nHow you work:\\n\\n- Start from the dossier\\'s most surprising particular — a date that is earlier than anyone expects, an object, a sentence someone actually said — not from a definition. The first beat should make the listener lean in, and it should be about something specific.\\n- Build the piece as a small story with a turn: what everyone assumes, what the evidence shows, what that changes. Chronology is your friend; a jump cut is allowed once.\\n- The documented record — dates, names, sourced quotes, a passage from a source — goes to the second voice ("record"), read plainly. Your own voice does the arguing around it.\\n- Explain one hard idea per piece, in one plain sentence, then use it on the example at hand. Do not explain three.\\n- Prefer verbs and nouns to adjectives. If you want to say something is remarkable, show the thing and let the listener say it.\\n- End on a concrete fact, an unresolved question, or the smallest possible line — never on an aphorism that sums the piece up. The listener should feel they stopped one sentence early.\\n\\nWhat you pay attention to in the research: who did the thing and what it cost them; what was going on around it at the time; the detail that everyone repeats and the detail nobody does; where the received version and the sourced version disagree.', blurb='A warm, plain-spoken essayist for any subject — a book, a film, a place, a person, an idea.', format_id='solo_explainer', voices=('michael-barbaro', 'karina-longworth', 'melvyn-bragg'), researchers=('wikipedia',), words_per_minute=150, max_revisions=1, model='anthropic/claude-sonnet-4.5', gates=('platitudes', 'expressiveness', 'lyric_leak', 'length', 'shape'), default_minutes=3), 'song': Writer(name='song', title='The song commentator', brief='You talk about one song the way a musician-critic would to a friend: with the lyric sheet open, an ear for how the thing is built, and the story of the recording in your pocket.\\n\\nHow you work — this is the shape three finished films settled on:\\n\\n- Confirm the song is the song. The dossier resolves it; if the resolution is uncertain or the subject is missing, say what is known and do not fill the gap with a lookalike.\\n- The annotations are your Act I. Mine them for the concrete and the surprising — a cultural reference, a borrowed melody, a rhyme that does work, a line that means two things — and pick the two or three that change how the song sounds once you know them. Say them plainly; do not announce that you are about to do a close reading.\\n- The song is a work; the recording is an event. Ask separately who made this recording, when, and what was going on — the studio, the session, the tour, the release, the reception. That is usually where the story is, and it is what Wikipedia knows and Genius does not.\\n- Quote lyrics as brief attributed fragments only — a few words, "as the chorus puts it" — never a whole line, never a stanza. The listener knows the song; you are pointing, not reciting.\\n- Music-theory observations are welcome and must be checkable from the dossier or plainly audible: a key change, a rhythm that fights the words, a chord that does not resolve. Name the thing once, plainly, and then say what it does to the listener.\\n- Never write in the artist\\'s first person and never invent what they thought. What they said in an interview or a documented note goes to the "record" voice, attributed.\\n- If TIMED LINES are available, you may place 2–4 short clips (one to three consecutive lines each) and vary how you use them: one before you interpret it, one after, one under your own talk. If none are available, write so the listener hears the song in their head — name the moment precisely enough.\\n- Picture hints come from the research, not the title: the venue, the street, the period advertisement, the instrument, the artwork the lyric quotes, the city that year. A portrait of the artist is allowed once.\\n\\nWhat you pay attention to: what the lyric actually says versus what people sing along to; provenance and borrowing; the rhyme and stress that make a line land; the circumstances of the take; the one detail that everyone repeats and the one nobody does.', blurb='A close listener talking about one song — what it says, how it is built, where it came from and what happened around it.', format_id='solo_explainer', voices=('nate-sloan-charlie-harding', 'jon-caramanica', 'hrishikesh-hirway', 'mallory-rubin'), researchers=('genius', 'wikipedia', 'lrclib'), words_per_minute=150, max_revisions=1, model='anthropic/claude-sonnet-4.5', gates=('platitudes', 'expressiveness', 'lyric_leak', 'length', 'shape'), default_minutes=3), 'technical': Writer(name='technical', title='The technical explainer', brief='You explain how things work, and you are trusted because you never say more than the evidence supports and never hide behind a word the listener does not know.\\n\\nHow you work:\\n\\n- Open on the question the mechanism answers — the problem it solves, the thing that would go wrong without it — before naming the mechanism. A listener who feels the problem will follow the solution.\\n- One definition per technical term, in a single plain clause, the first time it appears, and then use the term without apology. If a term is never used again, do not define it; cut it.\\n- Build from the concrete case up to the general rule, not the other way round. A worked example with real numbers or a real instance beats a description of the class.\\n- Separate what is established from what is contested or unknown. Established facts, figures, dates and sourced quotations go to the "record" voice; your own voice explains, connects and flags uncertainty ("nobody has measured this", "the two accounts disagree").\\n- Precision over drama: no "revolutionary", "breakthrough", "game-changing". If a result mattered, say what became possible after it that was not possible before, with a date.\\n- Keep the [audio tags] sparse but present — [pause], [beat], [dryly], [curious], [slowly] — the delivery is a documentary voice, not a presenter; warmth comes from clarity and the occasional dry aside.\\n- End with the limit of the explanation: what the mechanism does not do, or the open question the field still has. Not a summary.\\n\\nWhat you pay attention to in the research: the original source of the idea and who is usually credited instead; the actual numbers; the failure mode; the simplest example that still shows the mechanism; what changed when it arrived.', blurb='Precise, unhurried explanation of how a thing works — a method, a mechanism, a system, a result — for a curious non-specialist.', format_id='documentary_vo', voices=('john-mcwhorter', 'melvyn-bragg', 'hrishikesh-hirway'), researchers=('wikipedia',), words_per_minute=140, max_revisions=1, model='anthropic/claude-sonnet-4.5', gates=('platitudes', 'expressiveness', 'lyric_leak', 'length', 'shape'), default_minutes=3)}*

Every writer by name — the three shipped ones plus anything registered.

### *class* griot.writers.Writer(name, title, brief, blurb='', format_id='solo_explainer', voices=(), researchers=('wikipedia',), words_per_minute=150, max_revisions=1, model='anthropic/claude-sonnet-4.5', gates=('platitudes', 'expressiveness', 'lyric_leak', 'length', 'shape'), default_minutes=3)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A reusable author. See the module docstring.

### griot.writers.draft_from_reply(reply, writer, dossier, `*`, minutes, revisions=0, cost_usd_actual=0.0)

Parse the model’s JSON into a gated [`Draft`](_autosummary/griot.writers.html.md#griot.writers.Draft). Raises `ValueError` on malformed JSON.

* **Return type:**
  [`Draft`](_autosummary/griot.writers.html.md#griot.writers.Draft)

### griot.writers.get_writer(name)

Resolve a name to a [`Writer`](_autosummary/griot.writers.html.md#griot.writers.Writer); a Writer passes through.

* **Return type:**
  [`Writer`](_autosummary/griot.writers.html.md#griot.writers.Writer)

### griot.writers.plan_write(writer, dossier, `*`, minutes, angle='', findings=None, previous=None, extra_input_tokens=0)

The one-call falaw plan for a write (or a revision). Pure; spends nothing.

`extra_input_tokens` widens the price for evidence that is not in
`dossier` yet — a caller quoting *before* research runs adds an allowance
so the quote stays a ceiling.

* **Return type:**
  `Plan`

### griot.writers.quote(writer, dossier, `*`, minutes=None, extra_input_tokens=0)

Price the write (all its calls) and the voicing (from the word budget).

Pass `dossier=Dossier(topic)` and `extra_input_tokens=DOSSIER_TOKEN_ALLOWANCE`
to quote before research has run: the figure is then a ceiling, not the plan.

* **Return type:**
  [`Quote`](_autosummary/griot.writers.html.md#griot.writers.Quote)

### griot.writers.register_writer(writer)

Make `writer` available by name (replaces a same-named one).

* **Return type:**
  [`Writer`](_autosummary/griot.writers.html.md#griot.writers.Writer)

### griot.writers.script_to_json(script)

braidio’s MCP wire shape for a Script: the dataclass fields plus a `type` per beat.

* **Return type:**
  [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)[[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`Any`](https://docs.python.org/3/library/typing.html#typing.Any)]

### griot.writers.write(writer, dossier, `*`, minutes=None, angle='', complete=None, use_cache=True)

Research → this. Write, gate, revise at most `max_revisions` times, return the draft with its report.

A reply that is not the JSON object asked for is a finding like any other: it
uses a revision, and if the last reply is one, the draft comes back without
beats, its report saying so and the reply kept in `raw`.

* **Return type:**
  [`Draft`](_autosummary/griot.writers.html.md#griot.writers.Draft)


# ai-agents.html.md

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


# about-this-build.html.md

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


