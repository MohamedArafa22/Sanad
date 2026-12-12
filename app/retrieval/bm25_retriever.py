
import re
import unicodedata

from rank_bm25 import BM25Okapi


class BM25Retriever:
    """
    Sparse retrieval using BM25.
    Supports Arabic and English text.
    """

    def __init__(self):
        self.documents = []
        self.tokenized_documents = []
        self.bm25 = None

    @staticmethod
    def tokenize(text: str) -> list[str]:
        if not text:
            return []

        # Normalize Unicode characters
        text = unicodedata.normalize("NFKC", text)

        # Normalize common Arabic character variations
        text = re.sub(r"[أإآٱ]", "ا", text)
        text = re.sub(r"ى", "ي", text)
        text = re.sub(r"ؤ", "و", text)
        text = re.sub(r"ئ", "ي", text)

        # Remove Arabic diacritics
        text = re.sub(r"[\u064B-\u065F\u0670]", "", text)

        # Keep Arabic, English, and numbers
        tokens = re.findall(
            r"[\u0600-\u06FF]+|[a-zA-Z0-9]+",
            text.lower()
        )

        return tokens

    def build_index(self, documents: list[dict]):
        if not documents:
            raise ValueError("Documents list cannot be empty.")

        self.documents = documents

        self.tokenized_documents = [
            self.tokenize(doc["content"])
            for doc in documents
        ]

        self.bm25 = BM25Okapi(
            self.tokenized_documents
        )

        return len(self.documents)

    def search(
        self,
        query: str,
        limit: int = 5
    ) -> list[dict]:

        if self.bm25 is None:
            raise RuntimeError("BM25 index has not been built.")

        if limit <= 0:
            raise ValueError("Limit must be greater than zero.")

        query_tokens = self.tokenize(query)

        if not query_tokens:
            return []

        scores = self.bm25.get_scores(query_tokens)

        ranked_indices = scores.argsort()[::-1]

        results = []

        for index in ranked_indices:
            score = float(scores[index])

            if score <= 0:
                continue

            result = self.documents[index].copy()
            result["score"] = score

            results.append(result)

            if len(results) >= limit:
                break

        return results
