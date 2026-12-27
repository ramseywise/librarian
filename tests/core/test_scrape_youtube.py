"""Unit tests for librarian/ingest/scrape_youtube.py — channel feeds and transcripts → raw/youtube/."""

from __future__ import annotations

import re
from pathlib import Path

import httpx
import pytest

from librarian.ingest import scrape_youtube
from librarian.ingest.lint_raw import DATE_SLUG_RE
from librarian.ingest.scrape_youtube import (
    CHANNELS_FILE,
    Channel,
    Snippet,
    Transcript,
    TranscriptBlockedError,
    Video,
    YouTubeScraper,
    _within_window,
    filename_for,
    format_transcript,
    known_video_ids,
    load_channels,
    max_minutes_for,
    parse_channel_feed,
    parse_channels,
    render,
    resolve_handle,
)

CHANNEL = Channel("demo", "UC" + "a" * 22, "Demo Channel", "ai-engineering")

FEED_FIXTURE = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns:yt="http://www.youtube.com/xml/schemas/2015"
      xmlns:media="http://search.yahoo.com/mrss/" xmlns="http://www.w3.org/2005/Atom">
 <title>Demo Channel</title>
 <entry>
  <id>yt:video:AbC_dEf-123</id>
  <yt:videoId>AbC_dEf-123</yt:videoId>
  <title>Evals for Agents: "What" Works</title>
  <link rel="alternate" href="https://www.youtube.com/watch?v=AbC_dEf-123"/>
  <published>2099-01-02T14:00:23+00:00</published>
  <media:group>
   <media:title>Evals for Agents</media:title>
   <media:description>Slides: https://example.com/slides
Repo: https://github.com/example/evals</media:description>
  </media:group>
 </entry>
 <entry>
  <id>yt:video:SHORTshort1</id>
  <yt:videoId>SHORTshort1</yt:videoId>
  <title>A quick tip</title>
  <link rel="alternate" href="https://www.youtube.com/shorts/SHORTshort1"/>
  <published>2099-01-01T10:00:00+00:00</published>
 </entry>
 <entry>
  <id>yt:video:OLDoldOLD12</id>
  <yt:videoId>OLDoldOLD12</yt:videoId>
  <title>An old talk</title>
  <link rel="alternate" href="https://www.youtube.com/watch?v=OLDoldOLD12"/>
  <published>2001-01-01T10:00:00+00:00</published>
 </entry>
 <entry>
  <title>No video id</title>
 </entry>
