# AI Knowledge Hub — Document Intelligence Assistant

AI Knowledge Hub is a Python-based document intelligence application that allows users to upload PDF documents and ask questions about their content.

The application uses text extraction, document chunking, TF-IDF vectorization, and similarity search to retrieve relevant information and generate concise extractive answers.

## Features

- Upload and process PDF documents.
- Extract and clean text from documents.
- Split documents into smaller searchable chunks.
- Retrieve relevant content using TF-IDF and cosine similarity.
- Ask questions about uploaded documents.
- Display source document names and page references.
- Simple, responsive dashboard interface.

## Technologies

- Python
- Flask
- Scikit-learn
- TF-IDF
- Cosine Similarity
- PyPDF
- HTML
- CSS
- JavaScript

## Installation

1. Clone the repository:

   `git clone https://github.com/YOUR_USERNAME/ai-knowledge-hub.git`

2. Enter the project directory:

   `cd ai-knowledge-hub`

3. Create a virtual environment:

   `python3 -m venv venv`

4. Activate it:

   `source venv/bin/activate`

5. Install dependencies:

   `pip install -r requirements.txt`

6. Start the application:

   `python3 app.py`

7. Open `http://127.0.0.1:5000` in your browser.

## How It Works

1. A user uploads a PDF.
2. The application extracts the document text and divides it into chunks.
3. TF-IDF converts the text into numerical representations.
4. Cosine similarity identifies content relevant to the user's question.
5. The application selects relevant sentences and displays them alongside their document sources.

## Current Limitations

This version uses TF-IDF-based retrieval and extractive question answering. It does not currently use an external large language model or neural embedding model.

## Project Purpose

This project demonstrates practical Python development, document processing, information retrieval, and the foundations of Retrieval-Augmented Generation (RAG).
