"""The writers: registry, prompt, plan/quote, the gated write, the revision loop."""

from __future__ import annotations

import json

import braidio
import pytest

import griot
from griot.writers import RECORD_VOICE_ID, plan_write

from .conftest import good_reply


def test_three_writers_ship_and_are_data():
    assert {"general", "technical", "song"} <= set(griot.WRITERS)
    for w in griot.WRITERS.values():
        assert w.brief and w.title and w.blurb
        assert 2 <= len(w.voices) <= 4, (
            f"{w.name}: blend 2-4 voices, never impersonate one"
        )
        for v in w.voices:
            griot.voice_card(v)  # raises on an unknown voice
        assert w.format_id in braidio.formats.FORMATS
        assert w.researchers and all(r in griot.RESEARCHERS for r in w.researchers)


def test_a_writer_is_one_markdown_file_away():
    w = griot.writer_from_markdown(
        "---\nname: film\ntitle: The film critic\nvoices: david-sims, sean-fennessey\nwords_per_minute: 160\n---\nYou review films.\n"
    )
    assert (
        w.name == "film"
        and w.voices == ("david-sims", "sean-fennessey")
        and w.words_per_minute == 160
    )
    assert w.brief == "You review films."
    griot.register_writer(w)
    assert griot.get_writer("film") is w
    del griot.WRITERS["film"]
    with pytest.raises(KeyError, match="unknown writer"):
        griot.get_writer("film")


def test_the_prompt_carries_the_evidence_the_rules_and_the_voices(dossier):
    w = griot.get_writer("song")
    system, user = griot.build_prompt(w, dossier, minutes=3, angle="the 1965 overdub")
    assert '"picture_hints"' in system and '"record"' in system
    assert "Hello darkness, my old friend" in user  # the lyric sheet is evidence
    assert "TIMED LINES" in user and "Tom Wilson" in user
    assert "the 1965 overdub" in user
    assert "DO NOT" in user  # the checklist
    assert w.format.scripting[:40] in user
    for v in w.voices:
        assert griot.voice_card(v)[:60] in user
    assert "450 words" in user


def test_no_timed_lines_means_narration_only_is_demanded(dossier):
    d = griot.Dossier(
        topic=dossier.topic, subject=dossier.subject, summary=dossier.summary
    )
    _, user = griot.build_prompt(griot.get_writer("general"), d, minutes=2)
    assert "do not emit segment beats" in user


def test_plan_is_one_priced_call_and_quote_covers_every_call(dossier):
    w = griot.get_writer("general")
    plan = plan_write(w, dossier, minutes=3)
    assert len(plan.calls) == 1
    assert not plan.has_unknown_costs and plan.total_cost_usd > 0
    call = plan.calls[0]
    assert call.arguments["model"] == w.model and call.output_kind == "json"
    assert call.metadata["griot"]["writer"] == "general"
    q = griot.quote(w, dossier, minutes=3)
    assert q.calls == 1 + w.max_revisions
    assert q.llm_usd == pytest.approx(plan.total_cost_usd * q.calls)
    assert q.tts_usd and q.tts_usd > 0 and not q.has_unknown_costs
    assert q.total_usd == pytest.approx(q.llm_usd + q.tts_usd)
    assert q.target_words == 450


def test_an_unpriced_model_is_unknown_never_free(dossier):
    w = griot.Writer(name="x", title="x", brief="x", model="nobody/no-such-model")
    q = griot.quote(w, dossier, minutes=1)
    assert q.llm_unknown and q.llm_usd is None and q.has_unknown_costs


def test_write_parses_into_a_braidio_script_with_a_second_voice_for_the_record(dossier):
    w = griot.get_writer("song")
    calls = []

    def complete(plan):
        calls.append(plan)
        return good_reply(dossier), 0.02

    draft = griot.write(w, dossier, minutes=3, complete=complete)
    assert draft.ok, draft.report.findings
    assert len(calls) == 1 and draft.revisions == 0
    assert (
        isinstance(draft.script, braidio.Script)
        and draft.script.id_slug == "two-silences"
    )
    beats = draft.script.beats
    assert len(beats) == 5 and all(isinstance(b, braidio.Narration) for b in beats)
    record = beats[2]
    assert (
        record.voice == RECORD_VOICE_ID
        and record.style == "archive"
        and record.lead_gap_s >= 0.5
    )
    assert beats[0].voice is None  # the format's presenter
    assert len(draft.picture_hints) == 5 and draft.picture_hints[0].why
    assert draft.cost_usd_actual == pytest.approx(0.02)
    assert draft.sources_used == (dossier.sources[0].url,)
    payload = draft.to_dict()
    assert payload["ok"] and payload["script"]["beats"][2]["voice"] == RECORD_VOICE_ID


