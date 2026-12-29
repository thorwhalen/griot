"""The researchers, against a fake HTTP: resolution, refusal of the nearest match, soft failure, merge."""

from __future__ import annotations

import pytest

import griot
from griot.research import research
from griot.research.genius import genius
from griot.research.wikipedia import best_hit, split_topic, wikipedia

from .conftest import FakeHttp

WIKI_API = "https://en.wikipedia.org/w/api.php"
WIKI_SUMMARY = "https://en.wikipedia.org/api/rest_v1/page/summary/"


def wiki_http(
    *titles: str, extract: str = "Lead paragraph.\n\n== History ==\nBuilt in 1846."
) -> FakeHttp:
    def api(params):
        if params.get("list") == "search":
            return {"query": {"search": [{"title": t} for t in titles]}}
        return {"query": {"pages": {"1": {"extract": extract}}}}

    return FakeHttp(
        json_routes={
            WIKI_API: api,
            WIKI_SUMMARY: {"description": "a church", "extract": "Lead paragraph."},
        }
    )


def test_split_topic():
    assert split_topic("The Sound of Silence by Simon & Garfunkel") == (
        "The Sound of Silence",
        "Simon & Garfunkel",
    )
    assert split_topic("Trinity Church Manhattan") == ("Trinity Church Manhattan", None)
    assert split_topic('"Burn" - Hamilton') == ("Burn", "Hamilton")


def test_best_hit_prefers_the_exact_title_over_the_album_ranked_first():
    hits = [
        {"title": "Sounds of Silence"},
        {"title": "The Sound of Silence"},
        {"title": "Simon & Garfunkel"},
    ]
    assert (
        best_hit(hits, "The Sound of Silence", artist="Simon & Garfunkel")["title"]
        == "The Sound of Silence"
    )
    assert best_hit([{"title": "Song"}, {"title": "Apple"}], "Trinity Church") is None


def test_wikipedia_resolves_and_cites_every_fact():
    http = wiki_http("Trinity Church (Manhattan)", "Trinity Church Cemetery")
    d = research("Trinity Church Manhattan", researchers=("wikipedia",), http=http)
    assert d.subject == "Trinity Church (Manhattan)"
    assert d.summary.startswith("Trinity Church (Manhattan) — a church")
    assert [f.text for f in d.facts] == ["Lead paragraph.", "Built in 1846."]
    assert all(
        f.source_url == "https://en.wikipedia.org/wiki/Trinity_Church_(Manhattan)"
        for f in d.facts
    )
    assert d.sources[0].kind == "wikipedia" and not d.missing


def test_wikipedia_refuses_the_nearest_match():
    d = research(
        "Actually Sweet by Taylor Swift",
        researchers=("wikipedia",),
        http=wiki_http("Actually Romantic", "Taylor Swift"),
    )
    assert d.subject is None and d.missing and "nothing matching" in d.missing[0]


def test_a_failing_researcher_is_recorded_not_raised():
    http = FakeHttp()  # every route raises
    d = research("anything", researchers=("genius", "wikipedia"), http=http)
    assert d.subject is None and len(d.missing) == 2
    assert d.missing[0].startswith("genius: failed") and d.missing[1].startswith(
        "wikipedia: failed"
    )
    assert "NOT FOUND" in d.as_brief()


def test_lrclib_times_and_carries_plain_lyrics_from_the_topic_alone():
    rec = {
        "id": 595765,
        "trackName": "The Sound of Silence",
        "artistName": "Simon & Garfunkel",
        "plainLyrics": "Hello darkness, my old friend\nI've come to talk with you again",
        "syncedLyrics": "[00:00.50] Hello darkness, my old friend\n[00:04.20] I've come to talk with you again\n[00:08.00] ",
    }
    http = FakeHttp(json_routes={"https://lrclib.net/api/get": rec})
    d = research(
        "The Sound of Silence by Simon & Garfunkel", researchers=("lrclib",), http=http
    )
    assert d.subject == "The Sound of Silence" and d.artist == "Simon & Garfunkel"
    assert d.lyrics.startswith("Hello darkness")
    assert [(t.index, t.start_s, t.end_s) for t in d.timed_lines] == [
        (0, 0.5, 4.2),
        (1, 4.2, 8.0),
    ]
    assert d.sources[0].kind == "lrclib"


