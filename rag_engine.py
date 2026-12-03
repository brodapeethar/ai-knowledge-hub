import os
import re
import requests

from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class RAGEngine:

    def __init__(self):
        self.documents = []
        self.chunks = []
        self.vectorizer = None
        self.matrix = None

    def extract_pdf_text(self, filepath):

        reader = PdfReader(filepath)

        pages = []

        for page_number, page in enumerate(reader.pages, start=1):

            text = page.extract_text() or ""

            if text.strip():
                pages.append({
                    "page": page_number,
                    "text": text
                })

        return pages

    def clean_text(self, text):

        text = re.sub(r"\s+", " ", text)

        return text.strip()

    def chunk_text(self, text, chunk_size=500, overlap=100):

        words = text.split()

        chunks = []

        start = 0

        while start < len(words):

            end = start + chunk_size

            chunk = " ".join(words[start:end])

            if chunk.strip():
                chunks.append(chunk)

            start += chunk_size - overlap

        return chunks

    def add_document(self, filepath):

        filename = os.path.basename(filepath)

        pages = self.extract_pdf_text(filepath)

        document_chunks = []

        for page_data in pages:

            cleaned = self.clean_text(page_data["text"])

            chunks = self.chunk_text(cleaned)

            for chunk in chunks:

                document_chunks.append({
                    "filename": filename,
                    "page": page_data["page"],
                    "text": chunk
                })

        self.chunks.extend(document_chunks)

        self.documents.append({
            "filename": filename,
            "pages": len(pages),
            "chunks": len(document_chunks)
        })

        self.build_index()

        return {
            "filename": filename,
            "pages": len(pages),
            "chunks": len(document_chunks)
        }

    def build_index(self):

        if not self.chunks:
            return

        texts = [
            chunk["text"]
            for chunk in self.chunks
        ]

        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            max_features=5000
        )

        self.matrix = self.vectorizer.fit_transform(texts)

    def search(self, query, top_k=4):

        if not self.chunks or self.matrix is None:
            return []

        query_vector = self.vectorizer.transform([query])

        similarities = cosine_similarity(
            query_vector,
            self.matrix
        )[0]

        ranked_indices = similarities.argsort()[::-1][:top_k]

        results = []

        for index in ranked_indices:

            score = similarities[index]

            if score <= 0:
                continue

            result = self.chunks[index].copy()

            result["score"] = round(float(score), 3)

            results.append(result)

        return results

   
    def generate_answer(self, question, contexts):
        """
        Generate a concise extractive answer using retrieved
        document passages. No external LLM is required.
        """

        if not contexts:
            return (
                "I couldn't find relevant information "
                "in the uploaded documents."
            )

        sentences = []

        for context in contexts:
            parts = re.split(
                r'(?<=[.!?])\s+',
                context["text"].strip()
            )

            for sentence in parts:
                sentence = sentence.strip()

                if len(sentence.split()) >= 5:
                    sentences.append(sentence)

        if not sentences:
            return "No useful passages were found."

        try:
            vectorizer = TfidfVectorizer(
                stop_words="english"
            )

            matrix = vectorizer.fit_transform(
                [question] + sentences
            )

            similarities = cosine_similarity(
                matrix[0:1],
                matrix[1:]
            )[0]

            ranked = similarities.argsort()[::-1]

            selected = []

            for index in ranked:
                if similarities[index] <= 0:
                    continue

                sentence = sentences[index]

                if sentence not in selected:
                    selected.append(sentence)

                if len(selected) == 3:
                    break

            if not selected:
                return (
                    "I found document content, but couldn't "
                    "identify a sufficiently relevant answer."
                )

            return " ".join(selected)

        except ValueError:
            return (
                "I couldn't identify enough meaningful "
                "text to answer this question."
            )

    def fallback_answer(self, contexts):
        """Return a short extractive fallback."""

        if not contexts:
            return "No relevant document information found."

        return " ".join(
            context["text"][:500]
            for context in contexts[:2]
        )
# Create the RAG engine instance
rag_engine = RAGEngine()