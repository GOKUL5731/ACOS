"""Small reproducible paraphrase ranking exercise. Run from backend."""
import asyncio
import json
from unittest.mock import patch

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from deep_learning.embedding_engine import EmbeddingEngine

# Each question has one intended document. Rotate the corpus to vary the correct position on ties.
CASES = [
    ("Where can I fix a flat tire?", "The auto workshop repairs punctured wheels."),
    ("When does my plane leave?", "Flight departure times are posted at the terminal."),
    ("How can I recover a lost login?", "Request a password reset from the account settings page."),
    ("Can I get my money back?", "The shop offers refunds within thirty days."),
    ("Which bus takes me downtown?", "Route 14 runs to the city center."),
    ("How warm will it be tomorrow?", "The forecast predicts temperatures near 28 degrees."),
    ("Book a visit to the dentist", "Schedule a dental appointment online."),
    ("Who handles my paycheck?", "Contact payroll for salary inquiries."),
    ("Where did we store the slides?", "The presentation is in the shared drive."),
    ("What time is the team call?", "Our staff meeting starts at noon."),
    ("Find a place to sleep overnight", "The hotel has rooms available for one night."),
    ("How do I make bread?", "Mix flour, water and yeast before baking the loaf."),
]


async def evaluate(engine):
    docs = [d for _, d in CASES]
    ranks = []
    for i, (question, expected) in enumerate(CASES):
        start = (2 * i + 3) % len(docs)
        results = await engine.semantic_search(question, docs[start:] + docs[:start], len(docs))
        ranks.append(next(j for j, row in enumerate(results, 1) if row["document"] == expected))
    return {"queries": len(ranks), "top1": ranks.count(1), "top3": sum(r <= 3 for r in ranks),
            "mrr": round(sum(1 / r for r in ranks) / len(ranks), 3), "ranks": ranks}


async def main():
    with patch.object(EmbeddingEngine, "_load_model"):
        lexical = EmbeddingEngine()
    neural = EmbeddingEngine()
    if neural.model is None:
        raise RuntimeError("MiniLM weights are required for comparison")
    print(json.dumps({"lexical": await evaluate(lexical), "minilm": await evaluate(neural)}, indent=2))


if __name__ == "__main__":
    asyncio.run(main())

