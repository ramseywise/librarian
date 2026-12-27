from __future__ import annotations

from pathlib import Path

import pytest


def _write_page(
    directory: Path,
    domain: str,
    stem: str,
    title: str,
    tags: list[str],
    summary: str,
    body: str = "",
) -> None:
    d = directory / domain
    d.mkdir(parents=True, exist_ok=True)
    tag_str = ", ".join(tags)
    lines = [
        "---",
        f"title: {title}",
        f"tags: [{tag_str}]",
        f"summary: {summary}",
        "updated: 2026-07-23",
        "sources: []",
        "---",
        "",
        f"# {title}",
        "",
        body,
    ]
    (d / f"{stem}.md").write_text("\n".join(lines) + "\n")


@pytest.fixture()
def mock_wiki(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    _write_page(
        tmp_path,
        "rag",
        "semantic-cache",
        "Semantic Cache",
        ["rag", "pattern"],
        "Cache embeddings for faster retrieval",
        "Uses [[Vector Databases]] for storage.\n\n## See Also\n- [[Vector Databases]] — extends",
    )
    _write_page(
        tmp_path,
        "rag",
        "vector-databases",
        "Vector Databases",
        ["rag", "concept"],
        "Stores and queries dense vectors",
        "## See Also\n- [[Semantic Cache]] — prerequisite-for",
    )
    _write_page(
        tmp_path,
        "infra",
        "observability",
        "Observability",
        ["infra", "rag", "concept"],
        "Monitor agent systems in production",
    )

    import librarian.wiki.parser as wp

    monkeypatch.setattr(wp, "WIKI_DIR", tmp_path)
    return tmp_path


@pytest.mark.unit
def test_parse_wiki_returns_nodes_and_edges(mock_wiki: Path) -> None:
    from librarian.wiki.parser import parse_wiki

    result = parse_wiki()
    assert "nodes" in result
    assert "edges" in result
    assert len(result["nodes"]) > 0


@pytest.mark.unit
def test_all_nodes_have_required_fields(mock_wiki: Path) -> None:
    from librarian.wiki.parser import parse_wiki

    result = parse_wiki()
    for node in result["nodes"]:
        assert "id" in node
        assert "type" in node
        assert "data" in node
        data = node["data"]
        assert "title" in data
        assert "tags" in data
        assert "domain" in data
        assert "typeTag" in data
        assert "summary" in data


@pytest.mark.unit
def test_no_self_referencing_edges(mock_wiki: Path) -> None:
    from librarian.wiki.parser import parse_wiki

    result = parse_wiki()
    for edge in result["edges"]:
        assert edge["source"] != edge["target"]


@pytest.mark.unit
def test_all_edge_targets_exist(mock_wiki: Path) -> None:
    from librarian.wiki.parser import parse_wiki

    result = parse_wiki()
    node_ids = {n["id"] for n in result["nodes"]}
    for edge in result["edges"]:
        assert edge["source"] in node_ids, f"missing source: {edge['source']}"
        assert edge["target"] in node_ids, f"missing target: {edge['target']}"


@pytest.mark.unit
def test_no_yaml_parse_errors(mock_wiki: Path) -> None:
    """Every wiki file must have valid YAML frontmatter."""
    import frontmatter

    errors = []
    for md_file in mock_wiki.rglob("*.md"):
        if md_file.name.startswith("_"):
            continue
        try:
            frontmatter.load(md_file)
        except Exception as e:
            errors.append(f"{md_file.name}: {e}")

    assert not errors, "YAML errors in wiki files:\n" + "\n".join(errors)


@pytest.mark.unit
def test_wikilink_edges_extracted(mock_wiki: Path) -> None:
    from librarian.wiki.parser import parse_wiki

    result = parse_wiki()
    wikilink_edges = [e for e in result["edges"] if e["data"].get("edgeType") == "wikilink"]
    assert len(wikilink_edges) >= 1


@pytest.mark.unit
def test_typed_relationship_extracted(mock_wiki: Path) -> None:
    from librarian.wiki.parser import parse_wiki

    result = parse_wiki()
    typed = [e for e in result["edges"] if e["data"].get("relationship")]
    assert len(typed) >= 1
    assert typed[0]["data"]["relationship"] in {"extends", "prerequisite-for"}


@pytest.mark.unit
def test_payload_has_no_tag_shared_edges_and_lists_domains(mock_wiki: Path) -> None:
    """Contract 1 (D3): the payload carries wikilink edges only, plus a sorted domain list.

    Tag-shared edges were ~42k pairs / ~10 MB per graph_update; the UI now derives them.
    """
    from librarian.wiki.parser import parse_wiki

    result = parse_wiki()
    assert {e["data"]["edgeType"] for e in result["edges"]} == {"wikilink"}
    assert result["domains"] == ["infra", "rag"]
    assert result["areas"] == [
        {"id": "generative-ai", "title": "Generative AI", "domains": ["rag"]},
        {"id": "ai-engineering", "title": "AI Engineering", "domains": ["infra"]},
    ]


@pytest.mark.unit
def test_cross_domain_tag_shared_edges(mock_wiki: Path) -> None:
    from librarian.wiki.parser import parse_wiki, tag_shared_edges

    result = parse_wiki()
    tag_shared = tag_shared_edges(result["nodes"], result["domains"])
    assert {e["id"] for e in tag_shared} == {
        "ts:observability->semantic-cache",
        "ts:observability->vector-databases",
    }, "observability shares 'rag' with the rag pages across directories; rag↔rag is skipped"
    assert all(e["data"]["sharedTags"] == ["rag"] for e in tag_shared)


def _node(nid: str, directory: str, tags: list[str]) -> dict:
    return {"id": nid, "data": {"domain": [directory], "tags": tags}}


@pytest.mark.unit
def test_tag_shared_rule_matches_frontend_tag_edges() -> None:
    """Same cases as app/src/utils/__tests__/tagEdges.test.ts — the Python rule
    (used by /api/graph?edges=all) and the client-side one must stay identical."""
    from librarian.wiki.parser import tag_shared_edges

    domains = ["rag", "eval", "memory"]
    assert tag_shared_edges(
        [_node("a", "rag", ["rag", "pattern"]), _node("b", "eval", ["rag"])], domains
    ) == [
        {
            "id": "ts:a->b",
            "source": "a",
            "target": "b",
            "data": {"edgeType": "tag-shared", "sharedTags": ["rag"]},
        }
    ]
    assert tag_shared_edges([_node("a", "rag", ["rag"]), _node("b", "rag", ["rag"])], domains) == []
    assert (
        tag_shared_edges([_node("a", "rag", ["pattern"]), _node("b", "eval", ["pattern"])], domains)
        == []
    )
    edges = tag_shared_edges(
        [_node("z", "rag", ["rag", "memory"]), _node("a", "eval", ["memory", "rag"])], domains
    )
    assert len(edges) == 1
    assert edges[0]["id"] == "ts:a->z"
    assert edges[0]["data"]["sharedTags"] == ["memory", "rag"]


@pytest.mark.unit
def test_private_pages_are_excluded_from_graph(mock_wiki: Path) -> None:
    """Decision D1, reversed 2026-11-02 (.claude/docs/plans/2026-10-30-frontend-audit-fixes.md):
    data/wiki/private/ pages never reach the graph UI — not as nodes, not as wikilink
    sources, not as a domain. Change this test only together with a recorded decision."""
    from librarian.wiki.parser import parse_wiki, public_page_ids

    _write_page(
        mock_wiki,
        "private",
        "client-notes",
        "Client Notes",
        ["projects", "project"],
        "S",
        body="See [[Semantic Cache]].",
    )
    result = parse_wiki()
    ids = {n["id"] for n in result["nodes"]}
    assert "client-notes" not in ids
    assert "semantic-cache" in ids
    assert all("client-notes" not in (e["source"], e["target"]) for e in result["edges"])
    assert "private" not in result["domains"]
    assert "client-notes" not in public_page_ids()


@pytest.mark.unit
def test_api_graph_edges_all_adds_tag_shared(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GET /api/graph defaults to the slim payload; ?edges=all restores tag-shared edges."""
    from fastapi.testclient import TestClient

    import librarian.api.main as main_module
    import librarian.wiki.parser as app_wp

    _write_page(tmp_path, "rag", "a-page", "A Page", ["rag", "concept"], "S", "[[B Page]]")
    _write_page(tmp_path, "eval", "b-page", "B Page", ["eval", "rag", "concept"], "S")
    monkeypatch.setattr(app_wp, "WIKI_DIR", tmp_path)
    client = TestClient(main_module.app)  # no `with`: lifespan (warmups, watcher) not run

    slim = client.get("/api/graph").json()
    assert [e["id"] for e in slim["edges"]] == ["wl:a-page->b-page"]
    assert slim["domains"] == ["eval", "rag"]
    assert [a["id"] for a in slim["areas"]] == ["generative-ai"]
    atlas = client.get("/api/graph/atlas").json()
    assert atlas["areas"] == slim["areas"]
    full = client.get("/api/graph", params={"edges": "all"}).json()
    assert {e["id"] for e in full["edges"]} == {"wl:a-page->b-page", "ts:a-page->b-page"}
    assert client.get("/api/graph", params={"edges": "bogus"}).status_code == 422


@pytest.mark.unit
def test_api_graph_atlas_is_the_graph_without_bodies(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GET /api/graph/atlas: same pages and links as /api/graph, links as index pairs,
    no summaries, and still no private page."""
    from fastapi.testclient import TestClient

    import librarian.api.main as main_module
    import librarian.wiki.parser as app_wp

    _write_page(
        tmp_path,
        "rag",
        "a-page",
        "A Page",
        ["rag", "concept"],
        "S",
        "[[B Page]]\n\n## See Also\n- [[B Page]] — extends",
    )
    _write_page(tmp_path, "eval", "b-page", "B Page", ["eval", "concept"], "S", "[[A Page]]")
    _write_page(
        tmp_path, "private", "client-notes", "Client Notes", ["infra", "concept"], "S", "[[A Page]]"
    )
    monkeypatch.setattr(app_wp, "WIKI_DIR", tmp_path)
    monkeypatch.setattr(app_wp, "_parsed", None)
    client = TestClient(main_module.app)

    atlas = client.get("/api/graph/atlas").json()
    ids = [n["id"] for n in atlas["nodes"]]
    assert sorted(ids) == ["a-page", "b-page"]
    assert all("summary" not in n for n in atlas["nodes"])
    a, b = ids.index("a-page"), ids.index("b-page")
    assert sorted(atlas["links"]) == sorted([[a, b, "extends"], [b, a]])
    assert atlas["domains"] == ["eval", "rag"]
    assert atlas["nodes"][a]["domain"] == "rag"


def test_parse_wiki_reuses_the_parse_until_a_page_changes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from librarian.wiki import parser as wiki_parser

    monkeypatch.setattr(wiki_parser, "WIKI_DIR", tmp_path)
    monkeypatch.setattr(wiki_parser, "_parsed", None)
    _write_page(tmp_path, "rag", "chunking", "Chunking", ["rag", "concept"], "One")
    calls = []
    real = wiki_parser.parse_wiki_uncached
    monkeypatch.setattr(wiki_parser, "parse_wiki_uncached", lambda: calls.append(1) or real())

    first = wiki_parser.parse_wiki()
    first["edges"] = []  # a caller swapping edges must not reach the next caller's copy
    wiki_parser.parse_wiki()
    assert len(calls) == 1

    _write_page(tmp_path, "rag", "chunking", "Chunking", ["rag", "concept"], "Longer summary")
    assert wiki_parser.parse_wiki()["nodes"][0]["data"]["summary"] == "Longer summary"
    assert len(calls) == 2


@pytest.mark.unit
def test_invalid_frontmatter_skips_that_page_only(mock_wiki: Path) -> None:
    import librarian.wiki.parser as wp

    before = wp.parse_wiki()
    (mock_wiki / "rag" / "broken.md").write_text("---\nsummary: Gate: run evals\n---\n[[x]]\n")
    after = wp.parse_wiki()
    assert {n["id"] for n in after["nodes"]} == {n["id"] for n in before["nodes"]}
    assert after["edges"] == before["edges"]


def test_tombstones_are_not_public(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A retired page stays on disk for inbound links but is gone from every graph surface."""
    import librarian.wiki.parser as wp

    wiki = tmp_path / "wiki"
    (wiki / "rag").mkdir(parents=True)
    (wiki / "rag" / "live.md").write_text(
        "---\ntitle: Live\ntags: [rag, concept]\n---\nSee [[Old]].\n"
    )
    (wiki / "rag" / "old.md").write_text(
        "---\ntitle: Old\ntags: [rag, tombstone]\n---\nRetired. See [[Live]] — supersedes.\n"
    )
    monkeypatch.setattr(wp, "WIKI_DIR", wiki)
    monkeypatch.setattr(wp, "_parsed", None)

    graph = wp.parse_wiki()

    assert [n["id"] for n in graph["nodes"]] == ["live"]
    assert graph["edges"] == []
    assert wp.public_page_ids() == {"live"}
    assert wp.public_page_domains() == {"live": "rag"}


WIKI_PAYLOAD_FIXTURE = (
    Path(__file__).parents[2] / "app/src/utils/__tests__/fixtures/wiki-payload.json"
)


@pytest.mark.unit
def test_parse_wiki_matches_the_fixture_the_client_schema_parses(mock_wiki: Path) -> None:
    """The frontend's strict node-data schema parses this file (graphPayload.test.ts), so a
    renamed or added key in parser.py fails here until the fixture and the schema follow.
    Regenerate with UPDATE_WIKI_FIXTURE=1."""
    import json
    import os

    from librarian.wiki.parser import parse_wiki

    result = parse_wiki()
    result["nodes"] = sorted(result["nodes"], key=lambda n: n["id"])
    result["edges"] = sorted(result["edges"], key=lambda e: e["id"])
    text = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if os.environ.get("UPDATE_WIKI_FIXTURE"):
        WIKI_PAYLOAD_FIXTURE.parent.mkdir(parents=True, exist_ok=True)
        WIKI_PAYLOAD_FIXTURE.write_text(text)
    assert json.loads(WIKI_PAYLOAD_FIXTURE.read_text()) == json.loads(text)
