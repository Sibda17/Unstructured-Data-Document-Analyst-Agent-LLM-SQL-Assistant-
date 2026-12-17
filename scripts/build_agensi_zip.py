"""Build and validate the Agensi skill ZIP.

Agensi delivers text files to the buyer's agent and runs bundled scripts in
isolated temporary files. This listing therefore ships the self-contained
SKILL.md only; the separate multi-file Gemini application remains on GitHub.
"""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
import argparse

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "dist" / "support-ticket-document-analyst.zip"
PACKAGE_FILES = ["SKILL.md"]
MAX_BYTES = 50 * 1024 * 1024


def validate_skill(text: str) -> None:
    if not text.startswith("---\n"):
        raise ValueError("SKILL.md must start with YAML frontmatter.")
    parts = text.split("---", 2)
    if len(parts) != 3:
        raise ValueError("SKILL.md frontmatter is not closed.")
    frontmatter, body = parts[1], parts[2]
    for field in ("name:", "description:", "summary:", "version:", "tags:", "keywords:", "use_cases:"):
        if not any(line.strip().startswith(field) for line in frontmatter.splitlines()):
            raise ValueError(f"SKILL.md frontmatter is missing {field[:-1]}.")
    if not body.strip():
        raise ValueError("SKILL.md instructions are empty.")
    if "GEMINI_API_KEY" in text or "OPENAI_API_KEY" in text:
        raise ValueError("Marketplace skill must not require buyers to provide an LLM API key.")
    if len(body) > 18000:
        raise ValueError("SKILL.md is too large; keep the instructions concise.")


def build(output: Path) -> Path:
    skill = ROOT / "SKILL.md"
    if not skill.is_file():
        raise FileNotFoundError("SKILL.md is missing from the repository root.")
    validate_skill(skill.read_text(encoding="utf-8"))
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        archive.write(skill, arcname="SKILL.md")

    with ZipFile(output, "r") as archive:
        names = archive.namelist()
        if archive.testzip():
            raise ValueError("ZIP integrity check failed.")
        if names != ["SKILL.md"]:
            raise ValueError("The marketplace package must contain only root-level SKILL.md.")
        if output.stat().st_size > MAX_BYTES:
            raise ValueError("Package exceeds Agensi's 50 MB upload limit.")
        packaged = archive.read("SKILL.md").decode("utf-8")
        validate_skill(packaged)
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build and validate the Agensi skill ZIP.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    path = build(args.output)
    print(f"Package created and validated: {path}")
    print(f"Files: {', '.join(PACKAGE_FILES)}")
    print(f"Size: {path.stat().st_size:,} bytes")
