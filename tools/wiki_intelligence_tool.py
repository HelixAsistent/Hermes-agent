"""Aakash-style local wiki intelligence tools.

These tools expose a local Markdown-canonical intelligence layer to Hermes:
structured SQLite index, hybrid retrieval and deterministic synthesis answers.
The implementation is deliberately local-first. It shells no external APIs and
uses the user's wiki files as source of truth.
"""

from __future__ import annotations

import json
import os
import sqlite3
import sys
import traceback
from pathlib import Path
from typing import Any

from hermes_constants import get_hermes_home
from tools.registry import registry

DEFAULT_TOP_K = 12
DEFAULT_EXAMPLE_QUERIES = [
    "what am I hearing about AI productivity and margin pressure",
    "who should I follow up with this week across high priority accounts",
    "what opportunities are live around CDD VDD proposal scope",
    "what do we know about data centres power hyperscale demand",
    "which relationships are at risk or need senior reactivation",
]


def _wiki_root() -> Path:
    return Path(os.getenv("WIKI_PATH", "~/wiki")).expanduser().resolve()


def _scripts_dir() -> Path:
    configured = os.getenv("HERMES_WIKI_SCRIPTS_DIR")
    if configured:
        return Path(configured).expanduser().resolve()
    return (Path(get_hermes_home()) / "scripts").expanduser().resolve()


def _out_dir(wiki_root: Path | None = None) -> Path:
    root = wiki_root or _wiki_root()
    return root / "_intelligence"


def _db_path(wiki_root: Path | None = None) -> Path:
    return _out_dir(wiki_root) / "wiki_intelligence.db"


def _examples_path(wiki_root: Path | None = None) -> Path:
    return _out_dir(wiki_root) / "wiki_preflight_examples.md"


def _required_script_paths() -> list[Path]:
    scripts = _scripts_dir()
    return [
        scripts / "wiki_intelligence_index.py",
        scripts / "wiki_hybrid_retrieval.py",
        scripts / "wiki_synthesis_answer.py",
        scripts / "wiki_orphan_transcript_triage.py",
    ]


def check_wiki_intelligence_requirements() -> bool:
    root = _wiki_root()
    return root.exists() and all(path.exists() for path in _required_script_paths())


def _import_wiki_modules() -> tuple[Any, Any, Any]:
    scripts = str(_scripts_dir())
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    import wiki_intelligence_index  # type: ignore
    import wiki_hybrid_retrieval  # type: ignore
    import wiki_synthesis_answer  # type: ignore

    return wiki_intelligence_index, wiki_hybrid_retrieval, wiki_synthesis_answer


def _count_rows(db: Path, table: str) -> int:
    con = sqlite3.connect(db)
    try:
        return int(con.execute(f"select count(*) from {table}").fetchone()[0])
    finally:
        con.close()


def _error_payload(message: str, exc: BaseException | None = None) -> str:
    payload: dict[str, Any] = {"success": False, "error": message}
    if exc is not None:
        payload["exception"] = type(exc).__name__
        payload["traceback"] = traceback.format_exc(limit=8)
    return json.dumps(payload, ensure_ascii=False)


def _refresh_index(*, rebuild_chunks: bool = True) -> dict[str, Any]:
    root = _wiki_root()
    out = _out_dir(root)
    out.mkdir(parents=True, exist_ok=True)
    wiki_intelligence_index, wiki_hybrid_retrieval, _ = _import_wiki_modules()
    inventory = wiki_intelligence_index.build_intelligence_index(root, out)
    db = _db_path(root)
    chunk_count = None
    if rebuild_chunks:
        wiki_hybrid_retrieval.HybridRetriever(db).ensure_chunk_index(rebuild=True)
        chunk_count = _count_rows(db, "retrieval_chunks")
    return {
        "wiki": str(root),
        "out_dir": str(out),
        "db": str(db),
        "report": str(out / "wiki_intelligence_report.md"),
        "inventory": str(out / "wiki_inventory.json"),
        "counts": inventory.get("counts", {}),
        "retrieval_chunks": chunk_count,
    }


