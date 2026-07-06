"""Tests for urirun-connector-pdf.

Must import + pass even without weasyprint/reportlab/pypdf installed (lazy imports).
Run FROM INSIDE this dir (not the if-uri repo root) to avoid the urirun namespace shadow:
    cd urirun-connector-pdf && .../urirun/venv/bin/python -m pytest tests/ -q
"""
from __future__ import annotations

import urirun_connector_pdf as pkg
from urirun_connector_pdf import core


def test_connector_imports():
    assert pkg.CONNECTOR_ID == "pdf"
    assert core.conn.scheme == "pdf"


def test_bindings_expose_all_three_routes():
    b = pkg.urirun_bindings()
    keys = set(b.get("handlers", b).keys()) if isinstance(b, dict) else set()
    # bindings() shape may nest under 'handlers' or be flat — normalise to route strings
    routes = " ".join(str(k) for k in keys) + " " + str(b)
    for route in ("markdown/command/render", "html/command/render", "pdf/query/info"):
        assert route in routes, f"missing route {route} in bindings: {b}"


def test_manifest_never_raises():
    m = pkg.connector_manifest()
    assert isinstance(m, dict)


def _is_fail(env: dict) -> bool:
    return env.get("ok") is False or env.get("status") == "error" or "error" in env or env.get("success") is False


def test_markdown_render_fails_on_empty_input():
    env = core.markdown_command_render()
    assert isinstance(env, dict) and _is_fail(env)


def test_markdown_render_fails_without_out_path():
    env = core.markdown_command_render(markdown="# hi")
    assert isinstance(env, dict) and _is_fail(env)


def test_markdown_render_fails_on_missing_file():
    env = core.markdown_command_render(md_path="/nonexistent/nope.md", out_path="/tmp/x.pdf")
    assert isinstance(env, dict) and _is_fail(env)


def test_html_render_fails_on_empty_input():
    env = core.html_command_render()
    assert isinstance(env, dict) and _is_fail(env)


def test_html_render_fails_without_out_path():
    env = core.html_command_render(html="<h1>hi</h1>")
    assert isinstance(env, dict) and _is_fail(env)


def test_html_render_fails_on_missing_file():
    env = core.html_command_render(html_path="/nonexistent/nope.html", out_path="/tmp/x.pdf")
    assert isinstance(env, dict) and _is_fail(env)


def test_pdf_info_fails_on_empty_input():
    env = core.pdf_query_info()
    assert isinstance(env, dict) and _is_fail(env)


def test_pdf_info_fails_on_missing_file():
    env = core.pdf_query_info(pdf_path="/nonexistent/nope.pdf")
    assert isinstance(env, dict) and _is_fail(env)


def test_render_returns_fail_envelope_when_libs_missing_or_renders():
    # With a valid out_path: either renders (libs present) or returns _fail (libs missing).
    # Must NEVER raise.
    env = core.html_command_render(html="<h1>hi</h1>", out_path="/tmp/urirun_pdf_test_out.pdf")
    assert isinstance(env, dict)
