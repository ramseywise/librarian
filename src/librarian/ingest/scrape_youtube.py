"""Fetch new videos from subscribed YouTube channels, with transcripts → raw/youtube/

Every channel publishes an Atom feed of its latest 15 uploads at
`youtube.com/feeds/videos.xml?channel_id=...`, so a subscription is one line in
`youtube_channels.txt` and needs no Google account or API key. For each new video in the date
window this writes one raw file: the feed's metadata and description, then the caption track
with a timestamp per paragraph.

Mirrors scrape_feeds.py: fetch → parse → filter → dedup → write. Two differences:

- The transcript comes from `youtube-transcript-api`, which reads an endpoint YouTube does not
  document and sometimes blocks. A video with no captions is skipped and tried again next run;
  a block ends the run at once (what was written stays), because retrying only extends it.
- Captions are usually machine-generated, so every file is `confidence: low`. The ingest skill's
  Transcript Cleaning step writes the cleaned copy that is compiled; this file stays as fetched.

Usage:
    uv run librarian scrape youtube --list-channels
    uv run librarian scrape youtube --dry-run
    uv run librarian scrape youtube --channels aiengineer --since-days 30 --max-per-channel 5
    uv run librarian scrape youtube --min-words 600 --max-minutes 45 --max-per-channel 3
    uv run librarian scrape youtube --resolve @statquest
"""

from __future__ import annotations

import argparse
import hashlib
import re
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
import structlog

from librarian.config import get_settings
from librarian.ingest.base import ScraperBase, request_with_retry, safe_client
from librarian.ingest.safe_http import FEED_MAX_BYTES, HTML_MAX_BYTES

log = structlog.get_logger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

CHANNELS_FILE = Path(__file__).with_name("youtube_channels.txt")
DEFAULT_OUTPUT_DIR = get_settings().raw_dir / "youtube"
DEFAULT_SINCE_DAYS = 14
DEFAULT_MAX_PER_CHANNEL = 5
# Below this a "video" is a trailer, a teaser or a clip with music: nothing to compile.
DEFAULT_MIN_WORDS = 300
# 0 = no length cap. A channel whose scope says "max N min" uses N instead, so a podcast
# channel can run longer than the conference talks a run is usually capped for.
DEFAULT_MAX_MINUTES = 0
# 0 = no limit. YouTube blocks an address after a burst of transcript requests (about 45 in
# two hours did it on 2026-12-25), so the scheduled job spends a small budget per run.
DEFAULT_MAX_REQUESTS = 0
# Videos rejected for length: id, minutes, words. A later run re-judges them against its own
# limits from this file instead of asking YouTube again, so a rejected video costs one request
# ever, and one whose channel cap is later raised is fetched once more.
DEFAULT_SKIP_FILE = get_settings().root / ".cache" / "youtube-skipped.tsv"

FEED_URL = "https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
WATCH_URL = "https://www.youtube.com/watch?v={video_id}"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; librarian-kb/1.0)", "Accept-Language": "en"}
# From an EU address youtube.com/@handle redirects to consent.youtube.com, a page with no channel
# id. This cookie records the "reject all" choice, so the channel page itself is served.
CONSENT_HEADERS = {"Cookie": "SOCS=CAI"}

FEED_SLEEP_S = 1.0
# Transcript requests are the ones YouTube rate-limits; keep them well apart.
TRANSCRIPT_SLEEP_S = 2.0
PARAGRAPH_SECONDS = 60.0
LANGUAGES = ("en", "en-US", "en-GB")

_NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "yt": "http://www.youtube.com/xml/schemas/2015",
    "media": "http://search.yahoo.com/mrss/",
}
_CHANNEL_ID_RE = re.compile(r"^UC[\w-]{22}$")
_KEY_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
_VIDEO_ID_LINE_RE = re.compile(r"^video_id:\s*(\S+)$", re.MULTILINE)
_SCOPE_MAX_MINUTES_RE = re.compile(r"\bmax (\d+) min\b")


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Channel:
    """One line of youtube_channels.txt."""

    key: str  # short slug, used in filenames and --channels
    channel_id: str  # UC… id; `--resolve @handle` prints it
    name: str
    scope: str  # which subjects or pillars it feeds
    enabled: bool = True


