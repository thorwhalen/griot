"""Wikipedia researcher — search, the summary, and the lead of the top page.

Two tokenless endpoints: the MediaWiki action API for search and the plain
extract, and the REST summary for the description line. The top search hit is
taken only when its title shares a content word with the topic; otherwise the
dossier records the miss instead of a page about something else.
"""

from __future__ import annotations

import re
import unicodedata
from urllib.parse import quote

from ..dossier import Dossier, Fact, Source
from . import Http, register_researcher

API = "https://en.wikipedia.org/w/api.php"
REST_SUMMARY = "https://en.wikipedia.org/api/rest_v1/page/summary/"
PAGE = "https://en.wikipedia.org/wiki/"
_PAGE_SAFE = "/:@!$*(),;"
"""What Wikipedia leaves as it is in a page's address; the summary's title is one path segment."""

MAX_EXTRACT_CHARS = 6000
"""How much of the page's plain extract becomes facts (the lead and a little)."""

_STOP = {
    "the",
    "a",
    "an",
    "of",
    "and",
    "in",
    "on",
    "by",
    "to",
    "for",
    "is",
    "song",
    "about",
    "film",
    "book",
    "album",
}


_SONG_KINDS = {"song", "single"}
"""What the page of a song is called in its title's parenthesis."""

_GUEST = "feat|ft|featuring"
"""What stands before a guest in an artist's name, as a pattern."""

_RANK_BONUS = 0.3
"""What the first search result gains; the second gains half of it, and so on."""


def _fold(text: str) -> str:
    """Lower case, without accents, a curly apostrophe made straight."""
    text = unicodedata.normalize("NFKD", text.lower().replace("\u2019", "'"))
    return "".join(c for c in text if not unicodedata.combining(c))


def content_words(text: str) -> set[str]:
    """Lower-cased alphanumeric words minus stopwords and accents, plurals folded."""
    out = set()
    for w in re.findall(r"[a-z0-9']+", _fold(text)):
        if w in _STOP or len(w) < 2:
            continue
        out.add(w[:-1] if w.endswith("s") and len(w) > 3 else w)
    return out


def split_topic(topic: str) -> tuple[str, str | None]:
    """``"Burn by Original Broadway Cast"`` -> ``("Burn", "Original Broadway Cast")``; no ``by`` -> ``(topic, None)``."""
    m = re.match(r"^(.*\S)\s+(?:by|-|—)\s+(\S.*)$", topic.strip(), re.I)
    if m and len(m.group(1)) >= 2:
        return m.group(1).strip().strip('"'), m.group(2).strip()
    return topic.strip().strip('"'), None


def _bare(title: str) -> str:
    """A title to compare: no case, accents, double quotes or repeated spaces."""
    return " ".join(re.sub(r'["\u201c\u201d]', " ", _fold(title)).split())


def is_whole_topic(title: str | None, topic: str) -> bool:
    """Whether ``title``, less a final "(film)", is all of ``topic``: a "by" in it is a word of the title.

    >>> is_whole_topic("Stand by Me (film)", "Stand by Me"), is_whole_topic("Stand", "Stand by Me")
    (True, False)
    """
    title = title or ""
    return _bare(topic) in (_bare(title), _bare(_without_note(title)))


def work_and_artist(topic: str, prior: Dossier) -> tuple[str, str | None]:
    """What an earlier researcher resolved, as it is; failing that, the topic split."""
    if prior.subject:
        return prior.subject, prior.artist
    work, by = split_topic(topic)
    return work, by or prior.artist


def names_an_artist(topic: str, prior: Dossier) -> bool:
    """Whether :func:`work_and_artist` took the artist from the topic, which may be wrong."""
    return not prior.subject and split_topic(topic)[1] is not None


def _title_words(title: str) -> list[str]:
    """The words of a song's title in order, less "the", "song" and "single"."""
    words = re.findall(r"[a-z0-9]+", _fold(title).replace("'", ""))
    return [w for w in words if w not in _SONG_KINDS | {"the"}]


def _without_note(name: str) -> str:
    """``name`` less a final "(singer)"."""
    return re.sub(r"\s*\([^()]*\)$", "", name)


def _name_words(name: str) -> set[str]:
    """:func:`content_words` of an artist's name, initials in a row read as one word ("R.E.M.")."""
    return content_words(re.sub(r"(?<=\b\w)\.\s*(?=\w\b)", "", name))


def _artist_words(artist: str) -> set[str]:
    """The words of the artist's own name: no "(singer)", no guest after a "feat."."""
    guest = rf"(?<=\S)\s+[\[(]?(?:{_GUEST})\b\.?\s+(?=[^\s&])"  # not in "Little Feat"
    # the note may stand after the guest or before: "Little Feat (band)", "Ann (singer) feat. Bob"
    name = _without_note(artist)
    own = _without_note(re.split(guest, name, flags=re.I)[0])
    return _name_words(own) or _name_words(name)


