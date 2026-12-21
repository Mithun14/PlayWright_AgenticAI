
import json, re
from pathlib import Path
from collections import Counter

def tokens(text):
    return set(re.findall(r"[a-z0-9]+", (text or "").lower()))

def similarity(a, b):
    aa, bb = tokens(a), tokens(b)
    return len(aa & bb) / max(1, len(aa | bb))

class JsonlRetriever:
    """Prototype lexical retriever. Replace with vector embeddings for production."""
    def __init__(self, path=None):
        self.records = []
        if path and Path(path).exists():
            for line in Path(path).read_text(encoding="utf-8").splitlines():
                if line.strip(): self.records.append(json.loads(line))

    def retrieve(self, query, top_k=5, min_score=0.08):
        ranked = []
        for record in self.records:
            text = " ".join([record.get("title",""), record.get("summary",""),
                             " ".join(record.get("steps_text",[]))])
            score = similarity(query, text)
            if score >= min_score:
                ranked.append((score, record))
        ranked.sort(key=lambda x: x[0], reverse=True)
        return [{"score": round(s, 4), "record": r} for s, r in ranked[:top_k]]
