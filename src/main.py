import os
import sys
import argparse
from dotenv import load_dotenv

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from agents.extractor import MultimodalExtractorAgent
from security.sanitizer import ZeroTrustSanitizer
from agents.weaver import ZettelWeaverAgent
from tools.file_writer import LocalVaultFileWriter
from evaluation.judge import ZettelEvaluationJudge

load_dotenv()

def run_pipeline(file_path: str, vault_path: str, provider: str, model_name: str):
    if not os.path.exists(file_path):
        print(f"❌ Error: Target file path does not exist at '{file_path}'")
        sys.exit(1)

    source_display_name = os.path.basename(file_path)
    
    # Print clean, structured layout banners using emojis
    print("\n" + "🔮" * 30)
    print(f"🚀 [PIPELINE RUN] INGESTING: {source_display_name.upper()}")
    print(f"⚙️ [CONFIGURATION] Provider: {provider.upper()} | Model: {model_name} | Vault: {vault_path}")
    print("🔮" * 30 + "\n")

    # Initialize components with our multi-model router
    extractor = MultimodalExtractorAgent(
        vault_path=vault_path, 
        provider=provider, 
        ollama_model=model_name
    )
    sanitizer = ZeroTrustSanitizer(
        provider=provider, 
        ollama_model=model_name
    )
    weaver = ZettelWeaverAgent()
    writer = LocalVaultFileWriter(vault_path=vault_path)
    judge = ZettelEvaluationJudge(
        provider=provider, 
        ollama_model=model_name
    )

    # 1. Multi-Format Context Ingestion and Extraction
    try:
        raw_json_payload = extractor.extract_file_to_zettel_json(file_path, source_display_name)
    except Exception as e:
        print(f"❌ Pipeline halted during file conversion/extraction: {e}")
        return

    # 2. Context Hygiene Filter Check
    try:
        sanitized_json = sanitizer.clear_payload(raw_json_payload)
    except PermissionError as security_err:
        print(f"\n🛑 [SECURITY BLOCK] {security_err}")
        return

    # 3. Compile Structural Markdown Elements
    notes_to_write = weaver.compile_markdown_notes(sanitized_json)

    # 4. Evaluation Review & Local Storage Commit
    print(f"\n📝 Processing {len(notes_to_write)} validated entries...")
    for note in notes_to_write:
        filename = note["filename"]
        body = note["body"]

        scorecard = judge.evaluate_note(body)
        
        updated_body = body.replace(
            'evaluation_metric: "UNVERIFIED"', 
            f'evaluation_metric: "PASSED (Atomicity: {scorecard["atomicity_score"]}, Links: {scorecard["link_density_score"]})"'
        )
        
        writer.write_note(filename, updated_body)
        
        print(f"⚖️ [Audit Metrics for {filename}]:")
        print(f"   - Atomicity Score: {scorecard['atomicity_score']}")
        print(f"   - Link Density Score: {scorecard['link_density_score']}")
        print(f"   - Reason: {scorecard['reasoning']}\n")

    print("✨" * 30)
    print("🎉 FILE INGESTION LIFECYCLE COMPLETED SUCCESSFULLY!")
    print(f"📂 Outputs committed to vault: {vault_path}")
    print("✨" * 30 + "\n")

def main():
    parser = argparse.ArgumentParser(
        description=(
            "======================================================================\n"
            "              Obsidian Zettelkasten Ingestion Pipeline CLI            \n"
            "   Ingests multi-format assets, extracts atomic conceptual notes,     \n"
            "   validates context security, and runs automated LLM-as-Judge audits.\n"
            "======================================================================"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "--input", "-i",
        required=True,
        help="Path to the input ingestion asset (e.g. PDF, DOCX, PPTX, MD, TXT)."
    )
    parser.add_argument(
        "--vault", "-v",
        default="sandbox_vault",
        help="Path to the output sandbox Obsidian vault directory (default: 'sandbox_vault')."
    )
    parser.add_argument(
        "--provider", "-p",
        choices=["gemini", "ollama"],
        default="ollama",
        help="LLM platform selection: 'gemini' or 'ollama' (default: 'ollama')."
    )
    parser.add_argument(
        "--model", "-m",
        default="gemma4",
        help="Model name variant to use on the provider platform (default: 'gemma4')."
    )

    args = parser.parse_args()
    
    run_pipeline(
        file_path=args.input,
        vault_path=args.vault,
        provider=args.provider,
        model_name=args.model
    )

if __name__ == "__main__":
    main()