def wiki_refresh(rebuild_chunks: bool = True, run_smoke_tests: bool = True) -> str:
    """Rebuild the local wiki intelligence index and optionally run smoke tests."""
    try:
        refresh = _refresh_index(rebuild_chunks=rebuild_chunks)
        smoke: list[dict[str, Any]] = []
        if run_smoke_tests:
            _, _, wiki_synthesis_answer = _import_wiki_modules()
            answerer = wiki_synthesis_answer.SynthesisAnswerer(Path(refresh["db"]))
            for query in DEFAULT_EXAMPLE_QUERIES:
                ans = answerer.answer(query, top_k=8)
                smoke.append(
                    {
                        "query": query,
                        "confidence": ans.confidence,
                        "source_count": len(ans.sources),
                        "bottom_line": ans.bottom_line,
                        "passed": bool(ans.bottom_line and ans.sources),
                    }
                )
        payload = {"success": True, "refresh": refresh, "smoke_tests": smoke}
        payload["smoke_passed"] = all(item.get("passed") for item in smoke) if smoke else None
        return json.dumps(payload, ensure_ascii=False, indent=2)
    except Exception as exc:  # pragma: no cover - defensive payload path
        return _error_payload("Failed to refresh wiki intelligence index", exc)


def wiki_ask(question: str, top_k: int = DEFAULT_TOP_K, refresh: bool = False) -> str:
    """Answer a question using the local wiki intelligence synthesis layer."""
    question = (question or "").strip()
    if not question:
        return _error_payload("question is required")
    try:
        root = _wiki_root()
        db = _db_path(root)
        refresh_payload = None
        if refresh or not db.exists():
            refresh_payload = _refresh_index(rebuild_chunks=True)
            db = Path(refresh_payload["db"])
        _, _, wiki_synthesis_answer = _import_wiki_modules()
        answerer = wiki_synthesis_answer.SynthesisAnswerer(db)
        answer = answerer.answer(question, top_k=max(1, int(top_k)))
        markdown = answerer.answer_markdown(question, top_k=max(1, int(top_k)))
        payload = {
            "success": True,
            "question": question,
            "wiki": str(root),
            "db": str(db),
            "refreshed": refresh_payload is not None,
            "refresh": refresh_payload,
            "confidence": answer.confidence,
            "themes": answer.themes,
            "source_count": len(answer.sources),
            "sources": [
                {
                    "title": source.title,
                    "source": source.source,
                    "kind": source.kind,
                    "score": round(float(source.score), 4),
                    "channels": list(source.channels),
                }
                for source in answer.sources[:10]
            ],
            "answer_markdown": markdown,
        }
        return json.dumps(payload, ensure_ascii=False, indent=2)
    except Exception as exc:  # pragma: no cover - defensive payload path
        return _error_payload("Failed to answer with wiki intelligence", exc)


def wiki_examples(queries: list[str] | None = None, top_k: int = DEFAULT_TOP_K, refresh: bool = False) -> str:
    """Run representative wiki intelligence examples and save a Markdown report."""
    try:
        root = _wiki_root()
        if refresh or not _db_path(root).exists():
            _refresh_index(rebuild_chunks=True)
        query_list = [q.strip() for q in (queries or DEFAULT_EXAMPLE_QUERIES) if q and q.strip()]
        if not query_list:
            query_list = DEFAULT_EXAMPLE_QUERIES
        _, _, wiki_synthesis_answer = _import_wiki_modules()
        answerer = wiki_synthesis_answer.SynthesisAnswerer(_db_path(root))
        lines = [
            "# Wiki preflight synthesis examples",
            "",
            f"Wiki: `{root}`",
            f"Database: `{_db_path(root)}`",
            "",
        ]
        summaries = []
        for idx, query in enumerate(query_list, 1):
            md = answerer.answer_markdown(query, top_k=max(1, int(top_k))).strip()
            ans = answerer.answer(query, top_k=max(1, int(top_k)))
            summaries.append({"query": query, "confidence": ans.confidence, "source_count": len(ans.sources)})
            lines.extend([f"## Example {idx}: {query}", "", md, ""])
        out = _examples_path(root)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
        return json.dumps(
            {
                "success": True,
                "examples_path": str(out),
                "query_count": len(query_list),
                "examples": summaries,
            },
            ensure_ascii=False,
            indent=2,
        )
    except Exception as exc:  # pragma: no cover - defensive payload path
        return _error_payload("Failed to run wiki intelligence examples", exc)


def wiki_orphan_transcripts() -> str:
    """Build the orphan transcript triage queue for Aakash to answer routing questions."""
    try:
        root = _wiki_root()
        wiki_intelligence_index, wiki_hybrid_retrieval, wiki_synthesis_answer = _import_wiki_modules()
        import wiki_orphan_transcript_triage  # type: ignore

        result = wiki_orphan_transcript_triage.run(root, _out_dir(root))
        return json.dumps(result, ensure_ascii=False, indent=2)
    except Exception as exc:  # pragma: no cover - defensive payload path
        return _error_payload("Failed to triage orphan wiki transcripts", exc)


