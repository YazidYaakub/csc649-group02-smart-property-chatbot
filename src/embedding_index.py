from functools import lru_cache

from sentence_transformers import SentenceTransformer

from src.data_loader import load_faq

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


# load 1 time and reuse model within this Python process
@lru_cache(maxsize=1)
def get_embedder() -> SentenceTransformer:
    return SentenceTransformer(EMBEDDING_MODEL, device="cpu")


# reuse FAQ table and vectors throughout this process
@lru_cache(maxsize=1)
def get_faq_index():
    # preserve matching positions between FAQ rows and vectors
    faq = load_faq().reset_index(drop=True)
    questions = faq["Question"].tolist()

    # represent each question as numeric vector
    embeddings = get_embedder().encode(
        questions,
        normalize_embeddings=True,
    )

    return faq, embeddings