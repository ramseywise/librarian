---
title: Web crawler
summary: 'Crawl a fake in-memory website with URL normalisation and dedupe, a same-host limit, worker threads and per-host politeness.'
order: 236
kind: drill
section: Coding / Implementation
track: coding
topic: implementation
difficulty: hard
timebox_min: 40
wiki:
- implementation
source: original
---

## Prompt

You crawl a fake website that lives in a dict, so there is no network. A fetch function stands in for HTTP:
`fetch(url)` returns the list of link strings on that page, exactly as written in the page, or `None` if the page does
not exist. Build the crawler in four levels. Each level keeps the earlier ones working.

**Level 1: `normalise(url)`.** Two spellings of one page must give one string. Lower-case the scheme and host. Drop
the fragment (`#...`). Drop the port when it is the default for the scheme (80 for `http`, 443 for `https`) and keep
any other port. An empty path becomes `/`. A path that is not just `/` loses one trailing `/`. Keep the query string.

**Level 2: `crawl(fetch, start, same_host=False)`.** Visit pages breadth first from `start` and return the normalised
URLs of the pages that exist, in the order they were fetched. Each page is fetched at most once, so a cycle ends.

- Resolve each link against the URL of the page it came from, then normalise it. For example `docs/` on
  `http://a.test/` and `/docs` on any page of that host are the same page.
- Follow only `http` and `https` links. Ignore `mailto:`, `javascript:` and the like.
- A page that returns `None` is not in the result, and it is not fetched again.
- With `same_host=True`, never fetch a URL whose host (and port) differs from the start URL's.

**Level 3: `crawl_threads(fetch, start, workers)`.** The same crawl with `workers` threads, as `fetch` is slow in real
life. Return the sorted list of normalised URLs of the existing pages. Every URL is still fetched exactly once, even
when two workers find it at the same moment. The function returns when no page is left to fetch and no worker is busy.
The fetches must really run at the same time: a test makes four pages wait for each other.

**Level 4: `polite_crawl(fetch, start, min_gap, clock, sleep)`.** A server must not be hit too often. The same host
may be fetched again only when `clock()` is at least `min_gap` after its previous fetch. `clock()` returns the time as
an integer and `sleep(seconds)` makes it later. Fetching itself takes no time. Do this in one thread, and use these
rules:

1. URLs wait in a queue in the order they were first found (as in level 2).
2. At each step, take the first URL in the queue whose host is allowed now. A host never fetched before is allowed.
3. If no queued URL is allowed, call `sleep` for exactly the time until the first host becomes allowed, and try again.
4. Return the log `[(time, url), ...]` of every fetch, including pages that returned `None`.

The queue can hold tens of thousands of URLs that are all waiting for one slow host. Do not rescan it for every fetch.

Example:

```
site = {
    "http://a.test/": ["/about", "docs/", "http://B.test:80/x#top", "mailto:me@a.test"],
    "http://a.test/about": ["/", "/docs#intro", "../about?x=1"],
    "http://a.test/docs": ["/about"],
    "http://b.test/x": [],
}
crawl(site.get, "http://a.test/")
# ["http://a.test/", "http://a.test/about", "http://a.test/docs", "http://b.test/x"]
# "http://a.test/about?x=1" was found and fetched, but fetch returned None, so it is not in the result.
crawl(site.get, "http://a.test/", same_host=True)   # the same without the b.test page
```

## Starter

```python
from typing import Callable, Optional

Fetch = Callable[[str], Optional[list[str]]]


def normalise(url: str) -> str:
    raise NotImplementedError


def crawl(fetch: Fetch, start: str, same_host: bool = False) -> list[str]:
    raise NotImplementedError


def crawl_threads(fetch: Fetch, start: str, workers: int) -> list[str]:
    raise NotImplementedError


def polite_crawl(
    fetch: Fetch,
    start: str,
    min_gap: int,
    clock: Callable[[], int],
    sleep: Callable[[int], None],
) -> list[tuple[int, str]]:
    raise NotImplementedError
```

## Tests

Put your functions above this block in a file and run it. Every assertion must pass.

