"""PDF extraction records empty pages and refuses a file with no text at all."""

from __future__ import annotations

from pathlib import Path

import pytest

from librarian.ingest import ingest_pdf

_FONT = "<< /Font << /F1 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> >> >>"


def _pdf(path: Path, pages: list[str]) -> Path:
    """A minimal handwritten PDF: one page per entry, `""` for a blank page."""
    kids = " ".join(f"{3 + 2 * i} 0 R" for i in range(len(pages)))
    objs: list[bytes] = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        f"<< /Type /Pages /Kids [{kids}] /Count {len(pages)} >>".encode(),
    ]
    for i, text in enumerate(pages):
        objs.append(
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 200] "
            f"/Contents {4 + 2 * i} 0 R /Resources {_FONT} >>".encode()
        )
        stream = f"BT /F1 18 Tf 20 100 Td ({text}) Tj ET".encode() if text else b""
        objs.append(b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream")
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for n, body in enumerate(objs, 1):
        offsets.append(len(out))
        out += f"{n} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    for off in offsets:
        out += f"{off:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    path.write_bytes(bytes(out))
    return path


def test_a_blank_page_is_recorded_in_the_frontmatter(tmp_path: Path) -> None:
    pdf = _pdf(tmp_path / "doc.pdf", ["alpha", "", "gamma"])
    text = ingest_pdf.extract_pdf(pdf, tmp_path / "out").read_text()
    assert text.startswith("---\n")
    assert "total_pages: 3" in text
    assert "empty_pages: [2]" in text
    assert "alpha" in text and "gamma" in text


def test_a_full_pdf_records_no_empty_pages(tmp_path: Path) -> None:
    pdf = _pdf(tmp_path / "doc.pdf", ["alpha", "beta"])
    text = ingest_pdf.extract_pdf(pdf, tmp_path / "out").read_text()
    assert "empty_pages: []" in text


def test_an_all_blank_pdf_writes_nothing(tmp_path: Path) -> None:
    pdf = _pdf(tmp_path / "scan.pdf", ["", ""])
    with pytest.raises(ingest_pdf.NoTextError, match=r"scan\.pdf"):
        ingest_pdf.extract_pdf(pdf, tmp_path / "out")
    assert not (tmp_path / "out" / "scan.md").exists()


def test_the_cli_exits_non_zero_and_names_the_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    pdf = _pdf(tmp_path / "scan.pdf", [""])
    monkeypatch.setattr(ingest_pdf.PdfScraper, "output_dir", tmp_path / "out")
    with pytest.raises(SystemExit) as exc:
        ingest_pdf.main(["--pdf", str(pdf)])
    assert exc.value.code not in (0, None)
    assert "scan.pdf" in capsys.readouterr().err
    assert not (tmp_path / "out" / "scan.md").exists()
