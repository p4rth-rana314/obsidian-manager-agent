import os
import yaml
import json
import requests
from typing import List
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pypdf import PdfReader
import docx
from pptx import Presentation

load_dotenv()

class AtomicZettelPayload(BaseModel):
    id: str = Field(description="Unique time-based ID formatted as YYYYMMDDHHMMSS.")
    title: str = Field(description="Concise, atomic title for the concept.")
    discipline: str = Field(description="The academic or technical domain.")
    tags: List[str] = Field(description="List of 2-4 hyper-specific keywords starting with #.")
    parent_concept: str = Field(description="Broader concept title wrapped in [[Wikilinks]].")
    related_concepts: List[str] = Field(description="Related concepts wrapped in [[Wikilinks]].")
    content: str = Field(description="Core atomic text in Markdown. Max 400 words. Include image references like ![[img_page_X_Y.png]] here if processing a PDF with visuals.")

class ExtractionResponseSchema(BaseModel):
    notes: List[AtomicZettelPayload] = Field(description="Array of atomic Zettelkasten notes.")

class MultimodalExtractorAgent:
    def __init__(self, spec_path: str = "world_spec.yaml", vault_path: str = "sandbox_vault", provider: str = "gemini", ollama_model: str = "gemma2"):
        self.provider = provider.lower()
        self.ollama_model = ollama_model
        
        if self.provider == "gemini":
            if not os.getenv("GEMINI_API_KEY"):
                raise ValueError("CRITICAL: GEMINI_API_KEY is missing.")
            self.client = genai.Client()
            
        self.vault_path = vault_path
        self.spec = self._load_specification(spec_path)
        
        self.attachments_path = os.path.join(self.vault_path, "attachments")
        if not os.path.exists(self.attachments_path):
            os.makedirs(self.attachments_path)

    def _load_specification(self, path: str) -> dict:
        try:
            with open(path, 'r') as file:
                return yaml.safe_load(file)
        except Exception:
            return {}

    def _extract_pdf_images(self, pdf_path: str) -> List[str]:
        """Extracts embedded images, filtering out tiny logos and noise."""
        print("🖼️ [Extractor] Running pre-extraction scan for meaningful visual elements...")
        base_name = os.path.splitext(os.path.basename(pdf_path))[0]
        safe_base_name = "".join([c if (c.isalnum() or c in ('-', '_')) else '_' for c in base_name]).strip('_')
        extracted_images = []
        try:
            reader = PdfReader(pdf_path)
            for page_idx, page in enumerate(reader.pages):
                for img_idx, image_file_object in enumerate(page.images):
                    # SIZE HEURISTIC: Skip images smaller than ~20KB (likely logos, icons, borders)
                    if len(image_file_object.data) < 20000:
                        continue
                        
                    img_name = f"{safe_base_name}_img_{page_idx + 1}_{img_idx + 1}.png"
                    target_file_path = os.path.join(self.attachments_path, img_name)
                    
                    with open(target_file_path, "wb") as fp:
                        fp.write(image_file_object.data)
                    extracted_images.append(img_name)
            print(f"🖼️ [Extractor] Successfully harvested {len(extracted_images)} meaningful images.")
        except Exception as e:
            print(f"⚠️ Image extraction warning: {e}")
        return extracted_images

    def _parse_pdf_text(self, file_path: str) -> str:
        """Fallback text extraction for local Ollama models."""
        reader = PdfReader(file_path)
        pages_text = []
        for idx, page in enumerate(reader.pages):
            text = page.extract_text()
            if text:
                pages_text.append(f"\n--- Page {idx + 1} ---\n{text}")
        return "\n".join(pages_text)

    def _parse_docx(self, file_path: str) -> str:
        doc = docx.Document(file_path)
        return "\n".join([p.text for p in doc.paragraphs if p.text.strip()])

    def _parse_pptx(self, file_path: str) -> str:
        prs = Presentation(file_path)
        text_runs = []
        for idx, slide in enumerate(prs.slides):
            text_runs.append(f"\n--- Slide {idx + 1} ---")
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text.strip():
                    text_runs.append(shape.text)
        return "\n".join(text_runs)

    def _parse_markdown(self, file_path: str) -> str:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()

    def extract_file_to_zettel_json(self, file_path: str, source_name: str) -> str:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Target file not found: {file_path}")

        ext = os.path.splitext(file_path)[1].lower()
        print(f"🚀 [Extractor] Routing via '{self.provider.upper()}' engine for format: {ext}")

        system_instruction = (
            f"You are Agent A (The Extractor), operating under a Spec-Driven Development framework.\n"
            f"Slice the provided text into highly atomic, individual Zettelkasten conceptual units.\n"
            f"CRITICAL FORMAT RULES:\n"
            f"1. Atomicity: Each item must encapsulate exactly ONE core thesis.\n"
            f"2. Format: You MUST return a JSON object with a 'notes' array containing the extracted concepts.\n"
        )

        user_prompt = f"Analyze this asset carefully. Extract breakthrough frameworks. Source reference: '{source_name}'.\n"

        extracted_images = []
        if ext == ".pdf":
            extracted_images = self._extract_pdf_images(file_path)

        if extracted_images:
            images_info = "The following images were successfully extracted from the source PDF:\n"
            for img in extracted_images:
                parts = img.split('_')
                if len(parts) >= 4:
                    page_num = parts[-2]
                    img_idx = parts[-1].split('.')[0]
                    images_info += f"- {img} (Source: Page {page_num}, Image {img_idx})\n"
                else:
                    images_info += f"- {img}\n"
            
            example_img = extracted_images[0]
            image_alignment_instruction = (
                f"\nVISUAL ALIGNMENT AND IMAGE INTEGRATION RULES:\n"
                f"We have extracted the following images from the PDF document:\n"
                f"{images_info}\n"
                f"For each concept you extract, check its corresponding page range or topic. "
                f"If a concept perfectly aligns with a visual page/range where one of the listed images exists, "
                f"you MUST explicitly interleave the standard Obsidian link reference syntax (e.g., ![[{example_img}]]) "
                f"within the Pydantic 'content' field exactly where the visual alignment matches the text explanation.\n"
                f"Do not reference any image filename that is not in the list above.\n"
            )
            system_instruction += image_alignment_instruction
            user_prompt += (
                f"\nNOTE: The document contains the following extracted images:\n"
                f"{images_info}\n"
                f"Make sure to interleave the appropriate ![[image_filename.png]] tags inside the 'content' field of "
                f"the notes where they visually/thematically align with the concepts on their respective pages.\n"
            )

        # Content parsing based on provider capability
        if self.provider == "gemini" and ext == ".pdf":
            with open(file_path, "rb") as f:
                doc_bytes = f.read()
            contents_payload = [types.Part.from_bytes(data=doc_bytes, mime_type='application/pdf'), user_prompt]
        else:
            # For Ollama (or Gemini non-PDFs), we must extract the text first
            if ext == ".pdf":
                doc_text = self._parse_pdf_text(file_path)
            elif ext == ".docx":
                doc_text = self._parse_docx(file_path)
            elif ext == ".pptx":
                doc_text = self._parse_pptx(file_path)
            elif ext in [".md", ".txt"]:
                doc_text = self._parse_markdown(file_path)
            else:
                raise ValueError(f"Unsupported format: {ext}")
            
            text_payload = f"DOCUMENT CONTENT:\n{doc_text}\n\n{user_prompt}"
            contents_payload = [text_payload]

        # Execute via selected Provider
        if self.provider == "gemini":
            model_to_use = self.ollama_model if (self.ollama_model and not self.ollama_model.startswith("gemma")) else "gemini-2.5-flash"
            response = self.client.models.generate_content(
                model=model_to_use,
                contents=contents_payload,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.2,
                    response_mime_type="application/json",
                    response_schema=ExtractionResponseSchema,
                ),
            )
            raw_response_text = response.text
            
        elif self.provider == "ollama":
            # Call local Ollama API
            schema = ExtractionResponseSchema.model_json_schema()
            schema_instruction = f"\nYour output must be a JSON object matching this JSON Schema:\n{json.dumps(schema)}"
            ollama_prompt = f"{system_instruction}\n{schema_instruction}\n\n{text_payload}"
            payload = {
                "model": self.ollama_model,
                "prompt": ollama_prompt,
                "format": schema,
                "stream": False,
                "options": {"temperature": 0.2}
            }
            try:
                res = requests.post("http://localhost:11434/api/generate", json=payload)
                if res.status_code != 200:
                    try:
                        err_detail = res.json().get("error", res.text)
                    except Exception:
                        err_detail = res.text
                    raise RuntimeError(f"❌ Ollama API returned status {res.status_code}: {err_detail}")
                raw_response_text = res.json().get("response", "{}")
            except requests.exceptions.ConnectionError:
                raise ConnectionError("❌ Could not connect to Ollama. Is the server running locally (ollama serve)?")

        # Parse output JSON to inject source material dynamically
        try:
            data = json.loads(raw_response_text)
            for note in data.get("notes", []):
                note["source_material"] = source_name
            return json.dumps(data)
        except json.JSONDecodeError:
            print("❌ Model failed to return valid JSON.")
            return '{"notes": []}'