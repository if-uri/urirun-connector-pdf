# urirun-connector-pdf

`pdf://` — headless markdown/HTML to PDF rendering. No GUI, no office suite.

Generated autonomously by **urirun-reasoner** to satisfy a capability the reasoner
found blocked (no connector served the `pdf://` scheme). Built to the
URI-native connector checklist: **lazy imports**, handlers **never raise** (always
return a urirun envelope), queries run **in-process**.

## Routes

| URI | Kind | What it does |
| --- | --- | --- |
| `pdf://markdown/command/render` | command (isolated) | Render markdown text/file → PDF |
| `pdf://html/command/render` | command (isolated) | Render HTML string/file → PDF |
| `pdf://pdf/query/info` | query (read-only) | Page count + metadata of an existing PDF |

### `markdown/command/render`
Params: `markdown=''`, `md_path=''`, `out_path=''`, `title=''`.
Converts markdown → HTML (`markdown` lib) → PDF. Returns `out_path`, `engine`, `size`.

### `html/command/render`
Params: `html=''`, `html_path=''`, `out_path=''`.
Renders an HTML string or file to PDF. Returns `out_path`, `engine`, `size`.

### `pdf/query/info`
Params: `pdf_path=''`. Returns `pages` and `metadata` of an existing PDF.

## Rendering engines

Renders with **weasyprint** (full HTML/CSS layout) when available, and falls back
to **reportlab** (basic text) otherwise. PDF info uses **pypdf** (or **PyPDF2**).
All imports are lazy, so the connector imports cleanly with none of these installed.

```bash
pip install urirun-connector-pdf[render]   # weasyprint + markdown + pypdf
pip install urirun-connector-pdf[basic]    # reportlab + markdown + pypdf
```

## Install

```bash
pip install -e .
```

Apache-2.0 · Author: Tom Sapletta · Part of the [ifURI](https://github.com/if-uri) solution.
