import os
import hashlib
import re
import math
from typing import List, Dict

import chromadb
from pypdf import PdfReader
from google import genai
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.config import (
    GEMINI_API_KEY,
    EMBEDDING_MODEL,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    TOP_K
)


class LocalRAGPipeline:
    def __init__(self, data_dir: str = "data", db_dir: str = "chroma_db"):
        self.data_dir = data_dir
        self.db_dir = db_dir
        self.client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY and "paste_your_gemini_api_key_here" not in GEMINI_API_KEY else None

        self.chroma_client = chromadb.PersistentClient(path=db_dir)
        self.collection_name = "support_kb"
        self.collection = self.chroma_client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    def reset_collection(self):
        try:
            self.chroma_client.delete_collection(self.collection_name)
        except Exception:
            pass

        self.collection = self.chroma_client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    def read_file(self, file_path: str) -> str:
        if file_path.endswith(".pdf"):
            reader = PdfReader(file_path)
            text = ""

            for page_number, page in enumerate(reader.pages, start=1):
                page_text = page.extract_text() or ""
                text += f"\n\nPage {page_number}\n{page_text}"

            return text

        with open(file_path, "r", encoding="utf-8") as file:
            return file.read()

    def simple_local_embedding(self, text: str, dimensions: int = 768) -> List[float]:
        """
        Backup local embedding.
        This keeps the app working before adding the real Gemini API key.
        """
        vector = [0.0] * dimensions
        words = re.findall(r"[a-zA-Z0-9]+", text.lower())

        for word in words:
            word_hash = int(hashlib.md5(word.encode()).hexdigest(), 16)
            index = word_hash % dimensions
            vector[index] += 1.0

        norm = math.sqrt(sum(value * value for value in vector))
        if norm == 0:
            return vector

        return [value / norm for value in vector]

    def get_embedding(self, text: str) -> List[float]:
        if self.client:
            response = self.client.models.embed_content(
                model=EMBEDDING_MODEL,
                contents=text
            )
            return response.embeddings[0].values

        return self.simple_local_embedding(text)

    def build_index(self) -> int:
        self.reset_collection()

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP
        )

        total_chunks = 0

        for file_name in os.listdir(self.data_dir):
            if not file_name.endswith((".txt", ".md", ".pdf")):
                continue

            file_path = os.path.join(self.data_dir, file_name)
            document_text = self.read_file(file_path)

            chunks = splitter.split_text(document_text)

            for chunk_index, chunk in enumerate(chunks):
                if not chunk.strip():
                    continue

                chunk_id = f"{file_name}_chunk_{chunk_index}"
                embedding = self.get_embedding(chunk)

                self.collection.add(
                    ids=[chunk_id],
                    embeddings=[embedding],
                    documents=[chunk],
                    metadatas=[{
                        "source": file_name,
                        "chunk_index": chunk_index
                    }]
                )

                total_chunks += 1

        return total_chunks

    def retrieve_context(self, query: str, top_k: int = TOP_K) -> List[Dict]:
        query_embedding = self.get_embedding(query)

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )

        retrieved_items = []

        if not results or not results.get("documents"):
            return retrieved_items

        documents = results["documents"][0]
        metadatas = results["metadatas"][0]
        distances = results.get("distances", [[]])[0]

        for index, document in enumerate(documents):
            distance = distances[index] if index < len(distances) else 1.0
            score = max(0.0, min(1.0, 1.0 - distance))

            retrieved_items.append({
                "text": document,
                "source": metadatas[index]["source"],
                "chunk_index": metadatas[index]["chunk_index"],
                "score": round(score, 3)
            })

        return retrieved_items


if __name__ == "__main__":
    rag = LocalRAGPipeline()
    count = rag.build_index()
    print(f"Indexed chunks: {count}")

    query = "How do I fix a 401 Unauthorized API error?"
    results = rag.retrieve_context(query)

    for item in results:
        print("-" * 50)
        print("Source:", item["source"])
        print("Score:", item["score"])
        print(item["text"][:500])