def test_lrclib_without_an_artist_records_the_miss():
    d = research("Trinity Church", researchers=("lrclib",), http=FakeHttp())
    assert d.missing == ("lrclib: no song + artist to time (say '<song> by <artist>')",)


def test_genius_uses_the_official_api_with_a_token(monkeypatch):
    monkeypatch.setenv("GENIUS_ACCESS_TOKEN", "t0k")
    stub = {
        "id": 79538,
        "title": "The Sound of Silence",
        "full_title": "The Sound of Silence by Simon & Garfunkel",
        "url": "https://genius.com/x-lyrics",
        "primary_artist": {"name": "Simon & Garfunkel"},
    }
    http = FakeHttp(
        json_routes={
            "https://api.genius.com/search": {"response": {"hits": [{"result": stub}]}},
            "https://api.genius.com/songs/79538": {
                "response": {"song": {**stub, "release_date_for_display": "1964"}}
            },
            "https://api.genius.com/referents": {
                "response": {
                    "referents": [
                        {
                            "fragment": "Hello darkness",
                            "url": "u",
                            "annotations": [
                                {
                                    "body": {"plain": "bathroom, lights off"},
                                    "verified": True,
                                    "votes_total": 5,
                                }
                            ],
                        }
                    ]
                }
            },
        },
        text_routes={
            "https://genius.com/x-lyrics": '<div data-lyrics-container="true">Hello darkness<br/>my old friend</div>'
        },
    )
    d = research(
        "The Sound of Silence by Simon & Garfunkel", researchers=("genius",), http=http
    )
    assert d.subject == "The Sound of Silence" and d.artist == "Simon & Garfunkel"
    assert d.lyrics == "Hello darkness\nmy old friend"
    assert d.annotations[0].verified and d.annotations[0].body == "bathroom, lights off"
    api_calls = [u for u, _ in http.calls if "genius.com" in u and "-lyrics" not in u]
    assert len(api_calls) == 3 and all(
        u.startswith("https://api.genius.com") for u in api_calls
    )
    assert not d.missing


def test_genius_lyrics_page_refusal_is_soft(monkeypatch):
    monkeypatch.setenv("GENIUS_ACCESS_TOKEN", "t0k")
    stub = {
        "id": 1,
        "title": "Burn",
        "url": "https://genius.com/burn-lyrics",
        "primary_artist": {"name": "Cast"},
    }
    http = FakeHttp(
        json_routes={
            "https://api.genius.com/search": {"response": {"hits": [{"result": stub}]}},
            "https://api.genius.com/songs/1": {"response": {"song": stub}},
            "https://api.genius.com/referents": {"response": {"referents": []}},
        }
    )
    d = research("Burn by Cast", researchers=("genius",), http=http)
    assert d.subject == "Burn" and d.lyrics is None
    assert any("lyrics page was refused" in m for m in d.missing)


def test_merge_keeps_first_scalars_and_concatenates_sequences():
    a = griot.Dossier(
        topic="t",
        subject="A",
        facts=(griot.Fact("1", "u1"),),
        sources=(griot.Source("u1"),),
    )
    b = griot.Dossier(
        topic="t",
        subject="B",
        artist="X",
        facts=(griot.Fact("2", "u2"),),
        sources=(griot.Source("u1"), griot.Source("u2")),
    )
    m = griot.merge("t", [a, b])
    assert m.subject == "A" and m.artist == "X"
    assert [f.text for f in m.facts] == ["1", "2"] and [s.url for s in m.sources] == [
        "u1",
        "u2",
    ]
    assert griot.Dossier.from_dict(m.to_dict()) == m


def _best(work, artist, *titles):
    hit = best_hit([{"title": t} for t in titles], work, artist=artist)
    return hit and hit["title"]


