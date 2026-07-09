#!/usr/bin/env python3

from __future__ import annotations

import os
import sys
from pathlib import Path


PDF_INFO_URI = "pdf://pdf/query/info"
FORBIDDEN_PREFIXES = (
    "kvm://",
    "fs://",
    "browser://",
    "http-check://",
    "router://",
    "mqtt://",
    "github://",
)


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def ensure_sample_pdf(path: str | os.PathLike[str]) -> Path:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        return out

    try:
        from reportlab.lib.pagesizes import letter  # type: ignore
        from reportlab.pdfgen import canvas  # type: ignore

        pdf = canvas.Canvas(str(out), pagesize=letter)
        pdf.drawString(72, 720, "urirun connector pdf smoke")
        pdf.showPage()
        pdf.save()
        return out
    except ImportError:
        pass

    # Minimal one-page PDF fallback for CI environments without reportlab.
    content = b"BT /F1 12 Tf 20 100 Td (urirun pdf smoke) Tj ET"
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] "
            b"/Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>"
        ),
        b"<< /Length " + str(len(content)).encode("ascii") + b" >>\nstream\n" + content + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    data = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for index, obj in enumerate(objects, start=1):
        offsets.append(len(data))
        data.extend(f"{index} 0 obj\n".encode("ascii"))
        data.extend(obj)
        data.extend(b"\nendobj\n")
    xref = len(data)
    data.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    data.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        data.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    data.extend(
        (
            f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref}\n%%EOF\n"
        ).encode("ascii")
    )
    out.write_bytes(data)
    return out


def _route_value(response: dict) -> dict:
    result = response.get("result")
    value = result.get("value", result) if isinstance(result, dict) else result
    if not isinstance(value, dict):
        fail(f"Response does not contain a dict result value: {response!r}")
    return value


def main() -> None:
    from urirun_llm_runtime import Executor

    node_url = os.environ.get("URIRUN_NODE_URL", "http://127.0.0.1:18765")
    pdf_path = os.environ.get("PDF_SMOKE_PATH")
    if not pdf_path:
        fail("PDF_SMOKE_PATH is required")
    sample_pdf = ensure_sample_pdf(pdf_path)

    executor = Executor(node_url)

    health = executor.health()
    if not isinstance(health, dict):
        fail(f"/health returned non-dict response: {health!r}")

    routes = executor.routes()
    if PDF_INFO_URI not in routes:
        fail(f"{PDF_INFO_URI} is missing from /routes. Routes: {routes!r}")

    unexpected = [route for route in routes if route.startswith(FORBIDDEN_PREFIXES)]
    if unexpected:
        fail(f"Unexpected non-PDF connector routes found: {unexpected!r}")

    response = executor.execute(PDF_INFO_URI, {"pdf_path": str(sample_pdf)})
    if not isinstance(response, dict):
        fail(f"Executor returned non-dict response: {response!r}")
    if response.get("ok") is not True:
        fail(f"Executor returned failed response: {response!r}")

    value = _route_value(response)
    if value.get("ok") is not True:
        fail(f"PDF info route returned failed response: {response!r}")
    if value.get("connector") != "pdf":
        fail(f"PDF info route returned wrong connector: {response!r}")
    if value.get("pages", 0) < 1:
        fail(f"PDF info route did not report at least one page: {response!r}")

    print("OK: urirun-llm-runtime -> urirun node -> PDF connector smoke test passed")


if __name__ == "__main__":
    main()
