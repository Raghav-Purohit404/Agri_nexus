"""Minimal single-page PDF generator for stake-out instructions."""

from __future__ import annotations


def _pdf_escape(value: str) -> bytes:
    text = value.encode("latin-1", errors="replace").decode("latin-1")
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)").encode("latin-1")


def create_stakeout_pdf(plot_name: str, lines: list[str]) -> bytes:
    """Return a standards-shaped PDF byte string without a runtime dependency."""
    text_commands = [b"BT", b"/F1 12 Tf", b"50 790 Td", b"(Stake-out sheet: " + _pdf_escape(plot_name) + b") Tj"]
    for line in lines:
        text_commands.extend([b"0 -20 Td", b"(" + _pdf_escape(line) + b") Tj"])
    text_commands.append(b"ET")
    stream = b"\n".join(text_commands)
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
    ]
    output = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for index, obj in enumerate(objects, start=1):
        offsets.append(len(output))
        output.extend(f"{index} 0 obj\n".encode() + obj + b"\nendobj\n")
    xref_offset = len(output)
    output.extend(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode())
    for offset in offsets[1:]:
        output.extend(f"{offset:010d} 00000 n \n".encode())
    output.extend(f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n".encode())
    return bytes(output)
