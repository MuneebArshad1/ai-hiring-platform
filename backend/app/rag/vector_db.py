import chromadb

from app.rag.embeddings import get_embedding_model

client = chromadb.PersistentClient(path="./db")
collection = client.get_or_create_collection("hiring")


def add_text(doc_id: str, text: str) -> None:
    model = get_embedding_model()
    embedding = model.encode(text).tolist()

    collection.upsert(
        ids=[doc_id],
        embeddings=[embedding],
        documents=[text],
    )


def search(query: str, k: int = 3):
    model = get_embedding_model()
    q_emb = model.encode(query).tolist()

    return collection.query(
        query_embeddings=[q_emb],
        n_results=k,
    )
