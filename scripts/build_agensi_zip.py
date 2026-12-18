"""Build and validate the multi-file Agensi support-ticket triage skill ZIP."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
import argparse

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "dist" / "support-ticket-triage-analyst.zip"
PACKAGE_FILES = [
    "SKILL.md",
    "reference_categories.md",
    "examples.md",
    "sample_tickets.csv",
    "sample_output.md",
]
MAX_BYTES = 50 * 1024 * 1024


def validate_skill(text: str) -> None:
    if not text.startswith("---\n"):
        raise ValueError("SKILL.md must start with YAML frontmatter.")
    parts = text.split("---", 2)
    if len(parts) != 3:
        raise ValueError("SKILL.md frontmatter is not closed.")
    frontmatter, body = parts[1], parts[2]
    required = ("name:", "description:", "summary:", "version:", "tags:", "keywords:", "use_cases:")
    for field in required:
        if not any(line.strip().startswith(field) for line in frontmatter.splitlines()):
            raise ValueError(f"SKILL.md frontmatter is missing {field[:-1]}.")
    if not body.strip():
        raise ValueError("SKILL.md instructions are empty.")
    if "GEMINI_API_KEY" in text or "OPENAI_API_KEY" in text:
        raise ValueError("Marketplace skill must not require buyers to provide an LLM API key.")
    if len(body) > 18000:
        raise ValueError("SKILL.md is too large; keep the instructions concise.")


def build(output: Path) -> Path:
    for relative in PACKAGE_FILES:
        path = ROOT / relative
        if not path.is_file():
            raise FileNotFoundError(f"Required marketplace package file is missing: {relative}")
        if path.stat().st_size == 0:
            raise ValueError(f"Marketplace package file is empty: {relative}")
    validate_skill((ROOT / "SKILL.md").read_text(encoding="utf-8"))
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        for relative in PACKAGE_FILES:
            archive.write(ROOT / relative, arcname=relative)

    with ZipFile(output, "r") as archive:
        names = archive.namelist()
        if archive.testzip():
            raise ValueError("ZIP integrity check failed.")
        if names != PACKAGE_FILES:
            raise ValueError(f"Unexpected package contents: {names}")
        if output.stat().st_size > MAX_BYTES:
            raise ValueError("Package exceeds Agensi's 50 MB upload limit.")
        validate_skill(archive.read("SKILL.md").decode("utf-8"))
        for relative in PACKAGE_FILES[1:]:
            if not archive.read(relative).strip():
                raise ValueError(f"Packaged reference file is empty: {relative}")
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build and validate the Agensi support-ticket triage ZIP.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    path = build(args.output)
    print(f"Package created and validated: {path}")
    print(f"Files: {', '.join(PACKAGE_FILES)}")
    print(f"Size: {path.stat().st_size:,} bytes")
