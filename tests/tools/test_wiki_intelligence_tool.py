from __future__ import annotations

import json
from pathlib import Path

from tools import wiki_intelligence_tool as wit


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def make_wiki(tmp_path: Path) -> Path:
    wiki = tmp_path / "wiki"
    write(wiki / "index.md", "# Wiki Index\n")
    write(
        wiki / "clients/current/acme/acme.md",
        """---
title: Acme Corp
created: 2026-01-01
updated: 2026-05-16
type: advisory
tags: [advisory, it-services]
sources: []
confidence: medium
client_slug: acme
client_status: current
priority: high
relationship_stage: active
relationship_health: medium
last_interaction: 2026-05-15
next_action: Send AI productivity diagnostic scope to Jane Smith
---
# Acme Corp

## One-line account read
Acme is exploring automation-led cost-out and utilisation improvement across managed services.

## Account status
The account has margin pressure and wants a productivity diagnostic.
""",
    )
    write(
        wiki / "clients/current/acme/stakeholder-map.md",
        """# Stakeholder map

### Jane Smith
Role: CFO
Relationship status: warm
Next move: Send diagnostic scope.
""",
    )
    write(
        wiki / "clients/current/acme/open-opportunities.md",
        """# Open opportunities

## Productivity diagnostic
Status: warm discussion
Client side: Jane Smith
Next best action: Send scope.
""",
    )
    write(
        wiki / "clients/current/acme/meeting-log.md",
        "# Meeting log\n\n## 2026-05-15 — CFO call\n\nPurpose: Discuss cost-out and margin pressure.\nActions: Send scope.\n",
    )
    write(wiki / "clients/current/acme/priorities.md", "# Priorities\nMargin improvement and AI productivity.\n")
    write(
        wiki / "concepts/ai-productivity.md",
        """---
title: AI Productivity
created: 2026-01-01
updated: 2026-05-16
type: concept
tags: [ai-infrastructure]
sources: []
confidence: medium
---
# AI Productivity

AI productivity programmes often start as cost-out but become operating-model change.
""",
    )
    return wiki


def configure(monkeypatch, wiki: Path) -> None:
    monkeypatch.setenv("WIKI_PATH", str(wiki))
    monkeypatch.setenv("HERMES_WIKI_SCRIPTS_DIR", "/Users/aakashgandhi/.hermes/scripts")


def test_check_requirements_with_configured_wiki(tmp_path, monkeypatch):
    wiki = make_wiki(tmp_path)
    configure(monkeypatch, wiki)

    assert wit.check_wiki_intelligence_requirements() is True


def test_wiki_refresh_builds_index_chunks_and_smoke_tests(tmp_path, monkeypatch):
    wiki = make_wiki(tmp_path)
    configure(monkeypatch, wiki)

    payload = json.loads(wit.wiki_refresh(rebuild_chunks=True, run_smoke_tests=True))

    assert payload["success"] is True
    assert Path(payload["refresh"]["db"]).exists()
    assert payload["refresh"]["retrieval_chunks"] > 0
    assert payload["smoke_passed"] is False
    assert payload["smoke_tests"]
    assert any(item["passed"] for item in payload["smoke_tests"])


def test_wiki_ask_returns_source_backed_markdown_and_metadata(tmp_path, monkeypatch):
    wiki = make_wiki(tmp_path)
    configure(monkeypatch, wiki)

    payload = json.loads(wit.wiki_ask("what am I hearing about AI productivity and margin pressure", refresh=True))

    assert payload["success"] is True
    assert payload["confidence"] in {"low", "medium", "high"}
    assert payload["source_count"] > 0
    assert "## Synthesis answer" in payload["answer_markdown"]
    assert "Bottom line" in payload["answer_markdown"]
    assert "clients/current/acme" in payload["answer_markdown"]


def test_wiki_examples_writes_markdown_report(tmp_path, monkeypatch):
    wiki = make_wiki(tmp_path)
    configure(monkeypatch, wiki)

    payload = json.loads(
        wit.wiki_examples(
            queries=["who should I follow up with at Acme?", "what themes connect automation and margins?"],
            refresh=True,
        )
    )

    report = Path(payload["examples_path"])
    assert payload["success"] is True
    assert payload["query_count"] == 2
    assert report.exists()
    text = report.read_text(encoding="utf-8")
    assert "Wiki preflight synthesis examples" in text
    assert "who should I follow up" in text
    assert "Sources used" in text


def test_wiki_orphan_transcripts_builds_triage_queue(tmp_path, monkeypatch):
    wiki = make_wiki(tmp_path)
    write(
        wiki / "raw/clients/_unassigned/transcripts/2026-05-15-novigi-vdd.md",
        """---
source_url: gmail:xyz
ingested: 2026-05-15
title: Novigi VDD banker brief
client: _unassigned
date: 2026-05-15
source: otter.ai transcript via Gmail
confidentiality: private
processed: true
---

# Novigi VDD banker brief

Aakash Gandhi 00:00
We discussed a VDD process for Novigi, a buyer question, proposal scope, and a follow-up.
""",
    )
    configure(monkeypatch, wiki)

    payload = json.loads(wit.wiki_orphan_transcripts())

    assert payload["success"] is True
    assert payload["orphan_count"] == 1
    assert Path(payload["markdown"]).exists()
    item = payload["items"][0]
    assert item["asset_guess"] == "Novigi"
    assert item["sales_coach_required"] is True
    assert any("stakeholders" in q for q in item["questions_for_aakash"])
