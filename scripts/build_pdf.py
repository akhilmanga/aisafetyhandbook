#!/usr/bin/env python3
"""Build the V1 handbook PDFs in the website colours."""

from __future__ import annotations

import html
import json
import subprocess
import time
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "public"

BLUE = (0xDF / 255, 0xE8 / 255, 0xF6 / 255)
CREAM = (0xF4 / 255, 0xEF / 255, 0xE4 / 255)


def heading_id(slug: str, index: int) -> str:
    return f"{slug}-h{index}"


def blocks_html(blocks: list[dict], slug: str) -> str:
    parts = []
    heading_index = 0
    for block in blocks:
        kind = block.get("type")
        if kind == "h2":
            heading_index += 1
            ident = heading_id(slug, heading_index)
            parts.append(f"<h2 id='{html.escape(ident)}'>{html.escape(block['text'])}</h2>")
        elif kind == "label":
            parts.append(f"<p class='label'>{html.escape(block['text'])}</p>")
        elif kind == "dek":
            parts.append(f"<p class='dek'>{block.get('html') or html.escape(block['text'])}</p>")
        elif kind == "table":
            rows = []
            for index, row in enumerate(block.get("rows", [])):
                source = block.get("html_rows", [])[index] if block.get("html_rows") else row
                tag = "th" if block.get("header") and index == 0 else "td"
                cells = "".join(
                    f"<{tag}>{cell if block.get('html_rows') else html.escape(cell)}</{tag}>" for cell in source
                )
                rows.append(f"<tr>{cells}</tr>")
            parts.append("<table>" + "".join(rows) + "</table>")
        else:
            parts.append(f"<p>{block.get('html') or html.escape(block.get('text', ''))}</p>")
    return "\n".join(parts)


def doc_by_slug(data: dict, slug: str) -> dict:
    return next(item for item in data["docs"] if item["slug"] == slug)


def toc_model(data: dict, zh: bool) -> list[dict]:
    """Contents entries, including the headings that sit under each chapter."""
    entries: list[dict] = [
        {"kind": "part", "label": "前置内容" if zh else "Front matter", "href": "how-to-use"},
    ]
    for slug in ("how-to-use", "field-at-a-glance"):
        doc = doc_by_slug(data, slug)
        entries.append({"kind": "chapter", "label": doc["title"], "href": slug, "number": ""})

    for part in data["parts"]:
        first = part["slugs"][0]
        entries.append({"kind": "part", "label": part["title"], "href": first})
        for slug in part["slugs"]:
            doc = doc_by_slug(data, slug)
            label = doc["number"] if str(doc["number"]).isdigit() else ""
            entries.append({"kind": "chapter", "label": doc["title"], "href": slug, "number": label})
            heading_index = 0
            for block in doc["blocks"]:
                if block.get("type") != "h2":
                    continue
                heading_index += 1
                entries.append(
                    {
                        "kind": "section",
                        "label": block["text"],
                        "href": heading_id(slug, heading_index),
                        "number": "",
                    }
                )
    return entries


def toc_html(entries: list[dict], pages: dict[str, int]) -> str:
    rows = []
    for entry in entries:
        page = pages.get(entry["href"], "")
        page_label = str(page) if page else ""
        href = html.escape(entry["href"])
        label = html.escape(entry["label"])
        if entry["kind"] == "part":
            rows.append(
                f"<a class='toc-part' href='#{href}'><span class='toc-title'>{label}</span>"
                f"<span class='toc-page'>{page_label}</span></a>"
            )
            continue
        number = html.escape(entry.get("number") or "")
        kind = "toc-chapter" if entry["kind"] == "chapter" else "toc-section"
        rows.append(
            f"<a class='{kind}' href='#{href}'><span class='toc-num'>{number}</span>"
            f"<span class='toc-title'>{label}</span><span class='toc-page'>{page_label}</span></a>"
        )
    return "\n".join(rows)


