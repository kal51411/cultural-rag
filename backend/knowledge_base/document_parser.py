"""
Multi-format Document Parser for Knowledge Base Ingestion.
Parses TXT, MD, HTML, and PDF files into structured sections with headings and references.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import List, Dict, Any, Tuple


@dataclass
class ParsedSection:
    heading: str
    section_ref: str
    content: str


class DocumentParser:
    """Extracts structured sections from source documents."""

    @staticmethod
    def parse(file_path: str | Path) -> List[ParsedSection]:
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        suffix = file_path.suffix.lower()
        if suffix in (".txt", ".md"):
            return DocumentParser._parse_text(file_path)
        elif suffix in (".html", ".htm"):
            return DocumentParser._parse_html(file_path)
        elif suffix == ".pdf":
            return DocumentParser._parse_pdf(file_path)
        else:
            return DocumentParser._parse_text(file_path)

    @staticmethod
    def _parse_text(file_path: Path) -> List[ParsedSection]:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()

        lines = content.splitlines()
        sections: List[ParsedSection] = []
        current_heading = file_path.stem
        current_ref = "General"
        current_lines: List[str] = []

        # Regex for section/article/principle/chapter headers
        sec_pattern = re.compile(
            r"^(#+\s+|Article\s+\d+|Section\s+\d+|Principle\s+\d+|Chapter\s+\d+|Statement\s+\d+)",
            re.IGNORECASE,
        )

        for line in lines:
            line_str = line.strip()
            if sec_pattern.match(line_str) or (line_str.isupper() and 4 < len(line_str) < 60):
                if current_lines:
                    text = "\n".join(current_lines).strip()
                    if text:
                        sections.append(
                            ParsedSection(
                                heading=current_heading,
                                section_ref=current_ref,
                                content=text,
                            )
                        )
                    current_lines = []
                current_heading = re.sub(r"^#+\s*", "", line_str)
                current_ref = current_heading.split(":")[0].strip()
            else:
                current_lines.append(line)

        if current_lines:
            text = "\n".join(current_lines).strip()
            if text:
                sections.append(
                    ParsedSection(
                        heading=current_heading,
                        section_ref=current_ref,
                        content=text,
                    )
                )

        if not sections:
            sections.append(
                ParsedSection(
                    heading=file_path.stem,
                    section_ref="Full Document",
                    content=content.strip(),
                )
            )

        return sections

    @staticmethod
    def _parse_html(file_path: Path) -> List[ParsedSection]:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            raw_html = f.read()

        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(raw_html, "html.parser")
            for elem in soup(["script", "style", "nav", "footer", "header"]):
                elem.extract()
            text = soup.get_text(separator="\n")
        except Exception:
            text = re.sub(r"<style.*?</style>", "", raw_html, flags=re.DOTALL)
            text = re.sub(r"<script.*?</script>", "", text, flags=re.DOTALL)
            text = re.sub(r"<[^>]+>", " ", text)

        cleaned = re.sub(r"\r\n", "\n", text)
        cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
        return [
            ParsedSection(
                heading=file_path.stem,
                section_ref="HTML Body",
                content=cleaned,
            )
        ]

    @staticmethod
    def _parse_pdf(file_path: Path) -> List[ParsedSection]:
        text = ""
        try:
            import pypdf
            reader = pypdf.PdfReader(str(file_path))
            for page in reader.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n\n"
        except Exception as e:
            text = f"[PDF Parsing error: {e}]"

        cleaned = re.sub(r"\r\n", "\n", text)
        cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
        return [
            ParsedSection(
                heading=file_path.stem,
                section_ref="PDF Document",
                content=cleaned,
            )
        ]