</feed>
"""


def _video(video_id: str = "AbC_dEf-123", title: str = "Evals for Agents") -> Video:
    return Video(
        CHANNEL, video_id, title, f"https://www.youtube.com/watch?v={video_id}", "2099-01-02"
    )


def _transcript(words: int = 400) -> Transcript:
    return Transcript([Snippet(float(i * 2), "word") for i in range(words)], "en", True)


# --- channel list -----------------------------------------------------------


def test_parse_channels_reads_state_and_fields() -> None:
    text = (
        "# comment\n\n"
        f"on  | demo | {CHANNEL.channel_id} | Demo Channel | ai-engineering  # trailing\n"
        f"off | other | UC{'b' * 22} | Other | data-science\n"
    )
    first, second = parse_channels(text)
    assert first == CHANNEL
    assert (second.key, second.enabled) == ("other", False)


@pytest.mark.parametrize(
    ("line", "message"),
    [
        (f"on | demo | UC{'a' * 22} | Demo", "5 fields"),
        (f"yes | demo | UC{'a' * 22} | Demo | x", "'on' or 'off'"),
        (f"on | Demo_1 | UC{'a' * 22} | Demo | x", "key"),
        ("on | demo | @handle | Demo | x", "channel id"),
    ],
)
def test_parse_channels_rejects_a_malformed_line(line: str, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        parse_channels(line)


def test_parse_channels_rejects_a_duplicate_key() -> None:
    line = f"on | demo | UC{'a' * 22} | Demo | x\n"
    with pytest.raises(ValueError, match="line 2: duplicate key"):
        parse_channels(line + line)


def test_shipped_channel_list_parses_with_unique_ids_and_some_channels_on() -> None:
    channels = load_channels(CHANNELS_FILE)
    assert len({c.channel_id for c in channels}) == len(channels)
    assert any(c.enabled for c in channels)
    assert any(not c.enabled for c in channels)


# --- feed -------------------------------------------------------------------


def test_parse_channel_feed_extracts_fields() -> None:
    videos = parse_channel_feed(FEED_FIXTURE, CHANNEL)
    assert [v.video_id for v in videos] == ["AbC_dEf-123", "SHORTshort1", "OLDoldOLD12"]
    first = videos[0]
    assert first.title == 'Evals for Agents: "What" Works'
    assert first.url == "https://www.youtube.com/watch?v=AbC_dEf-123"
    assert first.published == "2099-01-02"
    assert "github.com/example/evals" in first.description
    assert [v.is_short for v in videos] == [False, True, False]


def test_parse_channel_feed_malformed_xml_returns_empty() -> None:
    assert parse_channel_feed("<feed><entry>", CHANNEL) == []


def test_within_window_keeps_undated_and_rejects_old() -> None:
    assert _within_window(Video(CHANNEL, "x", "t", "u", published=""), since_days=7)
    assert not _within_window(Video(CHANNEL, "x", "t", "u", published="2001-01-01"), since_days=7)


def test_fetch_new_videos_drops_shorts_old_videos_and_disabled_channels() -> None:
    requested: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requested.append(str(request.url))
        return httpx.Response(200, text=FEED_FIXTURE)

    off = Channel("off", "UC" + "b" * 22, "Off", "x", enabled=False)
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        videos = scrape_youtube.fetch_new_videos([CHANNEL, off], since_days=7, client=client)

    assert [v.video_id for v in videos] == ["AbC_dEf-123"]
    assert len(requested) == 1
    assert CHANNEL.channel_id in requested[0]


def test_fetch_new_videos_survives_a_failing_feed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(scrape_youtube.time, "sleep", lambda _s: None)
    monkeypatch.setattr("librarian.ingest.base.time.sleep", lambda _s: None)
    other = Channel("other", "UC" + "b" * 22, "Other", "x")

    def handler(request: httpx.Request) -> httpx.Response:
        if CHANNEL.channel_id in str(request.url):
            return httpx.Response(404)
        return httpx.Response(200, text=FEED_FIXTURE)

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        videos = scrape_youtube.fetch_new_videos([CHANNEL, other], since_days=7, client=client)

    assert [v.channel.key for v in videos] == ["other"]


# --- transcript formatting --------------------------------------------------


def test_format_transcript_groups_by_minute_and_keeps_every_word() -> None:
    snippets = [
        Snippet(0.0, "hello\nthere"),
        Snippet(30.0, "still the first"),
        Snippet(61.0, "second paragraph"),
        Snippet(3725.0, "past the hour"),
    ]
    assert format_transcript(snippets).split("\n\n") == [
        "[00:00] hello there still the first",
        "[01:01] second paragraph",
        "[1:02:05] past the hour",
    ]


def test_format_transcript_empty() -> None:
    assert format_transcript([]) == ""


# --- writer -----------------------------------------------------------------


def test_filename_passes_raw_lint_and_separates_same_titled_videos() -> None:
    a, b = filename_for(_video("AbC_dEf-123")), filename_for(_video("ZyX_wVu-987"))
    assert DATE_SLUG_RE.match(a)
    assert a.startswith("2099-01-02-demo-evals-for-agents-")
    assert a != b


def test_filename_for_a_title_with_no_latin_letters() -> None:
    assert DATE_SLUG_RE.match(filename_for(_video(title="深入理解")))


def test_render_frontmatter_and_body() -> None:
    video = _video(title='Evals: "What" Works')
    video.description = "Repo: https://github.com/example/evals"
    text = render(video, _transcript(400), fetched="2099-01-03")

    import frontmatter

    post = frontmatter.loads(text)
    assert post["title"] == "Evals: 'What' Works"
    assert post["video_id"] == "AbC_dEf-123"
    assert post["confidence"] == "low"
    assert post["captions"] == "auto"
    assert post["words"] == 400
    assert post["sources"] == [f"raw/youtube/{filename_for(video)}"]
    assert "## Description\n\nRepo: https://github.com/example/evals" in text
    assert "## Transcript\n\n[00:00] word word" in text


def test_render_marks_human_captions() -> None:
    transcript = Transcript([Snippet(0.0, "hi")], "en", generated=False)
    assert "captions: manual" in render(_video(), transcript, fetched="2099-01-03")


def test_known_video_ids_reads_frontmatter(tmp_path: Path) -> None:
    (tmp_path / "a.md").write_text(render(_video(), _transcript(), "2099-01-03"), encoding="utf-8")
    (tmp_path / "b.md").write_text("---\ntitle: no id\n---\n", encoding="utf-8")
    assert known_video_ids(tmp_path) == {"AbC_dEf-123"}
    assert known_video_ids(tmp_path / "missing") == set()


# --- run --------------------------------------------------------------------


@pytest.fixture
def patched(monkeypatch: pytest.MonkeyPatch) -> dict[str, object]:
    """Three in-window videos from the feed, no network, no sleeping."""
    videos = [_video(f"video-{i:05d}", f"Talk {i}") for i in range(3)]
    state: dict[str, object] = {"videos": videos, "asked": []}
    monkeypatch.setattr(scrape_youtube, "fetch_new_videos", lambda *_a, **_k: state["videos"])
    monkeypatch.setattr(scrape_youtube.time, "sleep", lambda _s: None)
    return state


def _scraper(tmp_path: Path, **kwargs: int) -> YouTubeScraper:
    return YouTubeScraper(channels=[CHANNEL], output_dir=tmp_path, **kwargs)


def test_run_writes_new_videos_and_skips_known_ones(
    tmp_path: Path, patched: dict[str, object], monkeypatch: pytest.MonkeyPatch
) -> None:
    asked: list[str] = []

    def fake(video_id: str) -> Transcript:
        asked.append(video_id)
        return _transcript()

    monkeypatch.setattr(scrape_youtube, "fetch_transcript", fake)

    first = _scraper(tmp_path).run()
    assert len(first) == 3
    assert all(p.exists() for p in first)

    second = _scraper(tmp_path).run()
    assert second == []
    assert len(asked) == 3  # the second run asked YouTube for nothing


def test_run_skips_missing_and_short_transcripts(
    tmp_path: Path, patched: dict[str, object], monkeypatch: pytest.MonkeyPatch
) -> None:
    answers = {"video-00000": None, "video-00001": _transcript(10), "video-00002": _transcript()}
    monkeypatch.setattr(scrape_youtube, "fetch_transcript", lambda vid: answers[vid])
    written = _scraper(tmp_path).run()
    assert [re.search(r"talk-(\d)", p.name).group(1) for p in written] == ["2"]  # type: ignore[union-attr]


def test_run_cap_counts_written_files_not_attempts(
    tmp_path: Path, patched: dict[str, object], monkeypatch: pytest.MonkeyPatch
) -> None:
    answers = {"video-00000": None, "video-00001": _transcript(), "video-00002": _transcript()}
    monkeypatch.setattr(scrape_youtube, "fetch_transcript", lambda vid: answers[vid])
    assert len(_scraper(tmp_path, max_per_channel=1).run()) == 1


def _long_transcript(minutes: int) -> Transcript:
    """One 10-word snippet a minute, so `minutes` is exact and words stay above the floor."""
    return Transcript([Snippet(float(m * 60), "word " * 10) for m in range(minutes + 1)])


def test_max_minutes_for_prefers_the_channels_own_cap() -> None:
    podcast = Channel("pod", CHANNEL.channel_id, "Pod", "ai-engineering: interviews; max 90 min")
    assert max_minutes_for(podcast, 45) == 90
    assert max_minutes_for(CHANNEL, 45) == 45
    assert max_minutes_for(CHANNEL, 0) == 0


def test_run_skips_long_videos_without_spending_the_channel_cap(
    tmp_path: Path, patched: dict[str, object], monkeypatch: pytest.MonkeyPatch
) -> None:
    answers = {
        "video-00000": _long_transcript(70),
        "video-00001": _long_transcript(30),
        "video-00002": _long_transcript(40),
    }
    monkeypatch.setattr(scrape_youtube, "fetch_transcript", lambda vid: answers[vid])
    written = _scraper(tmp_path, max_minutes=45, max_per_channel=2).run()
    assert [re.search(r"talk-(\d)", p.name).group(1) for p in written] == ["1", "2"]  # type: ignore[union-attr]


def test_run_uses_the_channel_cap_over_the_run_cap(
    tmp_path: Path, patched: dict[str, object], monkeypatch: pytest.MonkeyPatch
) -> None:
    podcast = Channel("pod", CHANNEL.channel_id, "Pod", "interviews; max 90 min")
    patched["videos"] = [
        Video(podcast, "video-pod-001", "Episode", "https://youtu.be/x", "2099-01-02")
    ]
    monkeypatch.setattr(scrape_youtube, "fetch_transcript", lambda _vid: _long_transcript(70))
    written = YouTubeScraper(channels=[podcast], output_dir=tmp_path, max_minutes=45).run()
    assert len(written) == 1


def test_resolve_handle_sends_the_consent_cookie() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if "SOCS=CAI" not in request.headers.get("cookie", ""):
            return httpx.Response(200, text="<html>consent wall</html>")
        body = '{"externalId":"UC' + "a" * 22 + '"}<meta property="og:title" content="Demo">'
        return httpx.Response(200, text=body)

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        assert resolve_handle("@demo", client) == ("UC" + "a" * 22, "Demo")


def test_run_stops_at_a_block_and_keeps_what_it_wrote(
    tmp_path: Path, patched: dict[str, object], monkeypatch: pytest.MonkeyPatch
) -> None:
    asked: list[str] = []

    def fake(video_id: str) -> Transcript:
        asked.append(video_id)
        if len(asked) == 2:
            raise TranscriptBlockedError("IpBlocked")
        return _transcript()

    monkeypatch.setattr(scrape_youtube, "fetch_transcript", fake)
    written = _scraper(tmp_path).run()
    assert len(written) == 1
    assert len(asked) == 2  # the third video was never requested


def test_dry_run_writes_nothing_and_requests_no_transcript(
    tmp_path: Path, patched: dict[str, object], monkeypatch: pytest.MonkeyPatch
) -> None:
    def boom(_video_id: str) -> Transcript:
        raise AssertionError("a dry run must not request a transcript")

    monkeypatch.setattr(scrape_youtube, "fetch_transcript", boom)
    planned = _scraper(tmp_path, max_per_channel=2).run(dry_run=True)
    assert len(planned) == 2
    assert list(tmp_path.iterdir()) == []


# --- transcript fetch (library boundary) ------------------------------------


class _FakeTrack:
    language_code = "en"

    def __init__(self, generated: bool) -> None:
        self.is_generated = generated

    def fetch(self) -> list[Snippet]:
        return [Snippet(0.0, "hello"), Snippet(2.0, "  "), Snippet(4.0, "world")]


def _fake_api(monkeypatch: pytest.MonkeyPatch, listing: object) -> None:
    import youtube_transcript_api

    class _Api:
        def list(self, _video_id: str) -> object:
            if isinstance(listing, Exception):
                raise listing
            return listing

    monkeypatch.setattr(youtube_transcript_api, "YouTubeTranscriptApi", _Api)


def test_fetch_transcript_prefers_human_captions(monkeypatch: pytest.MonkeyPatch) -> None:
    class _Listing:
        def find_manually_created_transcript(self, _langs: object) -> _FakeTrack:
            return _FakeTrack(generated=False)

    _fake_api(monkeypatch, _Listing())
    transcript = scrape_youtube.fetch_transcript("x")
    assert transcript is not None
    assert transcript.generated is False
    assert [s.text for s in transcript.snippets] == ["hello", "world"]


def test_fetch_transcript_falls_back_to_generated(monkeypatch: pytest.MonkeyPatch) -> None:
    from youtube_transcript_api import NoTranscriptFound

    class _Listing:
        def find_manually_created_transcript(self, langs: object) -> _FakeTrack:
            raise NoTranscriptFound("x", langs, None)

        def find_generated_transcript(self, _langs: object) -> _FakeTrack:
            return _FakeTrack(generated=True)

    _fake_api(monkeypatch, _Listing())
    transcript = scrape_youtube.fetch_transcript("x")
    assert transcript is not None
    assert transcript.generated is True


def test_fetch_transcript_none_when_captions_are_disabled(monkeypatch: pytest.MonkeyPatch) -> None:
    from youtube_transcript_api import TranscriptsDisabled

    _fake_api(monkeypatch, TranscriptsDisabled("x"))
    assert scrape_youtube.fetch_transcript("x") is None


def test_fetch_transcript_raises_blocked(monkeypatch: pytest.MonkeyPatch) -> None:
    from youtube_transcript_api import IpBlocked

    _fake_api(monkeypatch, IpBlocked("x"))
    with pytest.raises(TranscriptBlockedError):
        scrape_youtube.fetch_transcript("x")


# --- CLI --------------------------------------------------------------------


def test_scraper_is_registered_with_source_name() -> None:
    from librarian.cli import main as cli_main  # noqa: F401 - import proves the verb table loads

    assert YouTubeScraper.source_name == "scrape-youtube"


def test_naming_an_off_channel_turns_it_on(tmp_path: Path) -> None:
    listing = tmp_path / "channels.txt"
    listing.write_text(
        f"on | demo | UC{'a' * 22} | Demo | x\noff | other | UC{'b' * 22} | Other | y\n",
        encoding="utf-8",
    )
    import argparse

    parser = argparse.ArgumentParser()
    YouTubeScraper._add_args(parser)
    args = parser.parse_args(["--channels-file", str(listing), "--channels", "other"])
    scraper = YouTubeScraper._from_args(args)
    assert [(c.key, c.enabled) for c in scraper._channels] == [("other", True)]

    args = parser.parse_args(["--channels-file", str(listing), "--channels", "nope"])
    with pytest.raises(SystemExit, match="Unknown channel key"):
        YouTubeScraper._from_args(args)


def test_run_stops_asking_at_the_request_budget(
    tmp_path: Path, patched: dict[str, object], monkeypatch: pytest.MonkeyPatch
) -> None:
    asked: list[str] = []

    def fake(video_id: str) -> Transcript:
        asked.append(video_id)
        return _transcript()

    monkeypatch.setattr(scrape_youtube, "fetch_transcript", fake)
    first = _scraper(tmp_path, max_requests=2).run()
    assert len(asked) == 2 and len(first) == 2
    second = _scraper(tmp_path, max_requests=2).run()  # the third video waited for this run
    assert len(asked) == 3 and len(second) == 1


def test_run_remembers_length_rejections_and_rejudges_them(
    tmp_path: Path, patched: dict[str, object], monkeypatch: pytest.MonkeyPatch
) -> None:
    asked: list[str] = []

    def fake(video_id: str) -> Transcript:
        asked.append(video_id)
        return _long_transcript(70)

    monkeypatch.setattr(scrape_youtube, "fetch_transcript", fake)
    skip = tmp_path / "cache" / "skipped.tsv"
    out = tmp_path / "raw"

    def scraper(cap: int) -> YouTubeScraper:
        return YouTubeScraper([CHANNEL], output_dir=out, max_minutes=cap, skip_file=skip)

    assert scraper(45).run() == []
    assert len(asked) == 3
    assert scraper(45).run() == []
    assert len(asked) == 3  # judged from the skip file, YouTube not asked again
    assert len(scraper(90).run()) == 3  # a raised cap fetches them once more
    assert len(asked) == 6