```python
import random
import threading
import time
from collections import Counter
from urllib.parse import urljoin

# level 1: normalise
assert normalise("HTTP://Example.COM:80/a/b/#frag") == "http://example.com/a/b"
assert normalise("https://example.com:443") == "https://example.com/"
assert normalise("https://example.com:8443/x/?q=1&r=2#z") == "https://example.com:8443/x?q=1&r=2"
assert normalise("http://example.com:443/") == "http://example.com:443/"  # 443 is not the default for http
assert normalise("http://a.test/") == "http://a.test/"
assert normalise("http://a.test/a%20b") == "http://a.test/a%20b"
assert normalise(normalise("HTTP://A.test:80/x/#y")) == normalise("HTTP://A.test:80/x/#y")

# level 2: the example from the prompt
site = {
    "http://a.test/": ["/about", "docs/", "http://B.test:80/x#top", "mailto:me@a.test"],
    "http://a.test/about": ["/", "/docs#intro", "../about?x=1"],
    "http://a.test/docs": ["/about"],
    "http://b.test/x": [],
}
calls: list[str] = []


def fetch_site(url: str):
    calls.append(url)
    return site.get(url)


want = ["http://a.test/", "http://a.test/about", "http://a.test/docs", "http://b.test/x"]
assert crawl(fetch_site, "http://a.test/") == want
assert len(calls) == len(set(calls)) == 5  # the missing page was fetched once
assert "http://a.test/about?x=1" in calls
assert crawl(site.get, "HTTP://A.TEST:80", same_host=True) == want[:3]
assert crawl(site.get, "http://nowhere.test/") == []
# a cycle ends
assert crawl({"http://c.test/": ["/"]}.get, "http://c.test/") == ["http://c.test/"]

# level 3: workers
counts: Counter = Counter()
count_lock = threading.Lock()


def fetch_counted(url: str):
    with count_lock:
        counts[url] += 1
    return site.get(url)


assert crawl_threads(fetch_counted, "http://a.test/", 3) == sorted(want)
assert set(counts.values()) == {1} and len(counts) == 5

barrier = threading.Barrier(4, timeout=2)
broken: list[str] = []


def fetch_sync(url: str):
    if url.startswith("http://sync.test/p"):
        try:
            barrier.wait()  # releases only when four fetches are running at once
        except threading.BrokenBarrierError:
            broken.append(url)
        return []
    time.sleep(0.05)  # a slow start page: a worker that quits on an empty queue is gone before the links appear
    return [f"/p{i}" for i in range(4)] + ["/p0#again", "http://SYNC.test/p1/"]


want_sync = ["http://sync.test/"] + [f"http://sync.test/p{i}" for i in range(4)]
assert crawl_threads(fetch_sync, "http://sync.test/", 4) == sorted(want_sync)
assert not broken


def random_site(rng: random.Random) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    canon = [f"http://{h}.test{p}" for h in "abc" for p in ("/", "/x", "/y", "/z")]
    messy: dict[str, list[str]] = {}
    clean: dict[str, list[str]] = {}
    for url in canon:
        if rng.random() < 0.2 and url != canon[0]:
            continue  # a missing page
        targets = [rng.choice(canon) for _ in range(rng.randint(0, 5))]
        clean[url] = targets
        links = []
        for target in targets:
            host = target.split("/")[2]
            form = rng.choice([target, target + "#f", target.replace(host, host.upper() + ":80")])
            if not target.endswith("/") and rng.random() < 0.3:
                form += "/"
            links.append(form)
            if rng.random() < 0.2:
                links.append("mailto:nobody@" + host)
        messy[url] = links
    return messy, clean


def reference(graph: dict[str, list[str]], start: str, same_host: bool) -> list[str]:
    order, seen, found = [start], {start}, []
    for url in order:  # appending while iterating is the queue
        if url not in graph:
            continue
        found.append(url)
        for nxt in graph[url]:
            if nxt not in seen and (not same_host or nxt.split("/")[2] == start.split("/")[2]):
                seen.add(nxt)
                order.append(nxt)
    return found


rng = random.Random(5)
for _ in range(60):
    messy, clean = random_site(rng)
    start = "http://a.test/"
    for same in (False, True):
        assert crawl(messy.get, start, same_host=same) == reference(clean, start, same), (messy, same)
    seen_calls: Counter = Counter()

    def fetch_random(url: str, messy=messy, seen_calls=seen_calls):
        with count_lock:
            seen_calls[url] += 1
        return messy.get(url)

    assert crawl_threads(fetch_random, start, 4) == sorted(reference(clean, start, False))
    assert set(seen_calls.values()) == {1}

# level 4: the worked example. a.test links to two of its own pages and to b.test.
pages = {
    "http://a.test/": ["/1", "/2", "http://b.test/1"],
    "http://a.test/1": [],
    "http://a.test/2": [],
    "http://b.test/1": ["/2"],
    "http://b.test/2": [],
}


class Fake:
    def __init__(self) -> None:
        self.t = 0

    def clock(self) -> int:
        return self.t

    def sleep(self, seconds: int) -> None:
        assert seconds > 0
        self.t += seconds


f = Fake()
log = polite_crawl(pages.get, "http://a.test/", 3, f.clock, f.sleep)
assert log == [
    (0, "http://a.test/"),
    (0, "http://b.test/1"),
    (3, "http://a.test/1"),
    (3, "http://b.test/2"),
    (6, "http://a.test/2"),
]
f = Fake()
assert polite_crawl(pages.get, "http://a.test/", 0, f.clock, f.sleep) == [
    (0, u) for u in ("http://a.test/", "http://a.test/1", "http://a.test/2", "http://b.test/1", "http://b.test/2")
]
f = Fake()
f.t = 100
assert polite_crawl({}.get, "http://z.test/", 5, f.clock, f.sleep) == [(100, "http://z.test/")]  # a missing page


def slow_polite(fetch, start, min_gap, clock, sleep):
    """The rules read literally: scan the whole queue for every fetch."""
    queue, seen, last, log = [normalise(start)], {normalise(start)}, {}, []

    def host(u: str) -> str:
        return u.split("/")[2]

    while queue:
        now = clock()
        ok = [u for u in queue if host(u) not in last or now >= last[host(u)] + min_gap]
        if not ok:
            sleep(min(last[host(u)] + min_gap for u in queue) - now)
            continue
        url = ok[0]
        queue.remove(url)
        last[host(url)] = now
        log.append((now, url))
        for link in fetch(url) or []:
            nxt = normalise(urljoin(url, link))
            if nxt.startswith("http") and nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return log


rng = random.Random(9)
for _ in range(120):
    messy, _ = random_site(rng)
    gap = rng.randint(0, 4)
    f1, f2 = Fake(), Fake()
    assert polite_crawl(messy.get, "http://a.test/", gap, f1.clock, f1.sleep) == slow_polite(
        messy.get, "http://a.test/", gap, f2.clock, f2.sleep
    )

# 30,000 pages that all link forward: a list used as the seen set would need hundreds of millions of comparisons
N = 30_000
chain = {f"http://big.test/p{i}": [f"p{(i + 1) % N}", f"/p{(i + 2) % N}#x", f"http://BIG.test:80/p{(i + 7) % N}"]
         for i in range(N)}
found = crawl(chain.get, "http://big.test/p0")
assert len(found) == N and found[0] == "http://big.test/p0"

# 20,000 pages of one slow host queued ahead of 20,000 pages on ten fast hosts
hub = ["http://slow.test/p%d" % i for i in range(20_000)]
hub += [f"http://f{h}.test/p{i}" for i in range(2000) for h in range(10)]
big = {"http://hub.test/": hub}
f = Fake()
log = polite_crawl(big.get, "http://hub.test/", 5, f.clock, f.sleep)
assert len(log) == 40_001 and log[0] == (0, "http://hub.test/")
assert log[-1] == (99_995, "http://slow.test/p19999")
last_seen: dict[str, int] = {}
for when, url in log:
    host = url.split("/")[2]
    assert host not in last_seen or when >= last_seen[host] + 5
    last_seen[host] = when
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Write one helper that turns a page URL and its raw links into normalised `http` and `https` URLs, and use it in all
three crawlers. Resolve with `urllib.parse.urljoin` first, then normalise. Always mark a URL as seen when you find it,
not when you fetch it.

</details>

<details><summary>Hint 2</summary>

For threads, use a `queue.Queue` of URLs and a lock around the seen set. Keep a counter of URLs found but not
finished. When a worker finishes a page, it lowers the counter under the lock. When the counter reaches 0, put one
stop marker per worker on the queue. Why is checking `queue.empty()` not enough?

</details>

<details><summary>Hint 3</summary>

For politeness, keep one deque of URLs per host. Keep two heaps of hosts: those allowed now, ordered by the discovery
number of their first waiting URL, and those still waiting, ordered by the time they become allowed. Each step moves
due hosts from the second heap to the first, then takes the best host from the first. If the first heap is empty,
sleep until the top of the second.

</details>

## Solution

<details><summary>Solution: one link helper, a queue with a counter, and two heaps of hosts</summary>

`normalise` rebuilds the URL from lower-cased parts. A shared helper resolves and filters links for all three
crawlers, so they agree on what a page is. The sequential crawl is a plain breadth-first search with a seen set. The
threaded crawl counts pages that are found but not finished, because an empty queue only means no work is waiting,
while a worker may still be about to add some. The polite crawl keeps one deque per host. A host is either ready, in a
heap ordered by the discovery number of its oldest waiting URL, or waiting, in a heap ordered by the time it may be
used again. The first ready host is exactly the host of the first allowed URL in the queue.

```python
import heapq
import queue
import threading
from collections import deque
from typing import Callable, Optional
from urllib.parse import urljoin, urlsplit, urlunsplit