@dataclass
class Video:
    channel: Channel
    video_id: str
    title: str
    url: str
    published: str = ""  # YYYY-MM-DD ("" if the feed omits it)
    description: str = ""
    is_short: bool = False


@dataclass(frozen=True)
class Snippet:
    start: float  # seconds from the start of the video
    text: str


@dataclass
class Transcript:
    snippets: list[Snippet] = field(default_factory=list)
    language: str = "en"
    generated: bool = True

    @property
    def words(self) -> int:
        return sum(len(s.text.split()) for s in self.snippets)

    @property
    def minutes(self) -> int:
        return round(self.snippets[-1].start / 60) if self.snippets else 0


class TranscriptBlockedError(RuntimeError):
    """YouTube refused the transcript request for this address; further requests will fail too."""


# ---------------------------------------------------------------------------
# Channel list
# ---------------------------------------------------------------------------


def parse_channels(text: str) -> list[Channel]:
    """Parse `on|off | key | channel_id | name | scope` lines; `#` starts a comment.

    A malformed line raises ValueError naming it: a silently dropped subscription would look
    like a quiet channel.
    """
    channels: list[Channel] = []
    seen: set[str] = set()
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) != 5:
            raise ValueError(f"line {number}: expected 5 fields separated by '|', got {len(parts)}")
        state, key, channel_id, name, scope = parts
        if state not in ("on", "off"):
            raise ValueError(f"line {number}: first field must be 'on' or 'off', got {state!r}")
        if not _KEY_RE.match(key):
            raise ValueError(f"line {number}: key {key!r} must be lowercase letters, digits, '-'")
        if not _CHANNEL_ID_RE.match(channel_id):
            raise ValueError(f"line {number}: {channel_id!r} is not a channel id (UC + 22 chars)")
        if key in seen:
            raise ValueError(f"line {number}: duplicate key {key!r}")
        seen.add(key)
        channels.append(Channel(key, channel_id, name, scope, enabled=state == "on"))
    return channels


def load_channels(path: Path = CHANNELS_FILE) -> list[Channel]:
    return parse_channels(path.read_text(encoding="utf-8"))


def max_minutes_for(channel: Channel, default: int) -> int:
    """The channel's own "max N min" from its scope when there is one, else `default` (0 = none)."""
    match = _SCOPE_MAX_MINUTES_RE.search(channel.scope)
    return int(match.group(1)) if match else default


def resolve_handle(handle: str, client: httpx.Client) -> tuple[str, str] | None:
    """(channel_id, channel name) for an @handle, read from the channel page; None if not found."""
    handle = handle.lstrip("@")
    try:
        resp = request_with_retry(
            client,
            "GET",
            f"https://www.youtube.com/@{handle}",
            headers=CONSENT_HEADERS,
            max_bytes=HTML_MAX_BYTES,
        )
    except httpx.HTTPError as exc:
        log.warning("youtube.resolve_error", handle=handle, error=str(exc))
        return None
    match = re.search(r'"externalId":"(UC[\w-]{22})"', resp.text)
    if match is None:
        if resp.url.host == "consent.youtube.com":
            log.warning("youtube.resolve_consent_wall", handle=handle)
        return None
    title = re.search(r'<meta property="og:title" content="([^"]*)"', resp.text)
    return match.group(1), title.group(1) if title else handle


# ---------------------------------------------------------------------------
# Feed parsing
# ---------------------------------------------------------------------------


def _text(elem: ET.Element | None) -> str:
    return (elem.text or "").strip() if elem is not None else ""


def parse_channel_feed(xml_text: str, channel: Channel) -> list[Video]:
    """Parse a channel's Atom feed into Videos (newest first, as YouTube serves it)."""
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        log.warning("youtube.feed_parse_error", channel=channel.key, error=str(exc))
        return []

    videos: list[Video] = []
    for entry in root.findall("atom:entry", _NS):
        video_id = _text(entry.find("yt:videoId", _NS))
        title = _text(entry.find("atom:title", _NS))
        if not video_id or not title:
            continue
        link = entry.find("atom:link", _NS)
        href = link.get("href", "") if link is not None else ""
        videos.append(
            Video(
                channel=channel,
                video_id=video_id,
                title=title,
                url=WATCH_URL.format(video_id=video_id),
                published=_text(entry.find("atom:published", _NS))[:10],
                description=_text(entry.find("media:group/media:description", _NS)),
                is_short="/shorts/" in href,
            )
        )
    return videos


