#!/usr/bin/env python3
"""T-205: report names of analysed third-party projects in shipped kit files."""
import argparse
import base64
import bisect
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTICE = "THIRD-PARTY-NOTICES.md"

_ENCODED_TERMS = (
    "RHVja3k=", "VUVGTi1EdWNreQ==", "RHVja3lPUw==", "dGlnZXJsZXNzLWxhYnM=",
    "YXV0b2hhcm5lc3M=", "dWVmbi1tY3Atc2VydmVy", "S2lyQ2h1dmFrb3Y=",
    "ZnJlZWxsbWFwaQ==", "Y2xhdWRlLWNvZGUtcm91dGVy", "T21uaVJvdXRl",
    "Um91dGVMTE0=", "ZnJlZS1jbGF1ZGUtY29kZQ==", "VUVGTi1UT09MQkVMVA==",
    "Q0w0UjFUNFM=", "aW1wZWNjYWJsZQ==", "YXdlc29tZS1nYW1lZGV2",
    "c2FrdXJhaQ==", "b3BlbmNvZGUgc2Nhbg==", "Um9kaW4=", "VHJpcG8=",
    "TWVzaHk=", "TWlkam91cm5leQ==", "Rmx1eA==", "SWRlb2dyYW0=",
)

_TERM_ALIASES = {
    "dGlnZXJsZXNzLWxhYnM=": "YXV0b2hhcm5lc3M=",
    "S2lyQ2h1dmFrb3Y=": "dWVmbi1tY3Atc2VydmVy",
}

_LICENCES = {
    "YXV0b2hhcm5lc3M=": "MIT",
    "dWVmbi1tY3Atc2VydmVy": "MIT",
    "ZnJlZWxsbWFwaQ==": "MIT",
    "Y2xhdWRlLWNvZGUtcm91dGVy": "MIT",
    "T21uaVJvdXRl": "MIT",
    "Um91dGVMTE0=": "Apache-2.0",
    "ZnJlZS1jbGF1ZGUtY29kZQ==": "AGPL-3.0",
}

TEXT_EXTENSIONS = frozenset({
    ".py", ".md", ".html", ".json", ".jsonl", ".js", ".ps1", ".cmd",
    ".txt", ".yaml", ".yml", ".toml", ".css", ".xml", ".csv",
})
SKIP_DIRS = frozenset({
    ".git", ".par", "plan", "logs", "_to_delete", "Claude outputs", "node_modules", "local-evidence", "data",
    "__pycache__", ".pytest_cache",
    "_private",  # T-716: git-ignored (.gitignore: _private/), never published: backups and local notes, not shipped files
})


def decode(term):
    return base64.b64decode(term).decode("utf-8")


def canonical(term):
    return _TERM_ALIASES.get(term, term)


def build_patterns():
    patterns = {}
    for term in _ENCODED_TERMS:
        body = re.escape(decode(term)).replace(r"\ ", r"\s+")
        patterns[term] = re.compile(r"(?i)(?<![A-Za-z0-9_-])" + body + r"(?![A-Za-z0-9])")
    return patterns


PATTERNS = build_patterns()


def iter_files(root):
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts[:-1]):
            continue
        if path.suffix.lower() not in TEXT_EXTENSIONS:
            continue
        yield path, rel.as_posix()


def scan(root=ROOT):
    root = Path(root)
    hits = []
    files = 0
    for path, rel in iter_files(root):
        files += 1
        text = path.read_text(encoding="utf-8", errors="replace")
        starts = [0]
        starts.extend(m.end() for m in re.finditer(r"\n", text))
        for term, pattern in PATTERNS.items():
            for match in pattern.finditer(text):
                line = bisect.bisect_right(starts, match.start())
                col = match.start() - starts[line - 1] + 1
                if rel == NOTICE and canonical(term) in _LICENCES:
                    continue
                hits.append({
                    "file": rel,
                    "line": line,
                    "column": col,
                    "term": decode(term),
                })
    exceptions = [
        {"file": NOTICE, "name": decode(term), "licence": licence}
        for term, licence in _LICENCES.items()
    ]
    exceptions.sort(key=lambda item: item["name"].lower())
    return {
        "deny_terms": len(PATTERNS),
        "files_scanned": files,
        "hits": sorted(hits, key=lambda item: (item["file"], item["line"], item["column"])),
        "licence_exceptions": exceptions,
    }


def render(report):
    lines = [
        "deny list: %d terms" % report["deny_terms"],
        "files scanned: %d" % report["files_scanned"],
        "hits: %d" % len(report["hits"]),
    ]
    for hit in report["hits"]:
        lines.append("  %s:%d:%d %s" % (hit["file"], hit["line"], hit["column"], hit["term"]))
    allowed = "; ".join(
        "%s = %s" % (item["name"], item["licence"])
        for item in report["licence_exceptions"]
    )
    lines.append("licence exceptions (only %s): %s" % (NOTICE, allowed))
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=str(ROOT))
    parser.add_argument("--json", action="store_true", help="print the full JSON report")
    args = parser.parse_args()
    report = scan(args.root)
    print(json.dumps(report, ensure_ascii=False, indent=2) if args.json else render(report))
    return 1 if report["hits"] else 0


if __name__ == "__main__":
    sys.exit(main())
