
from pathlib import Path

from sentence_transformers import SentenceTransformer


class EmbeddingService:
    """
    Generates multilingual text embeddings using BGE-M3.
    Supports Arabic and English.
    """

    MODEL_PATH = Path(
        r"D:\huggingface_cache\hub\models--BAAI--bge-m3"
        r"\snapshots\5617a9f61b028005a4858fdac845db406aefb181"
    )

    VECTOR_SIZE = 1024

    def __init__(self, device: str = "cpu"):

        if not self.MODEL_PATH.exists():
            raise FileNotFoundError(
                f"BGE-M3 model not found: {self.MODEL_PATH}"
            )

        self.model = SentenceTransformer(
            str(self.MODEL_PATH),
            device=device,
            local_files_only=True
        )

        self.model.max_seq_length = 512

        actual_dimension = self.model.get_embedding_dimension()

        if actual_dimension != self.VECTOR_SIZE:
            raise ValueError(
                f"Expected {self.VECTOR_SIZE} dimensions, "
                f"but got {actual_dimension}"
            )

    def embed_texts(
        self,
        texts: list[str],
        batch_size: int = 8
    ):
        if not texts:
            return []

        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            normalize_embeddings=True,
            show_progress_bar=True,
            convert_to_numpy=True
        )

        return embeddings

    def embed_query(self, query: str):
        embeddings = self.embed_texts(
            [query],
            batch_size=1
        )

        return embeddings[0]
