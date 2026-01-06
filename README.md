# Universal Document Ingestion & Enrichment Pipeline (Nexatest)

This project is a modular, high-performance document ingestion service built with **FastAPI**. It handles parsing of diverse file formats (PDF, DOCX, Images) and enriches them with high-quality AI-generated summaries and keywords, running entirely **offline** (CPU-friendly).

---

## 🚀 Key Features

* **Universal Ingestion**: Accepts PDF (Digital & Scanned), DOCX, and Images (PNG/JPG).
* **Intelligent Parsing Strategy**: Uses a "Docling-First" approach with robust fallbacks.
* **AI Enrichment**: Generates abstractive summaries and semantic keywords using local Transformer models.
* **Modular Architecture**: Clean separation of Parsing, Enrichment, and Storage layers.
* **Async Processing**: Background worker architecture for non-blocking uploads.

---

## 🛠 Architecture & AI Models

### 1. Parsing Engine ("Docling-First")

We employ a tiered strategy to ensure no document is left behind:

* **Primary: Docling (IBM)**  
    Used for: **PDFs (Complex, Digital, Scanned)**.  
    *Why?* It preserves document structure (sections, tables) better than raw text extractors.

* **Fallback 1: OCR (Tesseract / RapidOCR)**  
    Used for: **Images**, or when Docling fails/detects empty text.  
    *Why?* robust text recovery from scanned pixels.

* **Fallback 2: PDFPlumber**  
    Used for: **Simple/Table-heavy PDFs** as a lightweight alternative.

### 2. Enrichment Layer (The "Smart" Part)

We recently upgraded this layer from statistical methods to deep-learning models for "human-like" quality.

| Feature | **Old Method (Statistical)** | **New Method (Transformer/AI)** | Benefits |
| :--- | :--- | :--- | :--- |
| **Summarization** | **TextRank** (spaCy) <br> *Extractive: Picks top 5 sentences.* | **DistilBART** (`sshleifer/distilbart-cnn-12-6`) <br> *Abstractive: Writes a new paragraph.* | Coherent, readable summaries that capture meaning, not just copy text. |
| **Keywords** | **YAKE** <br> *Statistical: Frequency/Position based.* | **KeyBERT** (`all-MiniLM-L6-v2`) <br> *Semantic: Embedding based.* | Extracts **concepts** relative to topic, even if words aren't repeated often. |
| **Entities** | **spaCy** (en_core_web_sm) | **spaCy** (en_core_web_sm) | Fast entity recognition (Orgs, Dates, People). |

---

## 📂 Project Structure

```
nexatest/
├── app/
│   ├── api/             # Endpoints (Upload, Job Status)
│   ├── services/
│   │   ├── parsing/     # Docling, OCRFallback, PDFFallback, Orchestrator
│   │   ├── enrichment/  # Summarizer (BART), Keywords (KeyBERT)
│   │   ├── storage.py   # FileSystem Job Store (JSON based)
│   │   └── background.py# Async Process Runner
│   └── models/          # Pydantic Schemas
├── jobs/                # JSON status files (our "Database")
├── uploads/             # Raw uploaded files
└── verify_pipeline.py   # Automated testing script
```

---

## ⚡ Quick Start

1. **Activate Environment**

    ```powershell
    .\venv\Scripts\activate
    ```

2. **Install Dependencies** (First time only)

    ```powershell
    pip install -r requirements.txt
    ```

    *(Note: This installs PyTorch and Transformers, ~1.5GB total)*

3. **Run Server**

    ```powershell
    uvicorn app.main:app --reload
    ```

    *API is live at `http://localhost:8000`*

4. **Verify Pipeline**
    Open a new terminal and run:

    ```powershell
    python verify_pipeline.py
    ```

    This uploads a test file and prints the parsed text, summary, and keywords.

---

## 🔍 API Endpoints

* **POST** `/api/v1/upload`: Upload a file. Returns `{ "job_id": "..." }`.
* **GET** `/api/v1/jobs/{job_id}`: Check processing status. Returns JSON result.

## 📝 Change Log

* **v1.0**: Initial Setup with Tesseract/TextRank.
* **v1.1**: Added Docling Parser.
* **v1.2 (Current)**: **Optimization Update**. Switched to Transformers (BART/KeyBERT) for enrichment. Fixed token limit issues on large PDFs.