def document(lang: str, pages: dict[str, int] | None = None) -> str:
    data = json.loads((ROOT / "src" / "content" / f"{lang}.json").read_text(encoding="utf-8"))
    zh = lang == "zh"
    pages = pages or {}
    title = "AI 安全手册" if zh else "AI Safety Handbook"
    kicker = "写给二十一世纪的领域手册" if zh else "A field manual for the twenty-first century"
    dek = (
        "对齐、评估、控制、治理、算力与安全保障——定义 AI 安全的组织、研究者、平台与思想，写给初次接触这个领域的读者，也写给正在转换职业道路的人。"
        if zh
        else "Alignment, evaluation, control, governance, compute and security — the organisations, researchers, platforms and ideas that define AI safety, written for newcomers and for people changing careers."
    )
    updated = "更新至 2027 年 1 月 1 日" if zh else "Updated to January 1, 2027"
    version = "版本 1.0" if zh else "Version 1.0"
    quote = (
        "减轻 AI 带来的灭绝风险，应当与防范大流行病和核战争等其他社会性风险一样，成为全球优先事项。"
        if zh
        else "Mitigating the risk of extinction from AI should be a global priority alongside other societal-scale risks such as pandemics and nuclear war."
    )
    quote_src = (
        "《AI 风险声明》，由数百位 AI 研究者和实验室领导人签署，2023 年 5 月 30 日"
        if zh
        else "Statement on AI risk, signed by hundreds of AI researchers and laboratory leaders, May 30, 2023"
    )

    body = []
    for slug in ("how-to-use", "field-at-a-glance"):
        doc = doc_by_slug(data, slug)
        usable = []
        for block in doc["blocks"]:
            text = block.get("text") or ""
            if slug == "field-at-a-glance" and block.get("type") == "table":
                continue
            if text.startswith(("Part What it covers", "部分涵盖内容", "If you are", "本书可以从头到尾通读", "The numbers below", "下面这些数字", "Instrument What it requires")):
                continue
            usable.append(block)
        extra = ""
        if slug == "field-at-a-glance":
            extra = (
                "<p>3.6 months — doubling time of agent software-task length. 52.92% — best published score on the Remote Labor Index. 100+ authors of the International AI Safety Report 2026. On 1 January 2027 the US Export Controls Modernization Act became law and required chip security mechanisms on covered advanced chips shipped abroad.</p>"
                if not zh
                else "<p>3.6 个月：智能体软件任务时长的翻倍时间。52.92%：Remote Labor Index 公布的最佳成绩。100+：《国际 AI 安全报告 2026》的作者。2027 年 1 月 1 日，美国《出口管制现代化法》生效，要求对出口的受覆盖先进芯片施加芯片安全机制。</p>"
            )
        body.append(
            f"<section class='chapter'><p class='kicker'>{'开始之前' if zh else 'Before you begin'}</p>"
            f"<h1 id='{html.escape(slug)}'>{html.escape(doc['title'])}</h1>{extra}{blocks_html(usable, slug)}</section>"
        )
    for doc in data["docs"]:
        if doc["slug"] in {"how-to-use", "field-at-a-glance"}:
            continue
        body.append(
            "<section class='chapter'>"
            f"<p class='kicker'>{html.escape(doc['number'] if str(doc['number']).isdigit() else '')}</p>"
            f"<h1 id='{html.escape(doc['slug'])}'>{html.escape(doc['title'])}</h1>"
            f"{blocks_html(doc['blocks'], doc['slug'])}"
            "</section>"
        )

    font = "'WenQuanYi Micro Hei', 'Droid Sans Fallback', sans-serif" if zh else "'Liberation Serif', 'Nimbus Roman', serif"
    contents = toc_html(toc_model(data, zh), pages)
    return f"""<!doctype html>
<html lang="{'zh-Hans' if zh else 'en'}">
<head>
<meta charset="utf-8"/>
<title>{html.escape(title)}</title>
<style>
  @page {{ size: A4; margin: 16mm 15mm 16mm; }}
  * {{ box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  html, body {{ margin: 0; background: #F4EFE4; color: #141414; font-family: {font}; font-size: 11pt; line-height: 1.45; }}
  a {{ color: #141414; text-decoration: underline; }}
  .cover {{
    page-break-after: always;
    height: 262mm;
    background: #DFE8F6;
    box-shadow: 0 4mm 0 #DFE8F6;
    color: #102033;
    padding: 16mm 14mm;
    position: relative;
  }}
  .cover .frame {{ border: 1.5px solid #408BDF; height: 100%; padding: 16mm 14mm; position: relative; background: #DFE8F6; }}
  .cover .kicker {{ color: #1d4f86; letter-spacing: 0.22em; font-size: 9pt; text-transform: uppercase; }}
  .cover h1 {{ font-size: 42pt; line-height: 0.95; margin: 26mm 0 8mm; font-weight: 700; color: #102033; }}
  .rule {{ width: 42mm; height: 4px; background: #408BDF; margin: 8mm 0; }}
  .cover .dek {{ color: #1c334d; font-size: 12pt; max-width: 140mm; }}
  .cover .author {{ position: absolute; left: 14mm; bottom: 22mm; letter-spacing: 0.28em; font-size: 10pt; color: #102033; }}
  .cover .meta {{ position: absolute; left: 14mm; right: 14mm; bottom: 12mm; display: flex; justify-content: space-between; color: #1d4f86; font-size: 8.5pt; letter-spacing: 0.16em; text-transform: uppercase; }}
  .quote {{ page-break-after: always; min-height: 262mm; padding: 68mm 8mm 12mm; background: #DFE8F6; color: #102033; box-shadow: 0 4mm 0 #DFE8F6; }}
  .quote p {{ font-size: 18pt; line-height: 1.35; color: #102033; }}
  .quote .src {{ margin-top: 10mm; color: #1d4f86; letter-spacing: 0.08em; font-size: 8.5pt; text-transform: uppercase; }}
  h1 {{ font-size: 22pt; line-height: 1.15; margin: 0 0 4mm; color: #141414; break-after: avoid; page-break-after: avoid; }}
  h2 {{ font-size: 13pt; color: #141414; margin: 7mm 0 2mm; break-after: avoid; page-break-after: avoid; }}
  h1 + p, h2 + p, h1 + table, h2 + table {{ break-before: avoid; page-break-before: avoid; }}
  .kicker {{ color: #1d4f86; letter-spacing: 0.16em; font-size: 8pt; text-transform: uppercase; margin-top: 0; }}
  .dek {{ font-size: 12.5pt; color: #141414; }}
  .chapter {{ page-break-before: always; background: #F4EFE4; }}
  .chapter .kicker {{ color: #141414; }}
  .toc {{ page-break-after: always; background: #DFE8F6; color: #102033; padding-top: 1mm; overflow: hidden; }}
  .toc h1 {{ color: #102033; margin-bottom: 2mm; }}
  .toc a {{ display: flex; align-items: baseline; gap: 2.5mm; text-decoration: none; color: inherit; break-inside: avoid; page-break-inside: avoid; }}
  .toc-part {{ margin: 2.4mm 0 0.4mm; color: #1d4f86; font-size: 8.5pt; letter-spacing: 0.12em; text-transform: uppercase; }}
  .toc-chapter {{ margin: 1.1mm 0 0.2mm; font-size: 10.2pt; line-height: 1.28; color: #102033; }}
  .toc-section {{ margin: 0.15mm 0 0.15mm 8mm; font-size: 9pt; line-height: 1.28; color: #1c334d; }}
  .toc-num {{ flex: 0 0 8mm; color: #1d4f86; }}
  .toc-title {{ flex: 1 1 auto; }}
  .toc-page {{ flex: 0 0 8mm; text-align: right; color: #1d4f86; font-variant-numeric: tabular-nums; }}
  table {{ width: 100%; border-collapse: collapse; margin: 3mm 0; font-size: 9.5pt; }}
  tr {{ break-inside: avoid; page-break-inside: avoid; }}
  td, th {{ border-bottom: 0.2mm solid #14141433; padding: 1.4mm 1.6mm; vertical-align: top; text-align: left; }}
  th {{ color: #141414; background: #F3EBDD; }}
  .label {{ letter-spacing: 0.12em; font-size: 8.5pt; text-transform: uppercase; color: #141414; }}
  .toc .kicker {{ color: #1d4f86; }}
</style>
</head>
<body>
  <section class="cover">
    <div class="frame">
      <p class="kicker">{html.escape(kicker)}</p>
      <h1>{"AI 安全<br/>手册" if zh else "AI Safety<br/>Handbook"}</h1>
      <div class="rule"></div>
      <p class="dek">{html.escape(dek)}</p>
      <p class="author">AKHIL MANGA</p>
      <div class="meta"><span>{html.escape(updated)}</span><span>{html.escape(version)}</span></div>
    </div>
  </section>
  <section class="quote">
    <p>{html.escape(quote)}</p>
    <p class="src">{html.escape(quote_src)}</p>
  </section>
  <section class="toc">
    <p class="kicker">{'目录' if zh else 'Contents'}</p>
    <h1>{'目录' if zh else 'Contents'}</h1>
    {contents}
  </section>
  {''.join(body)}
</body>
</html>
"""