def _within_window(video: Video, since_days: int) -> bool:
    """Undated videos are kept: dedup is the real guard (same rule as scrape_feeds)."""
    if not video.published:
        return True
    cutoff = (datetime.now(tz=UTC) - timedelta(days=since_days)).strftime("%Y-%m-%d")
    return video.published >= cutoff


def fetch_new_videos(channels: list[Channel], since_days: int, client: httpx.Client) -> list[Video]:
    """Videos inside the window across the enabled channels, Shorts left out."""
    videos: list[Video] = []
    active = [c for c in channels if c.enabled]
    for i, channel in enumerate(active):
        if i > 0:
            time.sleep(FEED_SLEEP_S)
        url = FEED_URL.format(channel_id=channel.channel_id)
        try:
            resp = request_with_retry(client, "GET", url, max_bytes=FEED_MAX_BYTES)
        except httpx.HTTPError as exc:
            log.warning("youtube.feed_error", channel=channel.key, error=str(exc))
            continue
        found = parse_channel_feed(resp.text, channel)
        kept = [v for v in found if not v.is_short and _within_window(v, since_days)]
        log.info("youtube.feed", channel=channel.key, entries=len(found), in_window=len(kept))
        videos.extend(kept)
    return videos


# ---------------------------------------------------------------------------
# Transcript
# ---------------------------------------------------------------------------


def fetch_transcript(video_id: str) -> Transcript | None:
    """The video's English captions (a person's over machine-generated), or None if it has none.

    Raises TranscriptBlockedError when YouTube refuses this address. Imported lazily so the
    module, its feed parsing and its tests load without the dependency.
    """
    from youtube_transcript_api import (
        CouldNotRetrieveTranscript,
        IpBlocked,
        RequestBlocked,
        YouTubeTranscriptApi,
    )

    try:
        listing = YouTubeTranscriptApi().list(video_id)
        try:
            track = listing.find_manually_created_transcript(LANGUAGES)
        except CouldNotRetrieveTranscript:
            track = listing.find_generated_transcript(LANGUAGES)
        fetched = track.fetch()
    except (IpBlocked, RequestBlocked) as exc:
        raise TranscriptBlockedError(type(exc).__name__) from exc
    except CouldNotRetrieveTranscript as exc:
        # No captions, captions disabled, not yet generated, age-restricted, removed.
        log.info("youtube.no_transcript", video_id=video_id, reason=type(exc).__name__)
        return None

    snippets = [Snippet(start=float(s.start), text=s.text) for s in fetched if s.text.strip()]
    return Transcript(snippets=snippets, language=track.language_code, generated=track.is_generated)


def _timestamp(seconds: float) -> str:
    total = int(seconds)
    hours, rest = divmod(total, 3600)
    minutes, secs = divmod(rest, 60)
    return f"{hours}:{minutes:02d}:{secs:02d}" if hours else f"{minutes:02d}:{secs:02d}"


def format_transcript(snippets: list[Snippet], paragraph_seconds: float = PARAGRAPH_SECONDS) -> str:
    """Join caption snippets into one paragraph per `paragraph_seconds`, each led by its time.

    Nothing is dropped or reworded: punctuation, speakers and mangled terms are the cleaning
    step's job, and it needs the text as YouTube gave it.
    """
    paragraphs: list[str] = []
    current: list[str] = []
    started = 0.0
    for snippet in snippets:
        if current and snippet.start - started >= paragraph_seconds:
            paragraphs.append(f"[{_timestamp(started)}] {' '.join(current)}")
            current = []
        if not current:
            started = snippet.start
        current.append(" ".join(snippet.text.split()))
    if current:
        paragraphs.append(f"[{_timestamp(started)}] {' '.join(current)}")
    return "\n\n".join(paragraphs)


# ---------------------------------------------------------------------------
# Dedup and file writer
# ---------------------------------------------------------------------------


