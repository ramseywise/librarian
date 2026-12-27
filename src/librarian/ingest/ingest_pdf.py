"""Extract text from research PDFs in Dropbox → raw/pdfs/

Usage:
    uv run librarian ingest pdf                    # all PDFs in DROPBOX_PDF_PATH
    uv run librarian ingest pdf --pdf path/to/file.pdf  # single PDF
    uv run librarian ingest pdf --dry-run
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pdfplumber
import structlog
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

from librarian.config import get_settings
from librarian.ingest.base import ScraperBase

load_dotenv()
log = structlog.get_logger()

RAW_PDFS = get_settings().raw_dir / "pdfs"


class Settings(BaseSettings):
    dropbox_pdf_path: Path = Path("~/Dropbox/research-pdfs").expanduser()


class NoTextError(RuntimeError):
    """The PDF has no extractable text on any page (a scan); nothing was written."""


def extract_pdf(pdf_path: Path, out_dir: Path) -> Path:
    """Extract text from a PDF and write to raw/pdfs/<stem>.md.

    Pages with no text are listed in the frontmatter (`empty_pages`). A PDF with no text at all
    raises `NoTextError` and writes nothing.
    """
    log.info("extracting_pdf", source=str(pdf_path))

    pages: list[str] = []
    empty: list[int] = []
    with pdfplumber.open(pdf_path) as pdf:
        total = len(pdf.pages)
        for i, page in enumerate(pdf.pages, 1):
            text = page.extract_text() or ""
            if text.strip():
                pages.append(f"<!-- Page {i} -->\n{text}")
            else:
                empty.append(i)

    if not pages:
        log.error("pdf_has_no_text", source=str(pdf_path), total_pages=total, empty_pages=empty)
        raise NoTextError(f"{pdf_path}: no extractable text on any of {total} pages (scanned?)")

    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{pdf_path.stem}.md"
    frontmatter = f"---\ntotal_pages: {total}\nempty_pages: {empty}\n---\n\n"
    content = (
        frontmatter
        + f"# {pdf_path.stem}\n\n**Source:** {pdf_path}\n\n---\n\n"
        + "\n\n---\n\n".join(pages)
    )
    out_path.write_text(content, encoding="utf-8")
    log.info(
        "extracted_pdf",
        total_pages=total,
        kept_pages=len(pages),
        empty_pages=empty,
        dest=str(out_path),
    )
    return out_path


class PdfScraper(ScraperBase):
    source_name = "ingest-pdf"
    output_dir = RAW_PDFS

    def __init__(self, pdf: Path | None = None) -> None:
        self._pdf = pdf  # single-file override; None = scan all

    def run(self, dry_run: bool = False) -> list[Path]:
        settings = Settings()
        if self._pdf is not None:
            pdfs = [self._pdf]
        else:
            pdfs = list(settings.dropbox_pdf_path.glob("**/*.pdf"))
            log.info("found_pdfs", count=len(pdfs), source=str(settings.dropbox_pdf_path))

        written: list[Path] = []
        failed: list[Path] = []
        for pdf in pdfs:
            if dry_run:
                out_path = self.output_dir / f"{pdf.stem}.md"
                print(f"  [would extract] {pdf} → {out_path}")
                written.append(out_path)
                continue
            try:
                out = extract_pdf(pdf, self.output_dir)
                written.append(out)
            except NoTextError as exc:
                log.error("pdf_has_no_text", path=str(pdf))
                print(f"error: {exc}", file=sys.stderr)
                failed.append(pdf)
            except Exception:
                log.exception("pdf_extraction_failed", path=str(pdf))

        log.info("extraction_complete", count=len(written))
        if not dry_run:
            print(f"\nExtracted {len(written)} PDFs to {self.output_dir}/")
            print("Run /ingest raw/pdfs/ in Claude Code to compile into wiki.")

        if failed:
            names = ", ".join(str(p) for p in failed)
            print(f"error: no text extracted from: {names}", file=sys.stderr)
            sys.exit(1)
        return written

    @classmethod
    def _add_args(cls, parser: argparse.ArgumentParser) -> None:
        parser.add_argument(
            "--pdf",
            type=Path,
            default=None,
            metavar="PATH",
            help="Single PDF to extract (default: all PDFs in DROPBOX_PDF_PATH)",
        )

    @classmethod
    def _from_args(cls, args: argparse.Namespace) -> PdfScraper:
        return cls(pdf=args.pdf)


def main(argv: list[str] | None = None) -> None:
    PdfScraper.cli(description="Extract text from research PDFs → raw/pdfs/", argv=argv)


if __name__ == "__main__":
    main()
