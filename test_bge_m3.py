
from sentence_transformers import SentenceTransformer

print("Loading BGE-M3 on CPU...")

model = SentenceTransformer(
    "BAAI/bge-m3",
    device="cpu"
)

# Limit sequence length for our initial test
model.max_seq_length = 512

texts = [
    "My order was charged twice.",
    "تم خصم قيمة الطلب مرتين من حسابي."
]

embeddings = model.encode(
    texts,
    batch_size=1,
    normalize_embeddings=True,
    show_progress_bar=True
)

print("\nEmbedding test successful!")
print("Shape:", embeddings.shape)
print("First vector dimensions:", len(embeddings[0]))
print("First 5 values:", embeddings[0][:5])
