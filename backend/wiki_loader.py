"""
Loads all wiki pages from the wiki/ directory into a single string
for use as the chatbot's knowledge base in the system prompt.
"""
from pathlib import Path

WIKI_DIR = Path(__file__).parent.parent / "wiki"

# These system pages add noise to the knowledge base — exclude them
EXCLUDE = {"log.md"}


def load_wiki() -> str:
    """Read all wiki markdown files and concatenate them into one string."""
    pages = []
    for path in sorted(WIKI_DIR.glob("*.md")):
        if path.name in EXCLUDE:
            continue
        content = path.read_text(encoding="utf-8")
        pages.append(f"=== PAGE: {path.stem} ===\n{content}")

    return "\n\n".join(pages)
