import os

class LocalVaultFileWriter:
    def __init__(self, vault_path: str = "sandbox_vault"):
        self.vault_path = vault_path
        if not os.path.exists(self.vault_path):
            os.makedirs(self.vault_path)

    def write_note(self, filename: str, content: str) -> str:
        """Physically commits a processed note string to the local sandbox file system."""
        safe_path = os.path.join(self.vault_path, filename)
        with open(safe_path, "w", encoding="utf-8") as file:
            file.write(content)
        print(f"💾 [Tool - File Writer] Successfully committed note to vault: {safe_path}")
        return safe_path