def test_a_page_named_for_the_work_and_its_artist_is_the_work():
    song = "Hello (Lionel Richie song)"
    assert _best("Hello", "Lionel Richie", song) == song
    # ... also when the bare word has a page of its own, or another artist's
    assert _best("Hello", "Lionel Richie", "Hello", song) == song
    assert _best("Hello", "Lionel Richie", "Hello (Adele song)", song) == song


def test_the_artists_words_do_not_excuse_other_words():
    assert _best("Hello", "Lionel Richie", "Lionel Richie") is None
    assert _best("Hello", "Lionel Richie", "Lionel Richie Hello Goodbye Tour") is None
    # a work named after its artist keeps its words
    assert _best("Weezer", "Weezer", "Weezer discography", "Weezer") == "Weezer"


@pytest.mark.parametrize(
    "work, artist, titles, best",
    [
        # one word of the artist's name is not the artist
        ("Forever", "Chris Cornell", ["Forever (Chris Brown song)"], None),
        (
            "Forever",
            "Chris Cornell",
            ["Forever (song)", "Forever (Chris Brown song)"],
            "Forever (song)",
        ),
        # the artist's name outside a note is a part of the title
        (
            "Imagine",
            "John Lennon",
            ["Imagine: John Lennon", "Imagine (song)"],
            "Imagine (song)",
        ),
        ("Actually Sweet", "Taylor Swift", ["Sweet (Taylor Swift song)"], None),
        ("Sweet Swift", "Taylor Swift", ["Taylor Swift"], None),
        ("Angel", "The Band", ["Angel (band)", "Angel (song)"], "Angel (song)"),
        # nor is a longer name that holds the artist's
        ("Try", "Nelly", ["Try (Nelly Furtado song)"], None),
        (
            "Forever",
            "Drake",
            ["Forever (song)", "Forever (Nick Drake song)"],
            "Forever (song)",
        ),
        ("Angel", "Queen", ["Angel (Queen Latifah song)"], None),
        ("Angel", "The Band", ["Angel (Dave Matthews Band song)"], None),
        # one of several artists, a year, a name with an "and" in it
        (
            "Dilemma",
            "Nelly",
            ["Dilemma", "Dilemma (Nelly and Kelly Rowland song)"],
            "Dilemma (Nelly and Kelly Rowland song)",
        ),
        (
            "America",
            "Simon & Garfunkel",
            ["America", "America (1968 Simon & Garfunkel song)"],
            "America (1968 Simon & Garfunkel song)",
        ),
        # a longer title is another song of the artist's
        ("Rain", "Lady Gaga", ["Rain on Me (Lady Gaga and Ariana Grande song)"], None),
        (
            "Revolution",
            "The Beatles",
            ["Revolution 9 (Beatles song)", "Revolution (song)"],
            "Revolution (song)",
        ),
        # an album is not the song, nor the song the album
        (
            "Lover album",
            "Taylor Swift",
            ["Lover (album)", "Lover (Taylor Swift song)"],
            "Lover (album)",
        ),
        (
            "Hey Jude",
            "The Beatles",
            ["Hey Jude", "Hey Jude (Beatles album)"],
            "Hey Jude",
        ),
        (
            "Yesterday",
            "The Beatles",
            ["Yesterday (song)", "Yesterday (Beatles album)"],
            "Yesterday (song)",
        ),
        # the last of six results, quotes and accents
        (
            "Hello",
            "Lionel Richie",
            ["Hello", "A", "B", "C", "D", "Hello (Lionel Richie song)"],
            "Hello (Lionel Richie song)",
        ),
        (
            "Heroes",
            "David Bowie",
            ["Heroes", '"Heroes" (David Bowie song)'],
            '"Heroes" (David Bowie song)',
        ),
        (
            "Halo",
            "Beyonce",
            ["Halo", "Halo (Beyoncé song)"],
            "Halo (Beyoncé song)",
        ),
    ],
)
def test_the_page_of_the_work_by_that_artist(work, artist, titles, best):
    assert _best(work, artist, *titles) == best


def _asked(http, prefix):
    return [(u, p) for u, p in http.calls if u.startswith(prefix)]


