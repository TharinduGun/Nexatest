from app.services.parsing.docling_parser import DoclingParser
from app.services.parsing.ocr_fallback import OCRFallback
from app.services.parsing.pdf_fallback import PDFFallback
from app.services.enrichment.keywords import KeywordExtractor
from app.services.enrichment.entities import EntityExtractor
from app.services.enrichment.summarizer import Summarizer
import os

class Orchestrator:
    def __init__(self):
        self.docling = DoclingParser()
        self.ocr = OCRFallback()
        self.pdf_fallback = PDFFallback()
        self.keywords = KeywordExtractor()
        self.entities = EntityExtractor()
        self.summarizer = Summarizer()

    def process(self, job_id: str, file_path: str, file_type: str):
        # 1. Parsing Strategy
        content = {}
        
        # Determine strategy
        # For now, simplistic: Images -> OCR, PDF -> Docling w/ fallback logic (to be added), Docx -> (add docx support later or via docling)
        
        if file_type in [".JPG", ".JPEG", ".PNG"]:
            content = self.ocr.parse_image(file_path)
            method = "ocr_tesseract"
        elif file_type == ".PDF":
            try:
                # Try Docling first
                content = self.docling.parse(file_path, job_id)
                method = "docling"
                
                # Simple Quality Check: If text is very short, maybe it's scanned?
                if len(content.get("text", "").strip()) < 50:
                    print("Text too short, falling back to OCR for PDF")
                    content = self.ocr.parse_scanned_pdf(file_path)
                    method = "docling_fallback_ocr"
                    
            except Exception as e:
                print(f"Docling failed: {e}. Falling back to OCR.")
                content = self.ocr.parse_scanned_pdf(file_path)
                method = "fallback_ocr"
        else:
            # Default fallback for others (like docx if docling supports it, or specific parser)
            # Docling supports many formats, let's try it
            try:
                content = self.docling.parse(file_path, job_id)
                method = "docling"
                method = "docling"
            except Exception as e:
                print(f"Parsing failed for {file_path}: {e}")
                content = {"text": "Unsupported format or parsing failed."}
                method = "failed"

        extracted_text = content.get("text", "")

        # 2. Enrichment
        features = {}
        summary = ""
        
        if extracted_text and len(extracted_text) > 20:
             # Basic Chunking (Paragraph based for now)
             chunks = []
             for i, chunk_text in enumerate(extracted_text.split("\n\n")):
                 if len(chunk_text.strip()) > 10:
                     chunks.append({
                         "text": chunk_text.strip(),
                         "chunk_index": i,
                         "section_title": None, # Future: Docling structure
                         "page_start": None,
                         "page_end": None
                     })
             features["chunks"] = chunks
             
             features["keywords"] = self.keywords.extract(extracted_text)
             features["entities"] = self.entities.extract(extracted_text)
             summary = self.summarizer.summarize(extracted_text)

        return {
            "parsing_method": method,
            "content": content,
            "enrichment": {
                "summary": summary,
                "features": features
            }
        }