Fetch = Callable[[str], Optional[list[str]]]
DEFAULT_PORTS = {"http": 80, "https": 443}


def normalise(url: str) -> str:
    parts = urlsplit(url)
    scheme = parts.scheme.lower()
    netloc = parts.hostname or ""
    if parts.port is not None and DEFAULT_PORTS.get(scheme) != parts.port:
        netloc = f"{netloc}:{parts.port}"
    path = parts.path or "/"
    if len(path) > 1 and path.endswith("/"):
        path = path[:-1]
    return urlunsplit((scheme, netloc, path, parts.query, ""))


def _crawlable(page_url: str, links: list[str]) -> list[str]:
    found = []
    for link in links:
        url = normalise(urljoin(page_url, link))
        if url.startswith(("http://", "https://")):
            found.append(url)
    return found


def _host(url: str) -> str:
    return urlsplit(url).netloc


def crawl(fetch: Fetch, start: str, same_host: bool = False) -> list[str]:
    start = normalise(start)
    host = _host(start)
    seen = {start}
    todo = deque([start])
    found = []
    while todo:
        url = todo.popleft()
        links = fetch(url)
        if links is None:
            continue
        found.append(url)
        for nxt in _crawlable(url, links):
            if nxt not in seen and (not same_host or _host(nxt) == host):
                seen.add(nxt)
                todo.append(nxt)
    return found


