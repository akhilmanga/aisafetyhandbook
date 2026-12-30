#!/usr/bin/env python3
"""Build the V1 handbook PDFs with the original navy, white and amber palette."""

from __future__ import annotations

import html
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "public"


def blocks_html(blocks: list[dict]) -> str:
    parts = []
    for block in blocks:
        kind = block.get("type")
        if kind == "h2":
            parts.append(f"<h2>{html.escape(block['text'])}</h2>")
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


def document(lang: str) -> str:
    data = json.loads((ROOT / "src" / "content" / f"{lang}.json").read_text(encoding="utf-8"))
    zh = lang == "zh"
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

    toc = []
    body = []
    for part in data["parts"]:
        toc.append(f"<p class='toc-part'>{html.escape(part['title'])}</p>")
        for slug in part["slugs"]:
            doc = next(item for item in data["docs"] if item["slug"] == slug)
            label = doc["number"] if str(doc["number"]).isdigit() else ""
            toc.append(f"<p class='toc-item'><span>{html.escape(label)}</span> {html.escape(doc['title'])}</p>")
    for slug in ("how-to-use", "field-at-a-glance"):
        doc = next(item for item in data["docs"] if item["slug"] == slug)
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
                "<p>3.6 months — doubling time of agent software-task length. 4% to 41% — Remote Labor Index, January to November 2026. 100+ authors of the International AI Safety Report 2026. On 1 January 2027 the US Export Controls Modernization Act became law and required chip security mechanisms on covered advanced chips shipped abroad.</p>"
                if not zh
                else "<p>3.6 个月：智能体软件任务时长的翻倍时间。4% 至 41%：Remote Labor Index 在 2026 年 1 月至 11 月的变化。100+：《国际 AI 安全报告 2026》的作者。2027 年 1 月 1 日，美国《出口管制现代化法》生效，要求对出口的受覆盖先进芯片施加芯片安全机制。</p>"
            )
        body.append(f"<section class='chapter'><p class='kicker'>{'开始之前' if zh else 'Before you begin'}</p><h1>{html.escape(doc['title'])}</h1>{extra}{blocks_html(usable)}</section>")
    for doc in data["docs"]:
        if doc["slug"] in {"how-to-use", "field-at-a-glance"}:
            continue
        body.append(
            "<section class='chapter'>"
            f"<p class='kicker'>{html.escape(doc['number'] if str(doc['number']).isdigit() else '')}</p>"
            f"<h1>{html.escape(doc['title'])}</h1>"
            f"{blocks_html(doc['blocks'])}"
            "</section>"
        )

    font = "'WenQuanYi Micro Hei', 'Droid Sans Fallback', sans-serif" if zh else "'Liberation Serif', 'Nimbus Roman', serif"
    return f"""<!doctype html>
<html lang="{'zh-Hans' if zh else 'en'}">
<head>
<meta charset="utf-8"/>
<title>{html.escape(title)}</title>
<style>
  @page {{ size: A4; margin: 18mm 16mm 18mm; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; color: #15181d; font-family: {font}; font-size: 11pt; line-height: 1.45; }}
  a {{ color: #1e3a5f; }}
  .cover {{
    page-break-after: always;
    height: 250mm;
    background: #0f1b2d;
    color: #f4f7fb;
    padding: 22mm 18mm;
    position: relative;
  }}
  .cover .frame {{ border: 1px solid #5ca4e6; height: 100%; padding: 16mm 14mm; position: relative; }}
  .cover .kicker {{ color: #5ca4e6; letter-spacing: 0.28em; font-size: 9pt; text-transform: uppercase; }}
  .cover h1 {{ font-size: 42pt; line-height: 0.95; margin: 28mm 0 8mm; font-weight: 700; }}
  .rule {{ width: 42mm; height: 3px; background: #d98e3a; margin: 8mm 0; }}
  .cover .dek {{ color: #b9c7d9; font-size: 12pt; max-width: 140mm; }}
  .cover .author {{ position: absolute; left: 14mm; bottom: 22mm; letter-spacing: 0.28em; font-size: 10pt; }}
  .cover .meta {{ position: absolute; left: 14mm; right: 14mm; bottom: 12mm; display: flex; justify-content: space-between; color: #8ea0b5; font-size: 8.5pt; letter-spacing: 0.16em; text-transform: uppercase; }}
  .quote {{ page-break-after: always; padding-top: 70mm; }}
  .quote p {{ font-size: 18pt; line-height: 1.35; }}
  .quote .src {{ margin-top: 10mm; color: #39424f; letter-spacing: 0.08em; font-size: 8.5pt; text-transform: uppercase; }}
  h1 {{ font-size: 22pt; line-height: 1.15; margin: 0 0 4mm; }}
  h2 {{ font-size: 13pt; color: #1e3a5f; margin: 7mm 0 2mm; }}
  .kicker {{ color: #2d6cb5; letter-spacing: 0.16em; font-size: 8pt; text-transform: uppercase; }}
  .dek {{ font-size: 12.5pt; color: #39424f; }}
  .chapter {{ page-break-before: always; }}
  .toc {{ page-break-after: always; }}
  .toc-part {{ margin: 4mm 0 1mm; color: #2d6cb5; font-size: 9pt; letter-spacing: 0.12em; text-transform: uppercase; }}
  .toc-item {{ margin: 0.6mm 0; }}
  .toc-item span {{ display: inline-block; width: 12mm; color: #5b6775; }}
  table {{ width: 100%; border-collapse: collapse; margin: 3mm 0; font-size: 9.5pt; }}
  td, th {{ border-bottom: 0.2mm solid #ddd; padding: 1.4mm 1.6mm; vertical-align: top; text-align: left; }}
  th {{ color: #1e3a5f; }}
  .label {{ letter-spacing: 0.12em; font-size: 8.5pt; text-transform: uppercase; color: #1e3a5f; }}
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
    {''.join(toc)}
  </section>
  {''.join(body)}
</body>
</html>
"""


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for lang, name in (("en", "AI_Safety_Handbook_V1_Jan2027.pdf"), ("zh", "AI_Safety_Handbook_V1_Jan2027_CN.pdf")):
        html_path = Path(f"/tmp/handbook-{lang}.html")
        html_path.write_text(document(lang), encoding="utf-8")
        pdf_path = OUT / name
        try:
            subprocess.run(
                [
                    "google-chrome",
                    "--headless=new",
                    "--disable-gpu",
                    "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf_path}",
                    html_path.as_uri(),
                ],
                check=False,
                timeout=120,
            )
        except subprocess.TimeoutExpired:
            subprocess.run(["pkill", "-f", f"print-to-pdf={pdf_path}"], check=False)
        if not pdf_path.exists() or pdf_path.stat().st_size < 10000:
            raise SystemExit(f"PDF was not written: {pdf_path}")
        print(name, pdf_path.stat().st_size)


if __name__ == "__main__":
    main()
