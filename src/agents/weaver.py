import os
from datetime import datetime

class ZettelWeaverAgent:
    def __init__(self):
        pass

    def compile_markdown_notes(self, sanitized_payload: dict) -> list:
        """
        Takes verified JSON payloads and transforms them into standard 
        YAML front-matter backed Zettelkasten files.
        """
        print("🕸️ [Agent B - Weaver] Structuring context and generating Wikilink trajectories...")
        compiled_files = []

        notes = sanitized_payload.get("notes", [])
        for note in notes:
            # Build individual front-matter headers dynamically
            markdown_note = (
                f"---\n"
                f"id: \"{note.get('id')}\"\n"
                f"title: \"{note.get('title')}\"\n"
                f"created_at: {datetime.utcnow().isoformat()}Z\n"
                f"discipline: \"{note.get('discipline')}\"\n"
                f"source_material: \"{note.get('source_material', 'UNKNOWN')}\"\n"
                f"tags:\n"
            )
            
            # Append formatted tags cleanly
            for tag in note.get("tags", []):
                clean_tag = tag if tag.startswith("#") else f"#{tag}"
                markdown_note += f"  - \"{clean_tag}\"\n"
                
            markdown_note += (
                f"parent_concept: \"{note.get('parent_concept')}\"\n"
                f"related_concepts:\n"
            )
            
            for related in note.get("related_concepts", []):
                markdown_note += f"  - \"{related}\"\n"
                
            markdown_note += (
                f"safety_clearance: \"{note.get('safety_clearance', 'UNVERIFIED')}\"\n"
                f"evaluation_metric: \"UNVERIFIED\"\n"
                f"---\n\n"
                f"# {note.get('title')}\n\n"
                f"## Core Insight\n{note.get('content')}\n"
            )
            
            # Format filename friendly to obsidian naming structures
            safe_filename = "".join([c for c in note.get('title') if c.isalnum() or c in (' ', '_', '-')]).rstrip()
            filename = f"{safe_filename}.md"
            
            compiled_files.append({
                "filename": filename,
                "body": markdown_note
            })
            
        return compiled_files