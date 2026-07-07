import json
import yaml
import time
import requests
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

class AuditScorecard(BaseModel):
    atomicity_score: float = Field(description="Score from 0.0 to 1.0 based on core concept isolation.")
    link_density_score: float = Field(description="Score from 0.0 to 1.0 based on structural link quality.")
    spec_adherence_score: float = Field(description="Score from 0.0 to 1.0 based on metadata layout verification.")
    reasoning: str = Field(description="A brief engineering justification for the assigned scores.")

class ZettelEvaluationJudge:
    def __init__(self, rubric_path: str = "src/evaluation/rubric.yaml", provider: str = "gemini", ollama_model: str = "gemma2"):
        self.provider = provider.lower()
        self.ollama_model = ollama_model
        
        if self.provider == "gemini":
            self.client = genai.Client()
            
        with open(rubric_path, 'r') as file:
            self.rubric = yaml.safe_load(file)

    def evaluate_note(self, note_content: str) -> dict:
        """Audits a generated Zettelkasten note against our reference rubric."""
        print("⚖️ [Feature 4 - Judge] Running automated LLM-as-Judge validation suite...")

        schema = AuditScorecard.model_json_schema()
        schema_instruction = f"\nYour output must be a JSON object matching this JSON Schema:\n{json.dumps(schema)}"

        eval_prompt = (
            f"You are an elite QA Automation Judge specialized in Knowledge Graph architectures.\n"
            f"Evaluate the following markdown note strictly against this grading rubric:\n"
            f"{yaml.dump(self.rubric)}\n\n"
            f"--- START NOTE CONTENT ---\n{note_content}\n--- END NOTE CONTENT ---\n\n"
            f"Compute the scores and output them matching the structured JSON format exactly."
            f"{schema_instruction}"
        )

        max_retries = 3
        retry_delay = 5
        for attempt in range(max_retries):
            try:
                if self.provider == "gemini":
                    response = self.client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=eval_prompt,
                        config=types.GenerateContentConfig(
                            temperature=0.1,
                            response_mime_type="application/json",
                            response_schema=AuditScorecard
                        )
                    )
                    return json.loads(response.text)
                elif self.provider == "ollama":
                    payload = {
                        "model": self.ollama_model,
                        "prompt": eval_prompt,
                        "format": schema,
                        "stream": False,
                        "options": {"temperature": 0.1}
                    }
                    res = requests.post("http://localhost:11434/api/generate", json=payload)
                    if res.status_code != 200:
                        try:
                            err_detail = res.json().get("error", res.text)
                        except Exception:
                            err_detail = res.text
                        raise RuntimeError(f"❌ Ollama API returned status {res.status_code}: {err_detail}")
                    return json.loads(res.json().get("response", "{}"))
                else:
                    raise ValueError(f"Unknown provider: {self.provider}")
            except Exception as e:
                err_str = str(e)
                if attempt < max_retries - 1 and ("429" in err_str or "RESOURCE_EXHAUSTED" in err_str or "quota" in err_str.lower()):
                    print(f"⚠️ [Judge] Rate limited (429). Retrying in {retry_delay}s (Attempt {attempt + 1}/{max_retries})...")
                    time.sleep(retry_delay)
                    retry_delay *= 2
                    continue
                print(f"❌ [Judge Error] Evaluation execution failed: {e}")
                return {"atomicity_score": 0, "link_density_score": 0, "spec_adherence_score": 0, "reasoning": err_str}