def _genius_http(*songs: tuple[str, str]) -> FakeHttp:
    """The official API with these ``(title, artist)`` songs, in the order of a search."""
    stubs = [
        {"id": i, "title": t, "url": "", "primary_artist": {"name": a}}
        for i, (t, a) in enumerate(songs, 1)
    ]
    api = "https://api.genius.com"
    return FakeHttp(
        json_routes={
            f"{api}/search": {"response": {"hits": [{"result": s} for s in stubs]}},
            **{f"{api}/songs/{s['id']}": {"response": {"song": s}} for s in stubs},
            f"{api}/referents": {"response": {"referents": []}},
        }
    )


def test_a_resolved_title_is_not_split_again(monkeypatch):
    monkeypatch.setenv("GENIUS_ACCESS_TOKEN", "t0k")
    http = _genius_http(("Side by Side", "Ann Example"))
    wiki = wiki_http("Side by Side (Ann Example song)", "Side")
    http.json_routes.update(wiki.json_routes)
    d = research(
        "Side by Side by Ann Example", researchers=("genius", "wikipedia"), http=http
    )
    assert d.subject == "Side by Side" and d.artist == "Ann Example"
    assert _asked(http, WIKI_API)[0][1]["srsearch"] == '"Side by Side" Ann Example'
    assert d.sources[1].title == "Side by Side (Ann Example song)"


def test_genius_searches_with_what_was_resolved(monkeypatch):
    monkeypatch.setenv("GENIUS_ACCESS_TOKEN", "t0k")
    http = _genius_http(("Side by Side", "Ann Example"))
    prior = griot.Dossier(topic="t", subject="Side by Side", artist="Ann Example")
    genius("t", prior=prior, http=http)
    asked = _asked(http, "https://api.genius.com/search")
    assert asked[0][1] == {"q": "Side by Side Ann Example"}


def test_a_topic_that_is_a_title_with_by_in_it(monkeypatch):
    monkeypatch.setenv("GENIUS_ACCESS_TOKEN", "t0k")
    d = research(
        "Side by Side",
        researchers=("genius",),
        http=_genius_http(("Side", "Bob Sample"), ("Side by Side", "Ann Example")),
    )
    assert (d.subject, d.artist) == ("Side by Side", "Ann Example")
    d = research(
        "Side by Side",
        researchers=("wikipedia", "lrclib"),
        http=wiki_http("Side (Side song)", "Side by Side (film)"),
    )
    assert d.subject == "Side by Side (film)"
    # no artist is known, so nothing is timed
    assert d.missing[-1].startswith("lrclib: no song + artist")


@pytest.mark.parametrize(
    "title, segment, page",
    [
        ("AB/CD", "AB%2FCD", "AB/CD"),
        ("Who Is It?", "Who_Is_It%3F", "Who_Is_It%3F"),
        ("100% Sure", "100%25_Sure", "100%25_Sure"),
        ("Déjà (song)", "D%C3%A9j%C3%A0_%28song%29", "D%C3%A9j%C3%A0_(song)"),
    ],
)
def test_a_page_title_is_quoted_in_the_addresses(title, segment, page):
    http = wiki_http(title)
    d = research(title, researchers=("wikipedia",), http=http)
    assert _asked(http, WIKI_SUMMARY)[0][0] == WIKI_SUMMARY + segment
    assert d.sources[0].url == f"https://en.wikipedia.org/wiki/{page}"
    assert not d.missing


def test_the_song_by_the_named_artist_wins_over_a_title_that_repeats_the_topic(
    monkeypatch,
):
    monkeypatch.setenv("GENIUS_ACCESS_TOKEN", "t0k")
    http = _genius_http(("Lantern", "Ann Example"), ("Lantern by Ann Example", "Pupil"))
    d = research("Lantern by Ann Example", researchers=("genius",), http=http)
    assert (d.subject, d.artist) == ("Lantern", "Ann Example")


