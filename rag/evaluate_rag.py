import asyncio
import json
import math
import os
import sys

import pandas as pd
from ragas.embeddings.base import BaseRagasEmbedding
from ragas.metrics.collections import (
    AnswerRelevancy,
    ContextPrecision,
    ContextRecall,
    Faithfulness,
)

from config import JUDGE_MODEL, RAG_DIR, REPORTS_DIR, get_embeddings, get_judge_llm
from rag import qa


class RagasEmbeddings(BaseRagasEmbedding):
    """Adaptateur : utilise les mêmes embeddings que le retriever."""

    def __init__(self, lc_embeddings):
        super().__init__()
        self.lc = lc_embeddings

    def embed_text(self, text: str, **kwargs) -> list[float]:
        return self.lc.embed_query(text)

    async def aembed_text(self, text: str, **kwargs) -> list[float]:
        return self.lc.embed_query(text)


# Charger le golden set
golden = json.loads((RAG_DIR / "golden_set.json").read_text(encoding="utf-8"))
limit = int(os.getenv("RAGAS_LIMIT", "0"))
if limit:
    golden = golden[:limit]

# Générer les réponses et contextes avec notre chaîne RAG
records = []
for item in golden:
    print(f"Evaluating: {item['question'][:50]}...", flush=True)
    result = qa.invoke({"query": item["question"]})
    records.append(
        {
            "user_input": item["question"],
            "response": result["result"],
            "retrieved_contexts": [
                d.page_content for d in result["source_documents"]
            ],
            "reference": item["ground_truth"],
        }
    )

# LLM juge
judge = get_judge_llm()
metrics = {
    "faithfulness": Faithfulness(llm=judge),
    "answer_relevancy": AnswerRelevancy(
        llm=judge,
        embeddings=RagasEmbeddings(get_embeddings()),
        strictness=1,
    ),
    "context_precision": ContextPrecision(llm=judge),
    "context_recall": ContextRecall(llm=judge),
}

FIELDS = {
    "faithfulness": ("user_input", "response", "retrieved_contexts"),
    "answer_relevancy": ("user_input", "response"),
    "context_precision": ("user_input", "reference", "retrieved_contexts"),
    "context_recall": ("user_input", "retrieved_contexts", "reference"),
}


async def score_all() -> None:
    # Une requête à la fois : Ollama tourne sur CPU
    for i, rec in enumerate(records, start=1):
        for name, metric in metrics.items():
            try:
                res = await metric.ascore(**{k: rec[k] for k in FIELDS[name]})
                rec[name] = res.value
            except Exception as e:
                print(
                    f"  [{i}] {name}: échec "
                    f"({type(e).__name__}: {str(e)[:80]})"
                )
                rec[name] = math.nan

        print(
            f"Scored {i}/{len(records)}: "
            + ", ".join(f"{m}={rec[m]:.2f}" for m in metrics),
            flush=True,
        )


print(f"\nJuge : {JUDGE_MODEL} — {len(records)} questions × {len(metrics)} métriques")
asyncio.run(score_all())

df = pd.DataFrame(records)
summary = {m: round(float(df[m].mean()), 3) for m in metrics}

print("\n=== RESULTATS RAGAS ===")
print(summary)

# Sauvegarder les résultats
REPORTS_DIR.mkdir(parents=True, exist_ok=True)
df.to_csv(REPORTS_DIR / "ragas_results.csv", index=False)
(REPORTS_DIR / "ragas_summary.json").write_text(
    json.dumps(summary, indent=2),
    encoding="utf-8",
)
print(f"\nDétails sauvegardés dans {REPORTS_DIR / 'ragas_results.csv'}")

# Gate optionnelle pour la CI
threshold = os.getenv("RAGAS_MIN_FAITHFULNESS")
if threshold and not summary["faithfulness"] >= float(threshold):
    print(f"ÉCHEC : faithfulness {summary['faithfulness']} < {threshold}")
    sys.exit(1)
