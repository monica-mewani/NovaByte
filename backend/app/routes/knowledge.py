from pathlib import Path
from typing import Optional
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeoutError

from fastapi import APIRouter, Depends, HTTPException, Query

from app.auth.utils import get_current_user
from app.db.models import UserDB
from app.rag.retriever import retrieve_context

router = APIRouter()

KB_DIR = Path(__file__).resolve().parents[2] / "knowledge_base"


def _first_heading(content: str) -> Optional[str]:
    for line in content.splitlines():
        line = line.strip()
        if line.startswith("#"):
            return line.lstrip("#").strip()
    return None


def _category_from_stem(stem: str) -> str:
    mapping = {
        "company_overview": "Getting Started",
        "setup_guides": "Getting Started",
        "engineering_standards": "Coding Standards",
        "architecture_documentation": "Architecture",
        "policies": "Security",
        "org_structure": "Organization",
        "onboarding_faq": "FAQ",
    }
    return mapping.get(stem, "General")


def _load_articles() -> list[dict]:
    articles: list[dict] = []
    if not KB_DIR.exists():
        return articles

    for file in sorted(KB_DIR.glob("*.md")):
        content = file.read_text(encoding="utf-8")
        stem = file.stem
        title = _first_heading(content) or stem.replace("_", " ").title()

        articles.append(
            {
                "id": stem,
                "title": title,
                "content": content,
                "category": _category_from_stem(stem),
                "tags": stem.split("_"),
                "updated_at": file.stat().st_mtime,
            }
        )

    return articles


def _fallback_answer_from_articles(query: str, articles: list[dict]) -> tuple[str, list[dict]]:
    terms = [t for t in query.lower().split() if len(t) > 2]
    ranked = []
    for article in articles:
        hay = f"{article['title']} {article['content']}".lower()
        score = sum(1 for t in terms if t in hay)
        if score > 0:
            ranked.append((score, article))

    ranked.sort(key=lambda x: x[0], reverse=True)
    top = [a for _, a in ranked[:3]]

    if not top:
        return "I could not find relevant documentation for that query.", []

    chunks = []
    citations = []
    for article in top:
        snippet = article["content"].strip().replace("\n\n", "\n")
        chunks.append(f"{article['title']}:\n{snippet[:700]}")
        citations.append({"source": f"knowledge_base/{article['id']}.md", "score": 0.0})

    return "\n\n".join(chunks), citations


@router.get("/knowledge/articles")
def list_knowledge_articles(
    q: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    current_user: UserDB = Depends(get_current_user),
):
    _ = current_user
    articles = _load_articles()

    if category:
        articles = [a for a in articles if a["category"].lower() == category.lower()]

    if q:
        needle = q.lower()
        articles = [
            a
            for a in articles
            if needle in a["title"].lower()
            or needle in a["content"].lower()
            or any(needle in t.lower() for t in a["tags"])
        ]

    return {"articles": articles}


@router.get("/knowledge/articles/{article_id}")
def get_knowledge_article(article_id: str, current_user: UserDB = Depends(get_current_user)):
    _ = current_user
    articles = _load_articles()
    article = next((a for a in articles if a["id"] == article_id), None)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return article


@router.post("/knowledge/ask")
def ask_knowledge(payload: dict, current_user: UserDB = Depends(get_current_user)):
    _ = current_user
    query = (payload.get("query") or "").strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query is required")

    context = ""
    citations = []

    # Keep API responsive even if vector retrieval is slow/unavailable.
    executor = ThreadPoolExecutor(max_workers=1)
    future = executor.submit(retrieve_context, query, 4)
    try:
        result = future.result(timeout=6)
        context = result.get("context", "")
        citations = result.get("citations", [])
    except (FuturesTimeoutError, Exception):
        context, citations = _fallback_answer_from_articles(query, _load_articles())
    finally:
        # Do not wait for a potentially stuck retrieval thread.
        executor.shutdown(wait=False, cancel_futures=True)

    if not context:
        return {
            "answer": "I could not find relevant documentation for that query.",
            "citations": [],
        }

    return {
        "answer": context,
        "citations": citations,
    }