def test_genius_keeps_a_resolved_song_beside_one_named_like_the_topic(monkeypatch):
    monkeypatch.setenv("GENIUS_ACCESS_TOKEN", "t0k")
    http = _genius_http(("Lantern", "Ann Example"), ("Side by Side", "Bob Sample"))
    prior = griot.Dossier(topic="t", subject="Lantern")
    assert genius("Side by Side", prior=prior, http=http).subject == "Lantern"


def test_genius_keeps_its_own_order_when_no_title_is_the_whole_topic(monkeypatch):
    monkeypatch.setenv("GENIUS_ACCESS_TOKEN", "t0k")
    http = _genius_http(("Lantern!", "Ann Example"), ("Lantern (Live)", "Ann Example"))
    d = research("Lantern by Ann Example", researchers=("genius",), http=http)
    assert d.subject == "Lantern!"


def test_wikipedia_reads_the_whole_topic_when_a_page_is_named_by_it():
    # with "the Old Stone Bridge" left as an artist, no title fits the work "Down"
    http = wiki_http("Down", "Down by the Old Stone Bridge")
    d = research("Down by the Old Stone Bridge", researchers=("wikipedia",), http=http)
    assert d.subject == "Down by the Old Stone Bridge"


def test_an_artist_known_before_the_song_is_kept():
    http = wiki_http("Lantern", "Lantern (Ann Example song)")
    prior = griot.Dossier(topic="Lantern", artist="Ann Example")
    d = wikipedia("Lantern", prior=prior, http=http)
    assert d.subject == "Lantern (Ann Example song)"
    assert _asked(http, WIKI_API)[0][1]["srsearch"] == '"Lantern" Ann Example'


@pytest.mark.parametrize(
    "work, artist, titles, best",
    [
        # a name that is a year, or initials
        ("Lantern", "The 1975", ["Lantern", "Lantern (The 1975 song)"], 1),
        ("Lantern", "R.E.M.", ["Lantern", "Lantern (R.E.M. song)"], 1),
        ("Lantern", "R.E.M.", ["Lantern", "Lantern (Rem Sample song)"], 0),
        # what is said of the artist, or a guest, is not a part of the name
        (
            "Lantern",
            "Ann Example (singer)",
            ["Lantern", "Lantern (Ann Example song)"],
            1,
        ),
        ("Lantern", "Ann feat. Bob Sample", ["Lantern", "Lantern (Ann song)"], 1),
        ("Lantern", "Ann ft. Bob Sample", ["Lantern", "Lantern (Bob Sample song)"], 0),
        ("Lantern", "Ann", ["Lantern", "Lantern (Ann ft. Bob Sample song)"], 1),
        ("Lantern", "Ann (singer) Featuring Bob", ["Lantern", "Lantern (Ann song)"], 1),
        ("Lantern", "Ann Featherstone", ["Lantern", "Lantern (Ann song)"], 0),
        (
            "Lantern",
            "Little Feat",
            ["Lantern (Little song)", "Lantern (Little Feat song)"],
            1,
        ),
        ("Lantern", "Little Feat (band)", ["Lantern", "Lantern (Little song)"], 0),
        ("Lantern", "Little Feat & Ann", ["Lantern", "Lantern (Little song)"], 0),
        (
            "Lantern",
            "The Ft. Worth Band",
            ["Lantern", "Lantern (The Ft. Worth Band song)"],
            1,
        ),
        ("Lantern", "Ann [feat. Bob]", ["Lantern", "Lantern (Ann song)"], 1),
        ("Lantern", "BB King", ["Lantern", "Lantern (B. B. King song)"], 1),
        # initials, with or without spaces, before a full word
        ("Lantern", "J.Cole", ["Lantern", "Lantern (J. Cole song)"], 1),
        ("Lantern", "B.B. King", ["Lantern", "Lantern (B. B. King song)"], 1),
        # a year is still no name
        ("Lantern", "Ann Example", ["Lantern", "Lantern (1975 Ann Example song)"], 1),
        ("Lantern", "The 1975", ["Lantern", "Lantern (1984 song)"], 0),
    ],
)
def test_the_artist_is_found_however_the_name_is_written(work, artist, titles, best):
    assert _best(work, artist, *titles) == titles[best]
