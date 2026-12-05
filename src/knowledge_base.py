import json
from pathlib import Path
from typing import Dict, List, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class KnowledgeBase:
    """Loads synthetic bank accounts and retrieves citable policy terms via TF-IDF."""

    def __init__(self, data_path: str = "data/mock_accounts.json"):
        path = Path(data_path)
        if not path.exists():
            raise FileNotFoundError(f"Mock account data not found at {data_path}")
        with open(path, "r", encoding="utf-8") as f:
            self.accounts: List[Dict] = json.load(f)

        self.term_docs: List[str] = []
        self.term_meta: List[Tuple[str, str]] = []
        for acc in self.accounts:
            for category, clause in acc["terms"].items():
                self.term_docs.append(f"{acc['name']} {category} {clause}")
                self.term_meta.append((acc["name"], clause))

        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.tfidf_matrix = self.vectorizer.fit_transform(self.term_docs)

    def get_all_accounts(self) -> List[Dict]:
        return self.accounts

    def retrieve_terms(self, query: str, top_k: int = 3) -> List[Tuple[str, str, float]]:
        """Returns top_k (account_name, clause, similarity_score) matches for a policy query."""
        q_vec = self.vectorizer.transform([query])
        scores = cosine_similarity(q_vec, self.tfidf_matrix).flatten()
        ranked_indices = scores.argsort()[::-1][:top_k]
        results = []
        for idx in ranked_indices:
            if scores[idx] > 0.05:
                acc_name, clause = self.term_meta[idx]
                results.append((acc_name, clause, round(float(scores[idx]), 3)))
        return results