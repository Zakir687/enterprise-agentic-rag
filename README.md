# Enterprise Agentic RAG – AI CV Analyzer

An enterprise-style Retrieval-Augmented Generation (RAG) application for analyzing candidate CVs and answering questions using information retrieved directly from indexed documents.

The system combines semantic vector search, candidate-specific retrieval, cross-encoder reranking, and a local LLM to generate grounded answers with document and page-level source information.

---

## Project Overview

The AI CV Analyzer allows users to:

- Index candidate CV documents
- Store document embeddings in Qdrant Cloud
- Retrieve candidate-specific information
- Perform semantic search across CV content
- Improve retrieval using a cross-encoder reranker
- Generate answers using a local Llama 3.2 model through Ollama
- Display source documents and page numbers
- Interact with the system through a Streamlit web interface

The system is designed to reduce hallucinations by grounding generated answers in retrieved CV content.

---

## Architecture

```text
                    Candidate CV / PDF
                           |
                           v
                    PDF Text Extraction
                           |
                           v
                     Text Chunking
                           |
                           v
                  Embedding Generation
                           |
                           v
                    Qdrant Cloud
                  Vector Database
                           |
                           |
                    User Question
                           |
                           v
                 Candidate-Specific
                     Retrieval
                           |
                           v
                  Semantic Search
                           |
                           v
                Cross-Encoder Reranker
                           |
                           v
                     Ollama
                  Llama 3.2:3B
                           |
                           v
                    Final Answer
                           |
                 +---------+---------+
                 |                   |
                 v                   v
             Answer             Sources
                               + Page Numbers