WIKI_ASK_SCHEMA = {
    "name": "wiki_ask",
    "description": (
        "Use this before answering questions about Aakash's wiki, client accounts, contacts, "
        "relationships, transcripts, opportunities, market themes or trusted-adviser intelligence. "
        "It runs the local structured index, hybrid retrieval and synthesis layer, then returns a "
        "source-backed Markdown answer."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "question": {"type": "string", "description": "The user question to answer from the local wiki intelligence index."},
            "top_k": {"type": "integer", "description": "Number of retrieval results to synthesize. Default 12."},
            "refresh": {"type": "boolean", "description": "Rebuild the index before answering. Use when new wiki files were just added."},
        },
        "required": ["question"],
    },
}

WIKI_REFRESH_SCHEMA = {
    "name": "wiki_refresh",
    "description": (
        "Rebuild the local wiki intelligence index, rebuild retrieval chunks and run smoke tests. "
        "Use after ingesting or editing wiki files, or when the user asks to refresh the wiki intelligence layer."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "rebuild_chunks": {"type": "boolean", "description": "Rebuild the retrieval chunk index. Default true."},
            "run_smoke_tests": {"type": "boolean", "description": "Run representative synthesis smoke tests. Default true."},
        },
    },
}

WIKI_EXAMPLES_SCHEMA = {
    "name": "wiki_examples",
    "description": (
        "Run representative source-backed wiki synthesis examples and save a Markdown report. "
        "Useful for checking the quality of the wiki preflight layer."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "queries": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Optional list of questions. Defaults to five standard real wiki examples.",
            },
            "top_k": {"type": "integer", "description": "Number of retrieval results to synthesize per example. Default 12."},
            "refresh": {"type": "boolean", "description": "Rebuild the index before running examples."},
        },
    },
}

WIKI_ORPHAN_TRANSCRIPTS_SCHEMA = {
    "name": "wiki_orphan_transcripts",
    "description": (
        "Scan raw/clients/_unassigned/transcripts, create an orphan transcript triage queue, "
        "and ask Aakash account/stakeholder/opportunity routing questions while preserving the "
        "requirement to run sales-coach review and account-intelligence extraction."
    ),
    "parameters": {"type": "object", "properties": {}},
}


registry.register(
    name="wiki_ask",
    toolset="wiki_intelligence",
    schema=WIKI_ASK_SCHEMA,
    handler=lambda args, **kw: wiki_ask(
        question=args.get("question", ""),
        top_k=args.get("top_k", DEFAULT_TOP_K),
        refresh=bool(args.get("refresh", False)),
    ),
    check_fn=check_wiki_intelligence_requirements,
    requires_env=[],
    emoji="📚",
    max_result_size_chars=80_000,
)

registry.register(
    name="wiki_refresh",
    toolset="wiki_intelligence",
    schema=WIKI_REFRESH_SCHEMA,
    handler=lambda args, **kw: wiki_refresh(
        rebuild_chunks=bool(args.get("rebuild_chunks", True)),
        run_smoke_tests=bool(args.get("run_smoke_tests", True)),
    ),
    check_fn=check_wiki_intelligence_requirements,
    requires_env=[],
    emoji="🔄",
    max_result_size_chars=80_000,
)

registry.register(
    name="wiki_examples",
    toolset="wiki_intelligence",
    schema=WIKI_EXAMPLES_SCHEMA,
    handler=lambda args, **kw: wiki_examples(
        queries=args.get("queries"),
        top_k=args.get("top_k", DEFAULT_TOP_K),
        refresh=bool(args.get("refresh", False)),
    ),
    check_fn=check_wiki_intelligence_requirements,
    requires_env=[],
    emoji="🧪",
    max_result_size_chars=80_000,
)

registry.register(
    name="wiki_orphan_transcripts",
    toolset="wiki_intelligence",
    schema=WIKI_ORPHAN_TRANSCRIPTS_SCHEMA,
    handler=lambda args, **kw: wiki_orphan_transcripts(),
    check_fn=check_wiki_intelligence_requirements,
    requires_env=[],
    emoji="🧭",
    max_result_size_chars=100_000,
)