def known_video_ids(output_dir: Path) -> set[str]:
    """Video ids already captured, read from the `video_id:` line of the files in output_dir.

    Cleaned copies written by the ingest skill carry the same line, so they count too.
    """
    seen: set[str] = set()
    if not output_dir.exists():
        return seen
    for path in output_dir.glob("*.md"):
        try:
            head = path.read_text(encoding="utf-8", errors="ignore")[:800]
        except OSError:
            continue
        match = _VIDEO_ID_LINE_RE.search(head)
        if match:
            seen.add(match.group(1))
    return seen


def load_skipped(path: Path | None) -> dict[str, tuple[int, int]]:
    """{video_id: (minutes, words)} from the skip file; empty when there is none."""
    skipped: dict[str, tuple[int, int]] = {}
    if path is None or not path.exists():
        return skipped
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split("\t")
        if len(parts) == 3 and parts[1].isdigit() and parts[2].isdigit():
            skipped[parts[0]] = (int(parts[1]), int(parts[2]))
    return skipped


def _record_skipped(path: Path | None, video_id: str, transcript: Transcript) -> None:
    if path is None:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(f"{video_id}\t{transcript.minutes}\t{transcript.words}\n")


def _quoted(value: str) -> str:
    """A one-line double-quoted YAML scalar."""
    return '"' + " ".join(value.split()).replace("\\", "\\\\").replace('"', "'") + '"'


def filename_for(video: Video) -> str:
    """`YYYY-MM-DD-<channel key>-<title slug>-<id hash>.md`, the raw/ date-slug convention.

    The video id itself has capitals and underscores, which `ingest lint-raw` rejects, so a
    short hash of it keeps two same-titled uploads apart.
    """
    date = video.published or datetime.now(tz=UTC).strftime("%Y-%m-%d")
    slug = re.sub(r"[^a-z0-9]+", "-", video.title.lower()).strip("-")[:50].strip("-")
    digest = hashlib.sha1(video.video_id.encode(), usedforsecurity=False).hexdigest()[:8]
    return f"{date}-{video.channel.key}-{slug or 'video'}-{digest}.md"


def render(video: Video, transcript: Transcript, fetched: str) -> str:
    captions = "auto" if transcript.generated else "manual"
    filename = filename_for(video)
    description = video.description.strip() or "_No description in the feed._"
    return f"""---
title: {_quoted(video.title)}
url: {video.url}
video_id: {video.video_id}
source_type: video
source_name: {_quoted(video.channel.name)}
channel_key: {video.channel.key}
channel_id: {video.channel.channel_id}
confidence: low
captions: {captions}
language: {transcript.language}
published: {video.published}
fetched: {fetched}
duration_min: {transcript.minutes}
words: {transcript.words}
tags: [video, youtube, {video.channel.key}]
summary: {_quoted(f"{video.channel.name} — {video.title[:80]}")}
sources:
  - raw/youtube/{filename}
---

# {video.title}

**Channel**: {video.channel.name} ({video.channel.scope})
**Published**: {video.published or "unknown"}
**Link**: [{video.url}]({video.url})
**Captions**: {captions} ({transcript.language}), about {transcript.minutes} min, {transcript.words} words

## Description

{description}

## Transcript

{format_transcript(transcript.snippets)}
"""


# ---------------------------------------------------------------------------
# Scraper class
# ---------------------------------------------------------------------------