def _without_artist_note(title: str, artist: str | None) -> str | None:
    """``title`` less a final "(Simon & Garfunkel song)" that names the artist.

    ``None`` when it has no such note. Nobody else's name will do ("Queen" is not in
    "(Queen Latifah song)"), but the artist may be one of several. Other kinds of page
    ("(Beatles album)", "(band)") are not the song.
    """
    m = re.match(r"^(.*\S)\s*\(([^()]*)\)$", title)
    names = _artist_words(artist or "")
    if not m or not names or not _SONG_KINDS & set(_fold(m[2]).split()):
        return None
    # a year is not a name, unless it is the artist's ("The 1975")
    note = re.sub(
        rf"\b(?:{'|'.join(_SONG_KINDS)}|\d{{4}})\b",
        lambda w: w[0] if w[0] in names else " ",
        _fold(m[2]),
    )
    parts = re.split(rf",|&|\b(?:and|with|{_GUEST})\b", note)
    return m[1] if names in map(_name_words, [note, *parts]) else None


def best_hit(
    results: list[dict], work: str, *, artist: str | None = None
) -> dict | None:
    """The hit whose title is most nearly the work; ``None`` when no title shares a content word.

    Score = precision (share of the title's content words found in the work)
    + recall (share of the work's words found in the title) + 1 for an exact
    title match + 0.25 when the artist's name appears in the title + a small
    bonus for search rank, so a near-tie goes to Wikipedia's own ordering.

    A "(Lionel Richie song)" that names the artist is not judged as part of the
    title, and outweighs the search rank:

    >>> pages = [{"title": "Hello"}, {"title": "Hello (Lionel Richie song)"}]
    >>> best_hit(pages, "Hello", artist="Lionel Richie")["title"]
    'Hello (Lionel Richie song)'
    """
    wanted = content_words(work)
    if not wanted:
        return None
    # A named work (an artist was given) must match nearly whole: "Actually
    # Sweet" must not resolve to "Actually Romantic". A loose topic may.
    min_fit = 1.5 if artist else 0.6
    best, best_score = None, 0.0
    for rank, r in enumerate(results):
        without_note = _without_artist_note(r["title"], artist)
        if without_note and _title_words(without_note) != _title_words(work):
            without_note = None  # another song by the artist, or its album was meant
        title = without_note or r["title"]
        tw = content_words(title)
        if not tw & wanted:
            continue
        fit = len(tw & wanted) / len(tw) + len(tw & wanted) / len(wanted)
        if fit < min_fit:
            continue
        score = fit + _RANK_BONUS / (rank + 1)
        if _bare(title) == _bare(work):
            score += 1.0
        if without_note:
            score += 2 * _RANK_BONUS
        elif artist and content_words(artist) & tw:
            score += 0.25
        if score > best_score:
            best, best_score = r, score
    return best


def _paragraph_facts(extract: str, url: str) -> list[Fact]:
    paras = [p.strip() for p in extract.split("\n") if p.strip()]
    facts: list[Fact] = []
    used = 0
    for p in paras:
        if p.startswith("=="):  # section heading
            continue
        if used + len(p) > MAX_EXTRACT_CHARS:
            break
        facts.append(Fact(text=p, source_url=url))
        used += len(p)
    return facts


@register_researcher("wikipedia")
def wikipedia(topic: str, *, prior: Dossier, http: Http) -> Dossier:
    """Resolve ``topic`` to one page and read its lead."""
    work, artist = work_and_artist(topic, prior)
    query = f'"{work}" {artist}' if artist else work
    hits = http.json(
        API,
        params={
            "action": "query",
            "list": "search",
            "srsearch": query,
            "srlimit": 6,
            "format": "json",
        },
    )
    results = (hits.get("query") or {}).get("search") or []
    if not results:
        return Dossier(
            topic=topic, missing=(f"wikipedia: no page found for {query!r}",)
        )
    if names_an_artist(topic, prior):
        if named := [r for r in results if is_whole_topic(r["title"], topic)]:
            work, artist, results = topic, prior.artist, named
    top = best_hit(results, work, artist=artist)
    if top is None:
        titles = ", ".join(r["title"] for r in results[:3])
        return Dossier(
            topic=topic,
            missing=(f"wikipedia: nothing matching {query!r} (nearest: {titles})",),
        )
    title = top["title"]
    name = title.replace(" ", "_")
    url = PAGE + quote(name, safe=_PAGE_SAFE)

    summary = http.json(REST_SUMMARY + quote(name, safe=""))
    description = summary.get("description") or ""
    lead = summary.get("extract") or ""

    page = http.json(
        API,
        params={
            "action": "query",
            "prop": "extracts",
            "explaintext": 1,
            "titles": title,
            "format": "json",
            "redirects": 1,
        },
    )
    pages = (page.get("query") or {}).get("pages") or {}
    extract = next(iter(pages.values()), {}).get("extract", "") if pages else ""

    return Dossier(
        topic=topic,
        subject=title,
        summary=(f"{title} — {description}\n\n" if description else "") + lead,
        facts=tuple(_paragraph_facts(extract, url)),
        sources=(Source(url=url, title=title, kind="wikipedia"),),
    )