def print_pdf(html_path: Path, pdf_path: Path) -> None:
    if pdf_path.exists():
        pdf_path.unlink()
    proc = subprocess.Popen(
        [
            "google-chrome",
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path}",
            html_path.as_uri(),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    deadline = time.time() + 180
    last_size = -1
    stable = 0
    while time.time() < deadline:
        if pdf_path.exists():
            size = pdf_path.stat().st_size
            if size > 10000 and size == last_size:
                stable += 1
                if stable >= 3:
                    break
            else:
                stable = 0
            last_size = size
        if proc.poll() is not None and pdf_path.exists():
            break
        time.sleep(1)
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=8)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=8)
    if not pdf_path.exists() or pdf_path.stat().st_size < 10000:
        raise SystemExit(f"PDF was not written: {pdf_path}")


def destination_pages(pdf_path: Path) -> dict[str, int]:
    doc = pymupdf.open(pdf_path)
    pages: dict[str, int] = {}
    for page in doc:
        for link in page.get_links():
            dest = link.get("nameddest")
            if dest and dest not in pages and link.get("page") is not None and link["page"] >= 0:
                pages[dest] = link["page"] + 1
    doc.close()
    return pages


def first_body_page(doc: pymupdf.Document, lang: str) -> int:
    marker = "开始之前" if lang == "zh" else "BEFOREYOUBEGIN"
    for index, page in enumerate(doc):
        compact = "".join(page.get_text().split()).upper()
        if marker in compact and index > 2:
            return index
    raise SystemExit(f"Could not find the first chapter page in {lang}")


