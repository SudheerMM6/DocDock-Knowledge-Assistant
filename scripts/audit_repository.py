from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXT_SUFFIXES = {".md", ".py", ".ts", ".tsx", ".mjs", ".json", ".yml", ".yaml", ".txt", ".ini"}
EXACT_FALLBACK = "I don’t know based on the available support documents."
EXACT_DISCLAIMER = (
    "This is a synthetic portfolio/demo system. It is not real clinic software, "
    "not medical advice, and not suitable for real patient decision-making."
)

SECRET_PATTERNS = {
    "private_key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "openai_key": re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"),
    "assigned_secret": re.compile(
        r"(?i)\b(?:api[_-]?key|secret[_-]?key|access[_-]?token)\b\s*[:=]\s*"
        r"[\"'][A-Za-z0-9_./+=-]{12,}[\"']"
    ),
}
EMAIL_PATTERN = re.compile(r"\b[A-Z0-9._%+-]+@([A-Z0-9.-]+\.[A-Z]{2,})\b", re.IGNORECASE)
PHONE_PATTERN = re.compile(
    r"(?<!\d)(?:\+?\d{1,3}[-. ]?)?\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}(?!\d)"
)
ADDRESS_PATTERN = re.compile(
    r"\b\d{1,5}\s+[A-Za-z][A-Za-z .-]+\s+"
    r"(?:Street|Road|Avenue|Lane|Boulevard|St|Rd|Ave|Ln|Blvd)\b",
    re.IGNORECASE,
)
FAKE_CLAIM_PATTERNS = {
    "compliance_claim": re.compile(r"\bHIPAA[ -]compliant\b", re.IGNORECASE),
    "user_count_claim": re.compile(
        r"\b\d[\d,]*\+?\s+(?:users|patients|clinics|customers)\b",
        re.IGNORECASE,
    ),
    "uptime_claim": re.compile(r"\b\d{2,3}(?:\.\d+)?%\s+uptime\b", re.IGNORECASE),
    "testimonial_claim": re.compile(r"\bcustomer testimonial\b", re.IGNORECASE),
    "real_data_claim": re.compile(
        r"\buses? real (?:patient|clinic|prescription|appointment) (?:data|records?)\b",
        re.IGNORECASE,
    ),
}


def tracked_files() -> list[Path]:
    result = subprocess.run(
        ["git", "ls-files"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    return [ROOT / line for line in result.stdout.splitlines() if line]


def audit() -> dict[str, object]:
    files = tracked_files()
    failures: list[str] = []
    scanned = 0
    corrupted_fallback_prefixes = ("I don" + chr(0x00E2), "I don" + chr(0x00C3))
    for path in files:
        relative = path.relative_to(ROOT).as_posix()
        if relative == ".env" or (
            relative.startswith(".env.") and relative != ".env.example"
        ):
            failures.append(f"committed environment file: {relative}")
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        scanned += 1
        for name, pattern in SECRET_PATTERNS.items():
            if pattern.search(text):
                failures.append(f"{relative}: secret pattern {name}")
        for match in EMAIL_PATTERN.finditer(text):
            if match.group(1).lower() != "example.com":
                failures.append(f"{relative}: non-reserved email domain")
        if PHONE_PATTERN.search(text):
            failures.append(f"{relative}: phone-like value")
        if ADDRESS_PATTERN.search(text):
            failures.append(f"{relative}: street-address-like value")
        for name, pattern in FAKE_CLAIM_PATTERNS.items():
            if pattern.search(text):
                failures.append(f"{relative}: fake-claim pattern {name}")
        if "I don" in text and "available support documents" in text:
            if any(prefix in text for prefix in corrupted_fallback_prefixes):
                failures.append(f"{relative}: fallback encoding corruption")

    clinic_dir = ROOT / "data" / "clinic_docs"
    manifest = json.loads((clinic_dir / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("organization_status") != "fictional":
        failures.append("clinic manifest must mark its organization fictional")
    for entry in manifest.get("documents", []):
        path = clinic_dir / entry["path"]
        if "synthetic" not in path.read_text(encoding="utf-8").lower():
            failures.append(f"{path.relative_to(ROOT)}: missing synthetic label")

    config_text = (ROOT / "backend" / "app" / "core" / "config.py").read_text(encoding="utf-8")
    if EXACT_FALLBACK not in config_text:
        failures.append("runtime fallback contract is missing")
    readme_text = (ROOT / "README.md").read_text(encoding="utf-8")
    if EXACT_DISCLAIMER not in readme_text:
        failures.append("README synthetic-system disclaimer is missing")
    if any(path.relative_to(ROOT).as_posix().startswith("data/support_docs/") for path in files):
        failures.append("legacy support corpus files are still tracked")

    return {
        "status": "pass" if not failures else "fail",
        "tracked_files": len(files),
        "text_files_scanned": scanned,
        "failures": failures,
    }


def main() -> int:
    result = audit()
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
