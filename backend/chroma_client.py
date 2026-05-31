import chromadb
import os
from dotenv import load_dotenv

load_dotenv()

CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "./chroma_data")
SIMILARITY_THRESHOLD = 0.3


class ChromaService:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
        self.collection = self.client.get_or_create_collection(
            name="conversations",
            metadata={"hnsw:space": "cosine"},
        )
        print(f"ChromaDB ready. Collection has {self.collection.count()} documents.")

    def add_conversation(
        self,
        chroma_id: str,
        embedding: list[float],
        user_message: str,
        assistant_response: str,
        session_id: str,
    ):
        self.collection.add(
            ids=[chroma_id],
            embeddings=[embedding],
            documents=[f"User: {user_message}\nAssistant: {assistant_response}"],
            metadatas=[{"session_id": session_id, "user_message": user_message}],
        )

    def retrieve_similar(
        self, query_embedding: list[float], n_results: int = 3
    ) -> list[dict]:
        count = self.collection.count()
        if count == 0:
            return []

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(n_results, count),
        )

        similar = []
        for doc, meta, dist in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):
            similarity = 1 - dist  # cosine distance → similarity
            similar.append({"document": doc, "metadata": meta, "similarity": similarity})

        return similar

    def count(self) -> int:
        return self.collection.count()


chroma_service = ChromaService()
