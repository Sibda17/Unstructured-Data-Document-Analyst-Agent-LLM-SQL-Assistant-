"""Build and validate a marketplace ZIP with SKILL.md at the archive root."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
import argparse

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "dist" / "document-analyst-agent.zip"
INCLUDE = [
    "SKILL.md", "README.md", "requirements.txt", "main.py",
    "src/__init__.py", "src/db_manager.py", "src/extractor.py",
    "src/text_to_sql.py", "src/visualizer.py",
    "data/raw_documents.json",
]
REQUIRED_SKILL_FIELDS = ("name:", "description:")


def validate_skill(text: str) -> None:
    if not text.startswith("---\n"):
        raise ValueError("SKILL.md must start with YAML frontmatter.")
    try:
        _, frontmatter, body = text.split("---", 2)
    except ValueError as exc:
        raise ValueError("SKILL.md frontmatter is not closed.") from exc
    for field in REQUIRED_SKILL_FIELDS:
        if not any(line.strip().startswith(field) for line in frontmatter.splitlines()):
            raise ValueError(f"SKILL.md frontmatter is missing {field[:-1]}.")
    if not body.strip():
        raise ValueError("SKILL.md instructions are empty.")


def build(output: Path) -> Path:
    skill = ROOT / "SKILL.md"
    if not skill.is_file():
        raise FileNotFoundError("SKILL.md is missing from the repository root.")
    validate_skill(skill.read_text(encoding="utf-8"))
    missing = [name for name in INCLUDE if not (ROOT / name).is_file()]
    if missing:
        raise FileNotFoundError("Required package files missing: " + ", ".join(missing))

    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        for name in INCLUDE:
            archive.write(ROOT / name, arcname=name)

    with ZipFile(output, "r") as archive:
        names = archive.namelist()
        bad = archive.testzip()
        if bad:
            raise ValueError(f"ZIP integrity check failed at {bad}.")
        if "SKILL.md" not in names or names[0] != "SKILL.md":
            raise ValueError("SKILL.md must be at the ZIP root and listed first.")
        if output.stat().st_size > 50 * 1024 * 1024:
            raise ValueError("Package exceeds Agensi's 50 MB upload limit.")
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build and validate Agensi skill ZIP.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    path = build(args.output)
    print(f"Package created and validated: {path}")
    print(f"Size: {path.stat().st_size:,} bytes")