def paint_page_edges(pdf_path: Path, lang: str) -> None:
    """Carry the page colour into the print margin so text sits inside the sheet, not on its edge."""
    doc = pymupdf.open(pdf_path)
    body_start = first_body_page(doc, lang)
    for index, page in enumerate(doc):
        fill = BLUE if index < body_start else CREAM
        page.draw_rect(page.rect, color=None, fill=fill, width=0, overlay=False)
        if index < body_start:
            blocks = page.get_text("blocks")
            if blocks:
                bottom = max(block[3] for block in blocks)
                if bottom < page.rect.height - 8:
                    page.draw_rect(
                        pymupdf.Rect(0, bottom + 1, page.rect.width, page.rect.height),
                        color=None,
                        fill=BLUE,
                        width=0,
                        overlay=True,
                    )
    painted = pdf_path.with_suffix(".painted.pdf")
    doc.save(painted, garbage=4, deflate=True)
    doc.close()
    painted.replace(pdf_path)


def add_outline(pdf_path: Path, lang: str) -> None:
    data = json.loads((ROOT / "src" / "content" / f"{lang}.json").read_text(encoding="utf-8"))
    pages = destination_pages(pdf_path)
    outline = []
    for entry in toc_model(data, lang == "zh"):
        page = pages.get(entry["href"])
        if not page:
            raise SystemExit(f"Missing contents destination {entry['href']} in {pdf_path.name}")
        level = {"part": 1, "chapter": 2, "section": 3}[entry["kind"]]
        title = entry["label"] if entry["kind"] != "chapter" or not entry.get("number") else f"{entry['number']}  {entry['label']}"
        outline.append([level, title, page])
    doc = pymupdf.open(pdf_path)
    doc.set_toc(outline)
    outlined = pdf_path.with_suffix(".outlined.pdf")
    doc.save(outlined, garbage=4, deflate=True)
    doc.close()
    outlined.replace(pdf_path)


def verify_contents(pdf_path: Path, lang: str) -> None:
    data = json.loads((ROOT / "src" / "content" / f"{lang}.json").read_text(encoding="utf-8"))
    entries = toc_model(data, lang == "zh")
    expected = {entry["href"]: entry["label"] for entry in entries}
    doc = pymupdf.open(pdf_path)
    body_start = first_body_page(doc, lang)
    found: dict[str, dict] = {}
    for page in doc[:body_start]:
        for link in page.get_links():
            dest = link.get("nameddest")
            if dest:
                found[dest] = link
    missing = [dest for dest in expected if dest not in found]
    if missing:
        raise SystemExit(f"{pdf_path.name} contents links missing: {missing[:8]}")
    external = sum(1 for page in doc for link in page.get_links() if link.get("uri"))
    if external < 100:
        raise SystemExit(f"{pdf_path.name} lost external links: {external}")
    for dest, label in expected.items():
        link = found[dest]
        target = doc[link["page"]]
        text = " ".join(target.get_text().split())
        needle = " ".join(label.split())
        if needle not in text and needle[:24] not in text:
            raise SystemExit(f"{pdf_path.name} link {dest} landed on page {link['page']+1} without {label!r}")
    if len(doc.get_toc()) < len(entries):
        raise SystemExit(f"{pdf_path.name} outline is shorter than the contents")
    print(pdf_path.name, "contents links", len(found), "external", external, "pages", doc.page_count)
    doc.close()


def build_one(lang: str, name: str) -> None:
    html_path = Path(f"/tmp/handbook-{lang}.html")
    pdf_path = OUT / name
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    pages: dict[str, int] = {}
    for _ in range(4):
        html_path.write_text(document(lang, pages), encoding="utf-8")
        print_pdf(html_path, pdf_path)
        paint_page_edges(pdf_path, lang)
        found = destination_pages(pdf_path)
        if found == pages and pages:
            break
        pages = found
    else:
        raise SystemExit(f"Contents page numbers did not settle for {name}")
    add_outline(pdf_path, lang)
    verify_contents(pdf_path, lang)
    print(name, pdf_path.stat().st_size)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for lang, name in (("en", "AI_Safety_Handbook.pdf"), ("zh", "zh/AI_Safety_Handbook.pdf")):
        build_one(lang, name)


if __name__ == "__main__":
    main()