def test_a_failing_draft_gets_one_revision_with_the_findings_quoted_back(dossier):
    w = griot.get_writer("song")
    prompts = []

    def complete(plan):
        prompts.append(plan.calls[0].arguments["prompt"])
        return (
            good_reply(dossier, lyric_leak=True)
            if len(prompts) == 1
            else good_reply(dossier)
        ), 0.01

    draft = griot.write(w, dossier, minutes=3, complete=complete)
    assert len(prompts) == 2 and draft.revisions == 1 and draft.ok
    assert (
        "REVISION" in prompts[1]
        and "lyric_leak" in prompts[1]
        and "Hello darkness" in prompts[1]
    )
    assert draft.cost_usd_actual == pytest.approx(0.02)


def test_a_draft_that_still_fails_is_returned_with_its_report_not_shipped_silently(
    dossier,
):
    w = griot.get_writer("song")
    draft = griot.write(
        w,
        dossier,
        minutes=3,
        complete=lambda p: (good_reply(dossier, lyric_leak=True), 0.0),
    )
    assert not draft.ok and draft.revisions == w.max_revisions
    assert any(f.gate == "lyric_leak" for f in draft.report.findings)


def test_segments_are_kept_only_when_they_name_a_timed_line(dossier):
    w = griot.get_writer("song")
    obj = json.loads(good_reply(dossier))
    obj["beats"].insert(
        1,
        {
            "type": "segment",
            "reference": "Hello darkness, my old friend",
            "placement": "after",
        },
    )
    obj["beats"].insert(
        2, {"type": "segment", "reference": "a line the song does not have"}
    )
    obj["beats"].append({"type": "song", "text": "?"})
    draft = griot.draft_from_reply(json.dumps(obj), w, dossier, minutes=3)
    segs = [b for b in draft.script.beats if isinstance(b, braidio.SegmentBeat)]
    assert (
        len(segs) == 1
        and segs[0].rights == "copyright-third-party"
        and segs[0].placement == "after"
    )
    beat_drops = [d for d in draft.dropped if d.startswith("beat ")]
    assert len(beat_drops) == 2 and "does not name a timed line" in beat_drops[0]


def test_malformed_json_raises_a_clear_error(dossier):
    with pytest.raises(ValueError, match="not valid JSON"):
        griot.draft_from_reply(
            "```json\n{not json", griot.get_writer("general"), dossier, minutes=1
        )
    with pytest.raises(ValueError, match="'beats' list"):
        griot.draft_from_reply(
            '{"title": "x"}', griot.get_writer("general"), dossier, minutes=1
        )


def test_fenced_json_is_tolerated(dossier):
    reply = "```json\n" + good_reply(dossier) + "\n```"
    assert griot.draft_from_reply(
        reply, griot.get_writer("song"), dossier, minutes=3
    ).ok


def test_a_quote_before_research_is_a_ceiling_over_the_quote_after(dossier):
    w = griot.get_writer("song")
    before = griot.quote(
        w,
        griot.Dossier(topic=dossier.topic),
        minutes=3,
        extra_input_tokens=griot.DOSSIER_TOKEN_ALLOWANCE,
    )
    after = griot.quote(w, dossier, minutes=3)
    assert before.llm_usd >= after.llm_usd and before.tts_usd == after.tts_usd


def test_picture_hints_follow_their_beats_when_an_earlier_beat_is_dropped(dossier):
    """A dropped beat must not shift every later picture onto the wrong words."""
    w = griot.get_writer("song")
    obj = json.loads(good_reply(dossier))
    obj["beats"].insert(
        1, {"type": "segment", "reference": "not a timed line"}
    )  # dropped
    obj["picture_hints"] = [
        {"beat_index": i, "query": f"q{i}", "subject": f"s{i}", "why": "w"}
        for i in range(len(obj["beats"]))
    ]
    draft = griot.draft_from_reply(json.dumps(obj), w, dossier, minutes=3)
    assert len(draft.script.beats) == 5
    # raw beat 2 (the first after the dropped one) is kept beat 1, and its hint says so
    by_index = {h.beat_index: h for h in draft.picture_hints}
    assert by_index[1].query == "q2" and by_index[0].query == "q0"
    assert all(0 <= h.beat_index < 5 for h in draft.picture_hints)
    assert any("names no kept beat" in d for d in draft.dropped)


