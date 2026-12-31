"""Conservative local scan for common secrets and private-data paths."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
SECRET_PATTERNS = {
    "GitHub token": re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{30,})\b"),
    "AWS access key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "OpenAI-style API key": re.compile(r"\bsk-[A-Za-z0-9_-]{24,}\b"),
    "private key header": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
}
PRIVATE_PATH_PARTS = {
    ".env", "attempt-log", "learner-profile", "personal-notes",
    "private-notes", "performance-log", "user-profile",
}
PRIVATE_FIELD_PATTERN = re.compile(
    r"(?im)^\s*(?:api_key|access_token|refresh_token|password|"
    r"date_of_birth|phone_number|personal_email)\s*[:=]"
)


def scan(root=ROOT):
    findings = []
    for path in root.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        lowered = str(path.relative_to(root)).lower()
        if any(part in lowered for part in PRIVATE_PATH_PARTS):
            findings.append((str(path), "private-data path"))
            continue
        try:
            data = path.read_bytes()
            if b"\x00" in data[:8192]:
                continue
            content = data.decode("utf-8", errors="ignore")
        except OSError:
            continue
        for label, pattern in SECRET_PATTERNS.items():
            if pattern.search(content):
                findings.append((str(path), label))
        if PRIVATE_FIELD_PATTERN.search(content):
            findings.append((str(path), "private or secret field"))
    return findings


def main():
    findings = scan()
    if findings:
        for path, reason in findings:
            print(f"Potential boundary violation: {path}: {reason}", file=sys.stderr)
        return 1
    print("Public boundary scan passed (heuristic scan; not a security guarantee).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
