from pathlib import Path


def load_text_file(path: Path) -> tuple[str, str]:
    text = path.read_text(encoding="utf-8")
    title = path.stem.replace("-", " ").replace("_", " ").title()
    return title, text