def _replies(*texts, prompts=None):
    """A ``complete`` that serves ``texts`` in turn, a cent each."""
    left = list(texts)

    def complete(plan):
        if prompts is not None:
            prompts.append(plan.calls[0].arguments["prompt"])
        return left.pop(0), 0.01

    return complete


TRUNCATED = '{"title": "Two silences", "beats": [{"type": "narr'


@pytest.mark.parametrize("bad", [TRUNCATED, "Sure! Here is the script.", '{"a": 1}'])
def test_an_unreadable_reply_uses_the_revision(dossier, bad):
    w, prompts = griot.get_writer("song"), []
    complete = _replies(bad, good_reply(dossier), prompts=prompts)
    draft = griot.write(w, dossier, minutes=3, complete=complete)
    assert draft.ok and draft.revisions == 1 and len(draft.script.beats) == 5
    assert "REVISION" in prompts[1] and "[json]" in prompts[1]
    assert draft.cost_usd_actual == pytest.approx(0.02)


def test_replies_that_stay_unreadable_come_back_as_a_failed_draft(dossier):
    w = griot.get_writer("song")
    complete = _replies(*[TRUNCATED] * (1 + w.max_revisions))
    draft = griot.write(w, dossier, minutes=3, complete=complete)
    assert not draft.ok and draft.revisions == w.max_revisions
    assert [f.gate for f in draft.report.findings] == ["json"]
    assert draft.raw["unreadable_reply"] == TRUNCATED
    assert draft.cost_usd_actual == pytest.approx(0.01 * (1 + w.max_revisions))
    payload = json.loads(json.dumps(draft.to_dict()))
    assert payload["ok"] is False and payload["script"]["beats"] == []
    assert payload["unreadable_reply"] == TRUNCATED


@pytest.mark.parametrize("echo", [None, 3, "text"])
def test_a_reply_that_echoes_the_unreadable_key_is_a_script(dossier, echo):
    from dataclasses import replace

    w, prompts = replace(griot.get_writer("song"), max_revisions=2), []
    leaky = json.loads(good_reply(dossier, lyric_leak=True))
    echoing = json.dumps({**leaky, "unreadable_reply": echo})
    complete = _replies(TRUNCATED, echoing, good_reply(dossier), prompts=prompts)
    draft = griot.write(w, dossier, minutes=3, complete=complete)
    assert draft.ok and draft.revisions == 2
    assert leaky["beats"][0]["text"][:20] in prompts[2]  # the draft to revise
    draft = griot.draft_from_reply(echoing, w, dossier, minutes=3)
    assert "unreadable_reply" not in draft.to_dict()


def test_a_gate_that_breaks_is_not_the_replys_fault(dossier, monkeypatch):
    from griot import writers

    def broken(*args, **kwargs):
        raise ValueError("my gate has a bug")

    monkeypatch.setattr(writers, "run_gates", broken)
    with pytest.raises(ValueError, match="my gate has a bug"):
        complete = _replies(good_reply(dossier))
        griot.write("song", dossier, minutes=3, complete=complete)


@pytest.fixture
def paid(monkeypatch, tmp_path):
    """The real falaw cache in a scratch folder, over a fake fal.

    Call it with the replies to come; it returns the list of the prompts paid for.
    """
    import falaw.core

    monkeypatch.setenv("FALAW_DATA_DIR", str(tmp_path / "falaw"))
    monkeypatch.delenv("FALAW_CACHE_DIR", raising=False)
    left, prompts = [], []

    def call_fal(application, arguments, **_):
        prompts.append(arguments["prompt"])
        return {"output": left.pop(0)}

    monkeypatch.setattr(falaw.core, "call_fal", call_fal)

    def expect(*replies):
        left[:] = replies
        prompts.clear()
        return prompts

    return expect


def _titled(dossier, title):
    return json.dumps({**json.loads(good_reply(dossier)), "title": title})


def test_a_finished_film_replays_free_after_an_unreadable_first_reply(dossier, paid):
    calls = paid(TRUNCATED, _titled(dossier, "one"))
    assert griot.write("song", dossier, minutes=3).ok and len(calls) == 2
    calls = paid(_titled(dossier, "two"))
    draft = griot.write("song", dossier, minutes=3)
    assert calls == [] and draft.ok and draft.script.title == "one"