def crawl_threads(fetch: Fetch, start: str, workers: int) -> list[str]:
    start = normalise(start)
    jobs: queue.Queue[Optional[str]] = queue.Queue()
    lock = threading.Lock()
    seen = {start}
    found: list[str] = []
    unfinished = 1
    jobs.put(start)

    def work() -> None:
        nonlocal unfinished
        while True:
            url = jobs.get()
            if url is None:
                return
            links = fetch(url)
            with lock:
                if links is not None:
                    found.append(url)
                    for nxt in _crawlable(url, links):
                        if nxt not in seen:
                            seen.add(nxt)
                            unfinished += 1
                            jobs.put(nxt)
                unfinished -= 1
                finished = unfinished == 0
            if finished:
                for _ in range(workers):
                    jobs.put(None)

    threads = [threading.Thread(target=work, daemon=True) for _ in range(workers)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return sorted(found)


def polite_crawl(
    fetch: Fetch,
    start: str,
    min_gap: int,
    clock: Callable[[], int],
    sleep: Callable[[int], None],
) -> list[tuple[int, str]]:
    start = normalise(start)
    seen = {start}
    queues: dict[str, deque[tuple[int, str]]] = {}
    allowed_at: dict[str, int] = {}
    ready: list[tuple[int, str]] = []  # (discovery number of the host's oldest URL, host)
    waiting: list[tuple[int, str]] = []  # (time the host is allowed again, host)
    numbers = 0
    log: list[tuple[int, str]] = []

    def schedule(host: str, now: int) -> None:
        if allowed_at.get(host, now) <= now:
            heapq.heappush(ready, (queues[host][0][0], host))
        else:
            heapq.heappush(waiting, (allowed_at[host], host))

    def enqueue(url: str, now: int) -> None:
        nonlocal numbers
        host = _host(url)
        pending = queues.setdefault(host, deque())
        pending.append((numbers, url))
        numbers += 1
        if len(pending) == 1:
            schedule(host, now)

    enqueue(start, clock())
    while ready or waiting:
        now = clock()
        while waiting and waiting[0][0] <= now:
            _, host = heapq.heappop(waiting)
            heapq.heappush(ready, (queues[host][0][0], host))
        if not ready:
            sleep(waiting[0][0] - now)
            continue
        _, host = heapq.heappop(ready)
        _, url = queues[host].popleft()
        allowed_at[host] = now + min_gap
        log.append((now, url))
        if queues[host]:
            schedule(host, now)
        for nxt in _crawlable(url, fetch(url) or []):
            if nxt not in seen:
                seen.add(nxt)
                enqueue(nxt, now)
    return log
```

**Complexity**: `crawl` is O(pages + links). `crawl_threads` has the same total work, shared by the workers. The
polite crawl is O((pages + links) log hosts). The number of `sleep` calls is at most the number of fetches.

</details>

## Notes

- **Common slip**: marking a URL as seen when it is fetched, not when it is found. A page linked from two pages in the
  queue is then fetched twice. The first `crawl` check catches it, and so does the call-count check.
- **Another slip**: ending the threaded crawl when the queue looks empty. A worker that is still fetching may add
  more. The four-worker barrier test catches it: the other workers leave while the first page is still being fetched.
  The random comparison does not, because its fetches finish at once. The counter is the real fix.
- **Another slip**: normalising the port with a plain string match. `http://example.com:443/` keeps its port, and the
  level 1 check for it catches the shortcut of dropping both 80 and 443 everywhere.
- **Follow-up**: how would you honour a different `min_gap` per host, as a robots file would ask? Only `allowed_at`
  changes, and the heaps stay the same.