class YouTubeScraper(ScraperBase):
    source_name = "scrape-youtube"
    output_dir = DEFAULT_OUTPUT_DIR

    def __init__(
        self,
        channels: list[Channel],
        since_days: int = DEFAULT_SINCE_DAYS,
        max_per_channel: int = DEFAULT_MAX_PER_CHANNEL,
        min_words: int = DEFAULT_MIN_WORDS,
        output_dir: Path = DEFAULT_OUTPUT_DIR,
        max_minutes: int = DEFAULT_MAX_MINUTES,
        max_requests: int = DEFAULT_MAX_REQUESTS,
        skip_file: Path | None = None,
    ) -> None:
        self._channels = channels
        self._since_days = since_days
        self._max_per_channel = max_per_channel
        self._min_words = min_words
        self._max_minutes = max_minutes
        self._max_requests = max_requests
        self._skip_file = skip_file
        self.output_dir = output_dir

    def _rejected(self, channel: Channel, minutes: int, words: int) -> str | None:
        """'too_short' or 'too_long' under this run's limits, else None."""
        if words < self._min_words:
            return "too_short"
        cap = max_minutes_for(channel, self._max_minutes)
        if cap and minutes > cap:
            return "too_long"
        return None

    def run(self, dry_run: bool = False) -> list[Path]:
        """Write one raw file per new video with captions. Returns the paths written."""
        with safe_client(timeout=30, headers=HEADERS) as client:
            videos = fetch_new_videos(self._channels, self._since_days, client)

        known = known_video_ids(self.output_dir)
        skipped = load_skipped(self._skip_file)
        fetched = datetime.now(tz=UTC).strftime("%Y-%m-%d")
        written: list[Path] = []
        counts = {
            "known": 0,
            "over_cap": 0,
            "no_transcript": 0,
            "too_short": 0,
            "too_long": 0,
            "skipped_before": 0,
            "over_budget": 0,
        }
        per_channel: dict[str, int] = {}
        blocked = False
        requests_made = 0

        for video in videos:
            if video.video_id in known:
                counts["known"] += 1
                continue
            if per_channel.get(video.channel.key, 0) >= self._max_per_channel:
                counts["over_cap"] += 1
                continue
            if video.video_id in skipped and self._rejected(
                video.channel, *skipped[video.video_id]
            ):
                counts["skipped_before"] += 1
                continue
            if self._max_requests and requests_made >= self._max_requests and not dry_run:
                counts["over_budget"] += 1
                continue
            out_path = self.output_dir / filename_for(video)
            if dry_run:
                # No transcript request: a dry run costs YouTube one feed fetch per channel.
                per_channel[video.channel.key] = per_channel.get(video.channel.key, 0) + 1
                print(f"[youtube] would fetch: {video.published}  {video.title[:80]}")
                print(f"  {video.url} -> {out_path.name}")
                written.append(out_path)
                continue

            if requests_made:
                time.sleep(TRANSCRIPT_SLEEP_S)
            requests_made += 1
            try:
                transcript = fetch_transcript(video.video_id)
            except TranscriptBlockedError as exc:
                log.error("youtube.blocked", video_id=video.video_id, reason=str(exc))
                blocked = True
                break
            if transcript is None:
                counts["no_transcript"] += 1
                continue
            # Checked before the file is written, so a long episode does not use up the
            # channel's per-run cap (the feed carries no duration; only the captions do).
            reason = self._rejected(video.channel, transcript.minutes, transcript.words)
            if reason:
                log.info(
                    f"youtube.{reason}",
                    video_id=video.video_id,
                    minutes=transcript.minutes,
                    words=transcript.words,
                )
                counts[reason] += 1
                _record_skipped(self._skip_file, video.video_id, transcript)
                continue

            self.output_dir.mkdir(parents=True, exist_ok=True)
            out_path.write_text(render(video, transcript, fetched), encoding="utf-8")
            per_channel[video.channel.key] = per_channel.get(video.channel.key, 0) + 1
            log.info(
                "youtube.wrote_video",
                file=out_path.name,
                words=transcript.words,
                generated=transcript.generated,
            )
            written.append(out_path)

        prefix = "[dry-run] " if dry_run else ""
        print(
            f"\n{prefix}youtube: {len(videos)} in window, {len(written)} "
            f"{'to fetch' if dry_run else 'written'}, {counts['known']} already captured, "
            f"{counts['over_cap']} over the per-channel cap, "
            f"{counts['no_transcript']} without captions, {counts['too_short']} too short, "
            f"{counts['too_long']} too long, {counts['skipped_before']} rejected on an earlier run, "
            f"{counts['over_budget']} left for the next run (request budget), "
            f"{requests_made} transcript request(s)"
        )
        if blocked:
            print("youtube: stopped early, YouTube blocked transcript requests; run again later")
        return written

    @classmethod
    def _add_args(cls, parser: argparse.ArgumentParser) -> None:
        parser.add_argument(
            "--channels",
            nargs="+",
            default=None,
            metavar="KEY",
            help="Channel keys to fetch, on or off (default: every channel marked 'on')",
        )
        parser.add_argument(
            "--channels-file",
            type=Path,
            default=CHANNELS_FILE,
            help=f"Channel list (default: {CHANNELS_FILE.name} beside this module)",
        )
        parser.add_argument(
            "--list-channels", action="store_true", help="Print the channel list and exit"
        )
        parser.add_argument(
            "--resolve",
            nargs="+",
            default=None,
            metavar="@HANDLE",
            help="Print a channel-list line for each @handle and exit",
        )
        parser.add_argument(
            "--since-days",
            type=int,
            default=DEFAULT_SINCE_DAYS,
            metavar="N",
            help=f"Videos published in the last N days (default: {DEFAULT_SINCE_DAYS}); "
            "the feed only holds a channel's latest 15",
        )
        parser.add_argument(
            "--max-per-channel",
            type=int,
            default=DEFAULT_MAX_PER_CHANNEL,
            metavar="N",
            help=f"Most videos written per channel per run (default: {DEFAULT_MAX_PER_CHANNEL})",
        )
        parser.add_argument(
            "--min-words",
            type=int,
            default=DEFAULT_MIN_WORDS,
            metavar="N",
            help=f"Skip transcripts shorter than N words (default: {DEFAULT_MIN_WORDS})",
        )
        parser.add_argument(
            "--max-minutes",
            type=int,
            default=DEFAULT_MAX_MINUTES,
            metavar="N",
            help="Skip videos longer than N minutes (default: no cap); a channel whose scope "
            "says 'max N min' uses its own N",
        )
        parser.add_argument(
            "--max-requests",
            type=int,
            default=DEFAULT_MAX_REQUESTS,
            metavar="N",
            help="Stop asking for transcripts after N requests this run (default: no limit); "
            "the rest wait for the next run. YouTube blocks an address after a burst",
        )
        parser.add_argument(
            "--skip-file",
            type=Path,
            default=DEFAULT_SKIP_FILE,
            help="Videos rejected for length, re-judged without a request "
            f"(default: {DEFAULT_SKIP_FILE.parent.name}/{DEFAULT_SKIP_FILE.name})",
        )
        parser.add_argument(
            "--output-dir",
            type=Path,
            default=DEFAULT_OUTPUT_DIR,
            help="Output directory (default: raw/youtube/)",
        )

    @classmethod
    def _from_args(cls, args: argparse.Namespace) -> YouTubeScraper:
        if args.resolve:
            with safe_client(timeout=30, headers=HEADERS) as client:
                for handle in args.resolve:
                    found = resolve_handle(handle, client)
                    if found is None:
                        print(f"# {handle}: not found")
                        continue
                    key = re.sub(r"[^a-z0-9]+", "-", handle.lstrip("@").lower()).strip("-")
                    print(f"off | {key} | {found[0]} | {found[1]} | <scope>")
            raise SystemExit(0)

        try:
            channels = load_channels(args.channels_file)
        except (OSError, ValueError) as exc:
            raise SystemExit(f"{args.channels_file}: {exc}") from exc

        if args.list_channels:
            for c in channels:
                print(f"[{'on ' if c.enabled else 'OFF'}] {c.key:18} {c.channel_id}  {c.name}")
                print(f"{'':24} scope: {c.scope}")
            raise SystemExit(0)

        if args.channels:
            requested = set(args.channels)
            unknown = requested - {c.key for c in channels}
            if unknown:
                raise SystemExit(
                    f"Unknown channel key(s): {', '.join(sorted(unknown))}. See --list-channels."
                )
            # Naming a channel is the explicit opt-in, so an 'off' line can be tried by hand.
            channels = [
                Channel(c.key, c.channel_id, c.name, c.scope, enabled=True)
                for c in channels
                if c.key in requested
            ]

        return cls(
            channels=channels,
            since_days=args.since_days,
            max_per_channel=args.max_per_channel,
            min_words=args.min_words,
            output_dir=args.output_dir,
            max_minutes=args.max_minutes,
            max_requests=args.max_requests,
            skip_file=args.skip_file,
        )


def main(argv: list[str] | None = None) -> None:
    YouTubeScraper.cli(
        description="Fetch new videos from subscribed channels, with transcripts → raw/youtube/",
        argv=argv,
    )


if __name__ == "__main__":
    main()
