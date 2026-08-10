from __future__ import annotations

import os
import re
import sys
from pathlib import Path

APP = Path(os.environ.get("REFERENCE_APP", "_reference/app")).resolve()
GITHUB_URL = "https://github.com/wfazli52"
PLACEHOLDER_EMAIL = "your.email@example.com"
PLACEHOLDER_LINKEDIN = "https://www.linkedin.com/in/your-handle"


def sanitize_source() -> None:
    path = APP / "src" / "data.ts"
    if not path.exists():
        raise SystemExit(f"Missing source data file: {path}")

    text = path.read_text(encoding="utf-8")
    contact_block = '''export const CONTACTS = [
  { num: "01", name: "GitHub", desc: "public code and documentation", href: "https://github.com/wfazli52" },
];'''
    updated, count = re.subn(
        r"export const CONTACTS = \[(?:.|\n)*?\n\];",
        contact_block,
        text,
        count=1,
    )
    if count != 1:
        raise SystemExit("Could not locate CONTACTS block in src/data.ts")

    if PLACEHOLDER_EMAIL in updated or PLACEHOLDER_LINKEDIN in updated:
        raise SystemExit("Placeholder contact details remain in source data")

    path.write_text(updated, encoding="utf-8")


def sanitize_html(path: Path) -> None:
    if not path.exists():
        raise SystemExit(f"Missing HTML output: {path}")

    text = path.read_text(encoding="utf-8")

    text = text.replace(
        "<title>Abdul Fazli · A Specimen Sheet</title>",
        "<title>Abdul Fazli · Data Center & Infrastructure Portfolio</title>",
    )
    text = text.replace(
        '<meta property="og:title" content="Abdul Fazli · A Specimen Sheet" />',
        '<meta property="og:title" content="Abdul Fazli · Data Center & Infrastructure Portfolio" />',
    )
    text = text.replace(
        '<meta name="twitter:title" content="Abdul Fazli · A Specimen Sheet" />',
        '<meta name="twitter:title" content="Abdul Fazli · Data Center & Infrastructure Portfolio" />',
    )

    # Keep structured data limited to verified public links. Do not publish fake
    # contact methods just to make the schema look more complete.
    text = re.sub(r'\n\s*"email":\s*"mailto:your\.email@example\.com",', "", text)
    text = text.replace(
        '"sameAs": [\n      "https://github.com/wfazli52",\n      "https://www.linkedin.com/in/your-handle"\n    ]',
        '"sameAs": [\n      "https://github.com/wfazli52"\n    ]',
    )

    # Remove placeholder links from the slow-load and no-JavaScript fallbacks.
    text = re.sub(
        r'\s*<a href="mailto:your\.email@example\.com">your\.email@example\.com</a>',
        "",
        text,
    )
    text = re.sub(
        r'\s*<a href="https://www\.linkedin\.com/in/your-handle">LinkedIn</a>',
        "",
        text,
    )
    text = text.replace(
        '<p><a href="https://github.com/wfazli52">GitHub</a> · </p>',
        '<p><a href="https://github.com/wfazli52">GitHub</a></p>',
    )
    text = text.replace(
        '<p><a href="https://github.com/wfazli52">GitHub</a> ·  · </p>',
        '<p><a href="https://github.com/wfazli52">GitHub</a></p>',
    )
    text = text.replace(
        'm2.textContent = "Almost there, one more minute. Thanks for hanging on.";',
        'm2.textContent = "The lightweight version is available while the interactive assets finish loading.";',
    )

    if PLACEHOLDER_EMAIL in text or PLACEHOLDER_LINKEDIN in text:
        raise SystemExit(f"Placeholder contact details remain in {path}")

    path.write_text(text, encoding="utf-8")


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in {"source", "dist"}:
        raise SystemExit("Usage: sanitize-portfolio-output.py source|dist")

    if sys.argv[1] == "source":
        sanitize_source()
        return

    dist = APP / "dist"
    sanitize_html(dist / "index.html")


if __name__ == "__main__":
    main()