def test_a_retry_is_not_stuck_with_a_cached_unreadable_reply(dossier, paid):
    calls = paid(TRUNCATED, TRUNCATED + " ")
    assert not griot.write("song", dossier, minutes=3).ok
    assert len(calls) == 2  # what was just paid for is not asked for again
    calls = paid(good_reply(dossier))
    before = griot.quote("song", dossier, minutes=3)
    draft = griot.write("song", dossier, minutes=3)
    assert draft.ok and len(calls) == 1 and "REVISION" in calls[0]
    assert 0 < draft.cost_usd_actual <= before.llm_usd  # cached or not, it is priced
    calls = paid()
    assert griot.write("song", dossier, minutes=3).ok and calls == []


def test_an_unpriced_model_stays_unknown_when_its_reply_is_cached(dossier, paid):
    from dataclasses import replace

    w = replace(griot.get_writer("song"), model="nobody/no-such-model")
    paid(good_reply(dossier))
    griot.write(w, dossier, minutes=3)
    assert griot.quote(w, dossier, minutes=3).llm_unknown


def test_the_revision_quotes_only_the_start_of_an_unreadable_reply(dossier):
    prompts, long = [], "no JSON here. " * 5000
    complete = _replies(long, good_reply(dossier), prompts=prompts)
    assert griot.write("song", dossier, minutes=3, complete=complete).ok
    assert "no JSON here." in prompts[1]
    assert len(prompts[1]) < len(prompts[0]) + 4000


@pytest.mark.parametrize(
    "reply", ['{"beats": ["Hello there"]}', '{"beats": [3]}', "[" * 100_000]
)
def test_beats_that_are_no_objects_are_unreadable(dossier, reply):
    complete = _replies(reply, good_reply(dossier))
    draft = griot.write("song", dossier, minutes=3, complete=complete)
    assert draft.ok and draft.revisions == 1


@pytest.mark.parametrize(
    "change, note",
    [
        ({"picture_hints": 5}, "picture_hints is not a list"),
        ({"sources_used": "http://x"}, "sources_used is not a list"),
    ],
)
def test_a_list_of_another_shape_is_dropped(dossier, change, note):
    reply = json.dumps({**json.loads(good_reply(dossier)), **change})
    draft = griot.draft_from_reply(reply, griot.get_writer("song"), dossier, minutes=3)
    assert note in draft.dropped and len(draft.script.beats) == 5


@pytest.mark.parametrize("gap", ["0.4s", [1], float("nan"), float("inf")])
def test_a_gap_that_is_no_number_is_dropped(dossier, gap):
    obj = json.loads(good_reply(dossier))
    obj["beats"][0]["lead_gap_s"] = gap
    obj["beats"].append("and so on")
    draft = griot.draft_from_reply(
        json.dumps(obj), griot.get_writer("song"), dossier, minutes=3
    )
    assert draft.script.beats[0].lead_gap_s == 0 and len(draft.script.beats) == 5
    assert any("lead_gap_s" in d for d in draft.dropped)
    assert "beat 5: not an object" in draft.dropped


def test_a_clip_placed_nowhere_known_is_dropped(dossier):
    from dataclasses import replace

    line = griot.TimedLine(0, 1.0, None, "a line of the song")
    obj = {"beats": [{"type": "segment", "reference": line.text, "placement": "over"}]}
    draft = griot.draft_from_reply(
        json.dumps(obj),
        griot.get_writer("song"),
        replace(dossier, timed_lines=(line,)),
        minutes=3,
    )
    assert draft.script.beats == [] and "placement" in draft.dropped[0]


def test_half_a_surrogate_pair_in_a_reply_is_dropped(dossier, tmp_path):
    prompts = []
    bad = good_reply(dossier, words=40).replace("Two Silences", "Two \\ud83d Silences")
    whole = good_reply(dossier).replace("Two Silences", "Two \\ud83c\\udfb5 Silences")
    draft = griot.write(
        "song", dossier, minutes=3, complete=_replies(bad, whole, prompts=prompts)
    )
    assert len(prompts) == 2 and "Two  Silences" in prompts[1]  # revised, not raised
    assert draft.script.title == "Two \U0001f3b5 Silences"  # a whole pair is kept
