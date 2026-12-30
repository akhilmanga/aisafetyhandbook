#!/usr/bin/env python3
"""Extract structured handbook content from the V1 PDFs."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
UPLOADS = Path("/home/ubuntu/.cursor/projects/agent-repos-tmp-17dd9335e2a725f3/uploads")

SOURCES = {
    "en": UPLOADS / "AI_Safety_Handbook_V1_Jan2027_6ded.pdf",
    "zh": UPLOADS / "AI_Safety_Handbook_V1_Jan2027_CN_a5bc.pdf",
}

# Shared slugs so language switching keeps the reader on the same page.
DOCS = [
    ("how-to-use", "front"),
    ("field-at-a-glance", "front"),
    ("what-ai-safety-is", "1"),
    ("short-history", "2"),
    ("how-modern-ai-works", "3"),
    ("map-of-the-field", "4"),
    ("alignment-fundamentals", "5"),
    ("training-techniques", "6"),
    ("interpretability", "7"),
    ("ai-control", "8"),
    ("scalable-oversight", "9"),
    ("dangerous-capability-evaluations", "10"),
    ("scheming-and-sabotage", "11"),
    ("robustness-and-prompt-injection", "12"),
    ("safety-frameworks", "13"),
    ("honesty", "14"),
    ("digital-minds", "15"),
    ("ethics-and-philosophy", "16"),
    ("critics-and-debates", "17"),
    ("hardware-and-compute", "18"),
    ("compute-governance", "19"),
    ("agent-security", "20"),
    ("weights-and-misuse", "21"),
    ("governance-us-eu-uk", "22"),
    ("china-governance", "23"),
    ("international-system", "24"),
    ("researchers-and-mentors", "25"),
    ("lineages", "26"),
    ("frontier-labs", "27"),
    ("research-organizations", "28"),
    ("startups", "29"),
    ("alphaxiv-and-platforms", "30"),
    ("learning-library", "31"),
    ("fellowships", "32"),
    ("funding-jobs-communities", "33"),
    ("career-roadmaps", "34"),
    ("glossary", "glossary"),
    ("timeline", "timeline"),
    ("beginner-faq", "faq"),
    ("about-this-edition", "about"),
]

PARTS = {
    "en": [
        {"id": "I", "title": "Orientation", "slugs": ["what-ai-safety-is", "short-history", "how-modern-ai-works", "map-of-the-field"]},
        {"id": "II", "title": "Core Technical Concepts", "slugs": ["alignment-fundamentals", "training-techniques", "interpretability", "ai-control", "scalable-oversight", "dangerous-capability-evaluations", "scheming-and-sabotage", "robustness-and-prompt-injection", "safety-frameworks", "honesty"]},
        {"id": "III", "title": "Minds, Ethics and Philosophy", "slugs": ["digital-minds", "ethics-and-philosophy", "critics-and-debates"]},
        {"id": "IV", "title": "Hardware, Compute and Security", "slugs": ["hardware-and-compute", "compute-governance", "agent-security", "weights-and-misuse"]},
        {"id": "V", "title": "Governance and Policy", "slugs": ["governance-us-eu-uk", "china-governance", "international-system"]},
        {"id": "VI", "title": "The People", "slugs": ["researchers-and-mentors", "lineages"]},
        {"id": "VII", "title": "The Organizations", "slugs": ["frontier-labs", "research-organizations", "startups"]},
        {"id": "VIII", "title": "Reading the Field", "slugs": ["alphaxiv-and-platforms", "learning-library"]},
        {"id": "IX", "title": "Programs, Funding and Careers", "slugs": ["fellowships", "funding-jobs-communities", "career-roadmaps"]},
        {"id": "ref", "title": "Reference", "slugs": ["glossary", "timeline", "beginner-faq", "about-this-edition"]},
    ],
    "zh": [
        {"id": "I", "title": "总体导览", "slugs": ["what-ai-safety-is", "short-history", "how-modern-ai-works", "map-of-the-field"]},
        {"id": "II", "title": "核心技术概念", "slugs": ["alignment-fundamentals", "training-techniques", "interpretability", "ai-control", "scalable-oversight", "dangerous-capability-evaluations", "scheming-and-sabotage", "robustness-and-prompt-injection", "safety-frameworks", "honesty"]},
        {"id": "III", "title": "心智、伦理与哲学", "slugs": ["digital-minds", "ethics-and-philosophy", "critics-and-debates"]},
        {"id": "IV", "title": "硬件、算力与安全保障", "slugs": ["hardware-and-compute", "compute-governance", "agent-security", "weights-and-misuse"]},
        {"id": "V", "title": "治理与政策", "slugs": ["governance-us-eu-uk", "china-governance", "international-system"]},
        {"id": "VI", "title": "人物", "slugs": ["researchers-and-mentors", "lineages"]},
        {"id": "VII", "title": "组织", "slugs": ["frontier-labs", "research-organizations", "startups"]},
        {"id": "VIII", "title": "阅读这个领域", "slugs": ["alphaxiv-and-platforms", "learning-library"]},
        {"id": "IX", "title": "项目、资助与职业", "slugs": ["fellowships", "funding-jobs-communities", "career-roadmaps"]},
        {"id": "ref", "title": "参考资料", "slugs": ["glossary", "timeline", "beginner-faq", "about-this-edition"]},
    ],
}


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def untrack_label(label: str) -> str:
    """Turn tracked small-caps labels back into words when the spacing allows it."""
    raw = collapse_spaces(label)
    tokens = raw.split(" ")
    short = sum(1 for tok in tokens if len(re.sub(r"[^A-Za-z]", "", tok)) <= 2)
    if tokens and short / len(tokens) > 0.45:
        # Too broken by letter-spacing to display.
        return ""
    return raw.title() if raw.isupper() else raw


def collapse_spaces(text: str) -> str:
    text = text.replace("\u00ad", "")
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def is_page_chrome(text: str, size: float, y: float, page_h: float) -> bool:
    t = collapse_spaces(text)
    if not t:
        return True
    if re.fullmatch(r"[ivxlcdm]+|\d{1,3}", t, re.I) and size <= 10:
        return True
    if y < 72 and size <= 9.2:
        return True
    if y > page_h - 68 and size <= 9.5:
        return True
    compact = re.sub(r"\s+", "", t).upper()
    if compact in {
        "AISAFETYHANDBOOK·V1·UPDATEDTOJANUARY1,2027",
        "AISAFETYHANDBOOK",
    }:
        return True
    if "安全手册" in t and "版本" in t and size <= 9:
        return True
    if re.fullmatch(r"(ORIENTATION|CORE TECHNICAL CONCEPTS|MINDS, ETHICS AND PHILOSOPHY|HARDWARE, COMPUTE AND SECURITY|GOVERNANCE AND POLICY|THE PEOPLE|THE ORGANIZATIONS|READING THE FIELD|PROGRAMS, FUNDING AND CAREERS|REFERENCE)", t, re.I):
        return True
    if size <= 9 and re.search(r"(总体导览|核心技术概念|心智、伦理与哲学|硬件、算力与安全保障|治理与政策|人物|组织|阅读这个领域|项目、资助与职业|参考资料)$", t):
        return True
    return False


def line_html(line: dict, links: list[dict]) -> str:
    pieces: list[str] = []
    for span in line["spans"]:
        raw = span["text"]
        if raw == "":
            continue
        text = esc(raw)
        italic = "Italic" in span["font"] or "italic" in span["font"]
        bold = "Bold" in span["font"] or "SemiBold" in span["font"]
        if italic:
            text = f"<em>{text}</em>"
        elif bold and span["size"] < 13:
            text = f"<strong>{text}</strong>"
        href = None
        sb = span["bbox"]
        cx = (sb[0] + sb[2]) / 2
        cy = (sb[1] + sb[3]) / 2
        for link in links:
            r = link["from"]
            if r.x0 - 1 <= cx <= r.x1 + 1 and r.y0 - 1 <= cy <= r.y1 + 1 and link.get("uri"):
                href = link["uri"]
                break
        if href:
            text = f'<a href="{esc(href)}">{text}</a>'
        pieces.append(text)
    html = "".join(pieces)
    html = re.sub(r"</a><a href=\"([^\"]+)\">", lambda m: "" if m.group(1) else "", html)
    # merge adjacent identical anchors
    html = re.sub(
        r'</a>(\s*)<a href="([^"]+)">',
        lambda m: m.group(1) if True else "",
        html,
    )
    # The previous substitution dropped href changes. Do a safer merge.
    return html


def merge_anchors(html: str) -> str:
    # Re-join neighbouring anchors that point at the same URL, including those
    # separated only by whitespace.
    pattern = re.compile(r'<a href="([^"]+)">(.*?)</a>(\s*)<a href="\1">', re.S)
    prev = None
    while prev != html:
        prev = html
        html = pattern.sub(r'<a href="\1">\2\3', html)
    return html


def span_html(line: dict, links: list[dict]) -> str:
    pieces: list[str] = []
    for span in line["spans"]:
        raw = span["text"]
        if raw == "":
            continue
        text = esc(raw)
        italic = "Italic" in span["font"]
        bold = ("Bold" in span["font"] or "SemiBold" in span["font"]) and span["size"] < 14
        if italic:
            text = f"<em>{text}</em>"
        elif bold:
            text = f"<strong>{text}</strong>"
        href = None
        sb = span["bbox"]
        cx = (sb[0] + sb[2]) / 2
        cy = (sb[1] + sb[3]) / 2
        for link in links:
            uri = link.get("uri")
            if not uri:
                continue
            r = link["from"]
            if r.x0 - 1.5 <= cx <= r.x1 + 1.5 and r.y0 - 1.5 <= cy <= r.y1 + 1.5:
                href = uri
                break
        if href:
            safe = esc(href).replace('"', "&quot;")
            text = f'<a href="{safe}" rel="noopener noreferrer">{text}</a>'
        pieces.append(text)
    return merge_anchors("".join(pieces))


HYPHEN_END = ("-", "\u2010", "\u2011", "\u00ad")


def repair_english_hyphens(text: str) -> str:
    text = merge_anchors(text)
    text = re.sub(r"(\w)[\u2010\u2011\u00ad]\s+([a-z])", r"\1\2", text)
    # A line-break hyphen can land inside a link, with the rest of the word in the next link.
    split_link = re.compile(
        r'(<a href="([^"]+)"[^>]*>)([^<]*[A-Za-z])-</a>\s*<a href="\2"[^>]*>([a-z][^<]*)</a>'
    )
    previous = None
    while previous != text:
        previous = text
        text = split_link.sub(r"\1\3\4</a>", text)
    text = merge_anchors(text)
    text = re.sub(r"([A-Za-z])-\s+([a-z])", r"\1\2", text)
    text = re.sub(r"([A-Za-z])-\s+([A-Z])", r"\1-\2", text)
    return text


def join_lines(lines: list[str], lang: str) -> str:
    if not lines:
        return ""
    out = lines[0]
    for nxt in lines[1:]:
        stripped = out.rstrip()
        if lang == "en" and stripped.endswith(HYPHEN_END):
            token = re.sub(r"<[^>]+>", "", nxt).split(" ", 1)[0]
            if token[:1].islower():
                left = re.sub(r"<[^>]+>", "", stripped).rstrip()
                token = left[:-1].split(" ")[-1]
                # A capitalised compound keeps its hyphen: Machine-learning.
                if token[:1].isupper():
                    out = stripped + nxt
                else:
                    out = stripped[:-1] + nxt
                continue
        if lang == "zh":
            left = re.sub(r"<[^>]+>", "", out).rstrip()
            right = re.sub(r"<[^>]+>", "", nxt).lstrip()
            glue = ""
            if left and right and left[-1].isascii() and (right[0].isascii() or right[0] in "“\"‘("):
                glue = " "
            elif left and right and left[-1] in "”\"’)" and right[0].isascii():
                glue = " "
            out = out + glue + nxt
        else:
            out = out + " " + nxt
    out = re.sub(r"\s+", " ", out).strip()
    out = out.replace(" ,", ",").replace(" .", ".")
    if lang == "en":
        out = repair_english_hyphens(out)
        out = out.replace("a index", "an index")
    return out


def _line_fragments(line: dict, gap: float = 16) -> list[dict]:
    spans = [span for span in line["spans"] if span["text"].strip()]
    spans.sort(key=lambda span: span["bbox"][0])
    groups: list[list[dict]] = []
    for span in spans:
        if groups and span["bbox"][0] - groups[-1][-1]["bbox"][2] > gap:
            groups.append([span])
        elif groups:
            groups[-1].append(span)
        else:
            groups.append([span])
    fragments = []
    for group in groups:
        fragments.append(
            {
                "x0": group[0]["bbox"][0],
                "x1": group[-1]["bbox"][2],
                "spans": group,
                "text": "".join(span["text"] for span in group),
                "bold": any("Bold" in span["font"] or "SemiBold" in span["font"] for span in group),
            }
        )
    return fragments


def _visual_lines(page, links: list[dict]) -> list[dict]:
    raw = []
    for block in page.get_text("dict")["blocks"]:
        if block.get("type") != 0:
            continue
        for line in block["lines"]:
            text = "".join(span["text"] for span in line["spans"])
            size = max((span["size"] for span in line["spans"]), default=0)
            bbox = line["bbox"]
            if is_page_chrome(text, size, bbox[1], page.rect.height):
                continue
            raw.append({"spans": line["spans"], "bbox": bbox, "y": bbox[1], "size": size, "text": text})
    raw.sort(key=lambda item: (item["y"], item["bbox"][0]))
    merged: list[dict] = []
    for item in raw:
        if merged and abs(item["y"] - merged[-1]["y"]) < 2.6:
            merged[-1]["spans"] = list(merged[-1]["spans"]) + list(item["spans"])
            merged[-1]["size"] = max(merged[-1]["size"], item["size"])
            bb = merged[-1]["bbox"]
            ib = item["bbox"]
            merged[-1]["bbox"] = (min(bb[0], ib[0]), min(bb[1], ib[1]), max(bb[2], ib[2]), max(bb[3], ib[3]))
        else:
            merged.append(item)
    for item in merged:
        item["fragments"] = _line_fragments(item)
        item["html"] = span_html({"spans": item["spans"]}, links)
    return merged


def _cluster_starts(values: list[float], tol: float = 18) -> list[float]:
    if not values:
        return []
    values = sorted(values)
    groups = [[values[0]]]
    for value in values[1:]:
        if value - groups[-1][-1] <= tol:
            groups[-1].append(value)
        else:
            groups.append([value])
    starts = []
    for group in groups:
        if len(group) >= 2:
            starts.append(sum(group) / len(group))
    return starts


def _word_lines(page, links: list[dict]) -> list[dict]:
    words = [w for w in page.get_text("words") if w[4].strip()]
    words.sort(key=lambda w: (w[1], w[0]))
    lines: list[dict] = []
    for word in words:
        if lines and abs(word[1] - lines[-1]["y"]) < 2.8:
            lines[-1]["words"].append(word)
        else:
            lines.append({"y": word[1], "words": [word]})
    kept = []
    for line in lines:
        line["words"].sort(key=lambda w: w[0])
        text = " ".join(w[4] for w in line["words"])
        size = 11
        y = line["y"]
        if is_page_chrome(text, size, y, page.rect.height):
            continue
        # Drop running headers the word pass cannot size-check.
        if y < 72 or y > page.rect.height - 64:
            continue
        kept.append(line)
    # Attach a bold flag from nearby spans.
    spans = []
    for block in page.get_text("dict")["blocks"]:
        if block.get("type") != 0:
            continue
        for line in block["lines"]:
            for span in line["spans"]:
                spans.append(span)
    for line in kept:
        bold_words = 0
        for word in line["words"]:
            cx = (word[0] + word[2]) / 2
            cy = (word[1] + word[3]) / 2
            for span in spans:
                bb = span["bbox"]
                if bb[0] - 1 <= cx <= bb[2] + 1 and bb[1] - 1 <= cy <= bb[3] + 1:
                    if "Bold" in span["font"] or "SemiBold" in span["font"]:
                        bold_words += 1
                    break
        line["bold"] = bold_words >= max(1, len(line["words"]) // 2)
        sizes = []
        fonts = []
        for word in line["words"]:
            cx = (word[0] + word[2]) / 2
            cy = (word[1] + word[3]) / 2
            for span in spans:
                bb = span["bbox"]
                if bb[0] - 1 <= cx <= bb[2] + 1 and bb[1] - 1 <= cy <= bb[3] + 1:
                    sizes.append(span["size"])
                    fonts.append(span["font"])
                    break
        line["size"] = max(sizes) if sizes else 11
        line["heading"] = line["size"] >= 12.5 and any("SemiBold" in font or "Bold" in font for font in fonts)
    return kept


def _gaps(words: list, gap: float = 18) -> list[int]:
    cuts = []
    for i in range(1, len(words)):
        if words[i][0] - words[i - 1][2] > gap:
            cuts.append(i)
    return cuts


def _column_starts(lines: list[dict]) -> list[float]:
    # Line starts are the reliable column edges. A gap inside a sentence
    # can look like a column when it is only wide spacing.
    starts = []
    for line in lines:
        words = line["words"]
        if not words:
            continue
        starts.append(words[0][0])
        for cut in _gaps(words, 18):
            starts.append(words[cut][0])
    if not starts:
        return []
    values = sorted(starts)
    groups = [[values[0]]]
    for value in values[1:]:
        if value - groups[-1][-1] <= 16:
            groups[-1].append(value)
        else:
            groups.append([value])
    kept = []
    for group in groups:
        center = sum(group) / len(group)
        separated = not kept or center - kept[-1] > 28
        if separated and len(group) >= 2:
            kept.append(center)
    if len(kept) < 2:
        # Short tables may show a column only once as a line start.
        kept = []
        for group in groups:
            center = sum(group) / len(group)
            separated = not kept or center - kept[-1] > 28
            if separated and (len(group) >= 2 or center > (kept[-1] + 50 if kept else 0)):
                kept.append(center)
    return kept


def _near_column(x: float, starts: list[float], tol: float = 14) -> bool:
    return any(abs(x - start) <= tol for start in starts)


def _layout_table_start(lines: list[dict], i: int) -> bool:
    """Two-column lists whose columns sit closer than the usual gap threshold."""
    words = lines[i]["words"]
    if not words or words[0][0] > 110:
        return False
    run = [lines[i]]
    j = i + 1
    while j < len(lines) and lines[j]["y"] - lines[j - 1]["y"] <= 28:
        if lines[j].get("heading") or not lines[j]["words"]:
            break
        run.append(lines[j])
        j += 1
        if len(run) >= 16:
            break
    if len(run) < 4:
        return False
    left = [line for line in run if line["words"][0][0] <= 110]
    later = [line for line in run if line["words"][0][0] >= 150]
    if len(left) < 2 or len(later) < 2:
        return False
    later_x = sorted(line["words"][0][0] for line in later)
    mid = later_x[len(later_x) // 2]
    stable = sum(1 for x in later_x if abs(x - mid) <= 14)
    return stable >= 2 and mid - 90 >= 40


def detect_tables(page, links: list[dict], lang: str) -> list[dict]:
    lines = _word_lines(page, links)
    tables = []
    i = 0
    while i < len(lines):
        words = lines[i]["words"]
        origin = i
        if lines[i].get("heading"):
            i = origin + 1
            continue
        centered_header = (
            lines[i].get("bold")
            and len(_gaps(words)) >= 1
            and words[0][0] <= 230
        )
        layout_start = _layout_table_start(lines, i)
        if not layout_start and (len(_gaps(words)) < 1 or (words[0][0] > 140 and not centered_header)):
            i = origin + 1
            continue
        if layout_start:
            while (
                i > 0
                and lines[i]["y"] - lines[i - 1]["y"] <= 22
                and lines[i - 1]["words"]
                and lines[i - 1]["words"][0][0] >= 150
                and not lines[i - 1].get("heading")
            ):
                i -= 1
            words = lines[i]["words"]
        # Grow a region while lines stay aligned to the columns of the opening line.
        left_edge = words[0][0]
        opening_gaps = _gaps(words)
        if opening_gaps:
            second_edge = words[opening_gaps[0]][0]
        else:
            later = [
                line["words"][0][0]
                for line in lines[i : i + 8]
                if line["words"] and line["words"][0][0] > left_edge + 40
            ]
            second_edge = min(later) if later else words[-1][2] + 12
        j = i + 1
        while j < len(lines):
            if lines[j]["y"] - lines[j - 1]["y"] > 32:
                break
            if lines[j].get("heading"):
                break
            cur = lines[j]["words"]
            if not cur:
                break
            left_edge = min(left_edge, cur[0][0])
            gaps = _gaps(cur, 8)
            has_gap = bool(gaps)
            later_column = cur[0][0] > left_edge + 45
            short_first = cur[-1][2] < second_edge - 4 and cur[0][0] < left_edge + 36
            column_jump = any(abs(cur[c][0] - second_edge) <= 12 for c in gaps)
            wrapped = lines[j]["y"] - lines[j - 1]["y"] <= 22 and cur[0][0] < left_edge + 36
            if has_gap or later_column or short_first or column_jump or wrapped:
                if gaps:
                    second_edge = min(second_edge, cur[gaps[0]][0])
                # Two prose lines in a row end the table, even if line spacing is tight.
                if (
                    wrapped
                    and not has_gap
                    and not later_column
                    and not short_first
                    and cur[-1][2] > second_edge + 40
                    and j + 1 < len(lines)
                    and lines[j + 1]["words"]
                    and lines[j + 1]["words"][0][0] < left_edge + 36
                    and not _gaps(lines[j + 1]["words"], 8)
                    and lines[j + 1]["words"][-1][2] > second_edge + 40
                ):
                    break
                j += 1
                continue
            break
        # Headers are often vertically centred, so the label wraps above and below the bold line.
        start = i
        while start > 0 and lines[start]["y"] - lines[start - 1]["y"] <= 20:
            prev = lines[start - 1]["words"]
            if not prev or lines[start - 1].get("heading"):
                break
            if prev[0][0] < 70:
                break
            start -= 1
        end = j
        while end < len(lines) and lines[end]["y"] - lines[end - 1]["y"] <= 20:
            nxt = lines[end]["words"]
            if not nxt or lines[end].get("heading"):
                break
            # A header wrap is short and does not begin a new body row in the first column.
            if nxt[0][0] < lines[i]["words"][0][0] + 20 and len(nxt) <= 3:
                break
            if len(nxt) > 4:
                break
            end += 1
            # Only absorb a single trailing header wrap.
            break
        region = lines[start:end]
        j = end
        if len(region) < 3:
            i = origin + 1
            continue
        header_guess = region[0]["bold"] and len(_gaps(region[0]["words"], 8)) >= 1
        starts = _column_starts(region[1:] if header_guess and len(region) > 2 else region)
        if len(starts) < 2:
            starts = _column_starts(region)
        if len(starts) < 2 or len(starts) > 4:
            i = origin + 1
            continue
        # A real table keeps putting a word on a column start. Ordinary prose
        # can gap once, but its later words do not return to those starts.
        aligned = 0
        for line in region:
            if any(_near_column(word[0], starts, 16) for word in line["words"]):
                aligned += 1
        if aligned < max(3, len(region) * 0.45):
            i = origin + 1
            continue

        def col_of(x: float) -> int:
            column = 0
            for idx, start in enumerate(starts):
                if x >= start - 10:
                    column = idx
            return column

        def link_for(word) -> str | None:
            cx = (word[0] + word[2]) / 2
            cy = (word[1] + word[3]) / 2
            for link in links:
                uri = link.get("uri")
                if not uri:
                    continue
                rect = link["from"]
                if rect.x0 - 1 <= cx <= rect.x1 + 1 and rect.y0 - 1 <= cy <= rect.y1 + 1:
                    return uri
            return None

        def cell_bits(words_in_cell: list) -> tuple[str, str]:
            texts = []
            htmls = []
            for word in words_in_cell:
                texts.append(word[4])
                piece = esc(word[4])
                uri = link_for(word)
                if uri:
                    piece = f'<a href="{esc(uri)}" rel="noopener noreferrer">{piece}</a>'
                htmls.append(piece)
            joiner = "" if lang == "zh" else " "
            # Chinese word tokens from PDF often already include spaces between Latin words.
            if lang == "zh":
                text = ""
                html = ""
                for idx, word in enumerate(words_in_cell):
                    glue = ""
                    prev = words_in_cell[idx - 1][4]
                    nxt = word[4]
                    if idx and prev and nxt and (
                        (prev[-1].isascii() and (nxt[0].isascii() or nxt[0] in "“\"‘("))
                        or (prev[-1] in "”\"’)" and nxt[0].isascii())
                    ):
                        glue = " "
                    text += glue + word[4]
                    html += glue + htmls[idx]
                return collapse_spaces(text), merge_anchors(html)
            return collapse_spaces(joiner.join(texts)), merge_anchors(joiner.join(htmls))

        header = region[0]["bold"] and len(_gaps(region[0]["words"], 8)) >= 1
        body = region[1:] if header else region
        if not body:
            i = origin + 1
            continue
        groups: list[list[dict]] = [[body[0]]]
        for line in body[1:]:
            if line["y"] - groups[-1][-1]["y"] > 19.8:
                groups.append([line])
            else:
                groups[-1].append(line)
        grid = []
        for group in groups:
            columns = [[] for _ in starts]
            for line in group:
                buckets = [[] for _ in starts]
                for word in line["words"]:
                    buckets[col_of(word[0])].append(word)
                for column, bucket in enumerate(buckets):
                    if bucket:
                        columns[column].append(bucket)
            grid.append(columns)

        rows = []
        html_rows = []
        if header:
            row = []
            html_row = []
            buckets = [[] for _ in starts]
            for word in region[0]["words"]:
                buckets[col_of(word[0])].append(word)
            for bucket in buckets:
                text, html = cell_bits(bucket)
                row.append(text)
                html_row.append(html)
            rows.append(row)
            html_rows.append(html_row)
        for anchor_cells in grid:
            row = []
            html_row = []
            for column_lines in anchor_cells:
                texts = []
                htmls = []
                for bucket in column_lines:
                    text, html = cell_bits(bucket)
                    texts.append(text)
                    htmls.append(html)
                row.append(join_lines(texts, lang))
                html_row.append(join_lines(htmls, lang))
            if any(row):
                rows.append(row)
                html_rows.append(html_row)
        # A wrapped citation can sit farther below its row than the usual line gap.
        # Those leftovers have an empty second cell and belong to the row above.
        kept_rows = []
        kept_html = []
        for row, html_row in zip(rows, html_rows):
            continuation = (
                kept_rows
                and row
                and row[0]
                and not any(row[1:])
                and not (kept_rows[-1] and kept_rows[-1][0] in {"Paper", "论文", "Channel", "频道"})
            )
            if continuation and not (header and len(kept_rows) == 1):
                kept_rows[-1][0] = join_lines([kept_rows[-1][0], row[0]], lang)
                if kept_html and html_row:
                    kept_html[-1][0] = join_lines([kept_html[-1][0], html_row[0]], lang)
                continue
            kept_rows.append(row)
            kept_html.append(html_row)
        rows, html_rows = kept_rows, kept_html
        if len(rows) < 2 or sum(1 for cell in rows[-1] if cell) < 1:
            i = origin + 1
            continue
        # Require at least two populated columns somewhere.
        populated = set()
        for row in rows:
            for idx, cell in enumerate(row):
                if cell:
                    populated.add(idx)
        if len(populated) < 2:
            i = origin + 1
            continue
        marked_header = bool(header)
        if not marked_header and rows:
            labels = [cell for cell in rows[0] if cell]
            if (
                len(labels) >= 2
                and all(
                    len(cell) <= 42
                    and len(re.findall(r"[\u4e00-\u9fff]", cell)) <= 16
                    and "et al" not in cell
                    and "arXiv" not in cell
                    for cell in labels
                )
                and not labels[0][:1].isdigit()
            ):
                marked_header = True
        # A centred header can sit above the first body row that detection caught.
        if not header and start > 0:
            prev = lines[start - 1]
            prev_words = prev["words"]
            if (
                prev_words
                and prev.get("bold")
                and len(_gaps(prev_words, 8)) >= 1
                and region[0]["y"] - prev["y"] <= 28
            ):
                buckets = [[] for _ in starts]
                for word in prev_words:
                    buckets[col_of(word[0])].append(word)
                header_row = []
                header_html = []
                for bucket in buckets:
                    text, html = cell_bits(bucket)
                    header_row.append(text)
                    header_html.append(html)
                if sum(1 for cell in header_row if cell) >= 2:
                    rows.insert(0, header_row)
                    html_rows.insert(0, header_html)
                    region = [prev] + region
                    marked_header = True
        y0 = min(w[1] for w in region[0]["words"]) - 1
        y1 = max(w[3] for w in region[-1]["words"]) + 1
        tables.append({
            "y0": y0,
            "y1": y1,
            "rows": rows,
            "html_rows": html_rows,
            "header": marked_header,
        })
        i = j
    return tables


def table_payload(table) -> dict | None:
    try:
        data = table.extract()
    except Exception:
        return None
    if not data or len(data) < 2:
        return None
    rows = []
    for row in data:
        cells = []
        for c in row:
            cell = (c or "").replace("\n", " ")
            cell = re.sub(r"(\w)-\s+(\w)", r"\1\2", cell)
            cells.append(collapse_spaces(cell))
        if any(cells):
            rows.append(cells)
    if len(rows) < 2:
        return None
    # Drop tables that are mostly empty extraction noise.
    width = max(len(r) for r in rows)
    if width < 2:
        return None
    return {"type": "table", "rows": rows}


def overlaps(bbox, rect) -> bool:
    x0, y0, x1, y1 = bbox
    return not (x1 < rect.x0 or x0 > rect.x1 or y1 < rect.y0 or y0 > rect.y1)


def extract_doc(lang: str) -> dict:
    pdf = pymupdf.open(SOURCES[lang])
    title_size = 25.5 if lang == "en" else 23.5
    # Collect start pages for each document title.
    starts: list[tuple[int, str]] = []
    wanted_titles_seen = 0
    # Front matter titles and chapter titles in order.
    expected_order_markers = []

    pages_lines = []
    for pi, page in enumerate(pdf):
        links = page.get_links()
        tables = detect_tables(page, links, lang)
        items = []
        for block in page.get_text("dict")["blocks"]:
            if block.get("type") != 0:
                continue
            for line in block["lines"]:
                text = "".join(s["text"] for s in line["spans"])
                size = max(s["size"] for s in line["spans"])
                bbox = line["bbox"]
                if is_page_chrome(text, size, bbox[1], page.rect.height):
                    continue
                items.append(
                    {
                        "text": text,
                        "size": size,
                        "font": line["spans"][0]["font"],
                        "bbox": bbox,
                        "html": span_html(line, links),
                        "y": bbox[1],
                    }
                )
        items.sort(key=lambda it: (round(it["y"], 1), it["bbox"][0]))
        pages_lines.append({"page": pi, "items": items, "tables": tables, "height": page.rect.height})

    # Identify document starts by large titles, skipping cover, quote, contents, part dividers.
    title_hits = []
    for page in pages_lines:
        buf = []
        buf_y = None
        for it in page["items"]:
            if title_size <= it["size"] <= 28:
                if buf and buf_y is not None and it["y"] - buf_y < 36:
                    piece = collapse_spaces(it["text"])
                    if buf and buf[-1].endswith("-"):
                        buf[-1] = buf[-1] + piece
                    else:
                        buf.append(piece)
                    buf_y = it["y"]
                else:
                    if buf:
                        title_hits.append((page["page"], " ".join(buf)))
                    buf = [collapse_spaces(it["text"])]
                    buf_y = it["y"]
            else:
                if buf:
                    title_hits.append((page["page"], " ".join(buf)))
                    buf = []
                    buf_y = None
        if buf:
            title_hits.append((page["page"], " ".join(buf)))

    # Filter glance stat numbers (size 22) — title_size is 23.5/25.5 so they are excluded.
    # Contents page title is included then dropped.
    contents_pages = {page_i for page_i, title in title_hits if title in {"Contents", "目录"}}
    if contents_pages:
        first_contents = min(contents_pages)
        # Continuation pages of the table of contents do not repeat the title.
        chapter_pages = [page_i for page_i, title in title_hits if title not in {"Contents", "目录"}]
        next_after = min((p for p in chapter_pages if p > first_contents), default=pdf.page_count)
        contents_pages = set(range(first_contents, next_after))
    filtered = []
    for page_i, title in title_hits:
        if title in {"Contents", "目录"}:
            continue
        filtered.append((page_i, title))

    if len(filtered) != len(DOCS):
        print(lang, "TITLE COUNT", len(filtered), "expected", len(DOCS))
        for i, (p, t) in enumerate(filtered):
            print(f"  {i:02} p{p+1} {t}")
        raise SystemExit(f"{lang}: title mismatch")

    documents = []
    for idx, ((slug, number), (start, title)) in enumerate(zip(DOCS, filtered)):
        end = filtered[idx + 1][0] if idx + 1 < len(filtered) else pdf.page_count
        # If the next doc starts mid... titles are at page starts except rare cases.
        # Use page range [start, next_start).
        blocks = []
        para_lines: list[str] = []
        para_html: list[str] = []
        dek_lines: list[str] = []
        dek_html: list[str] = []
        mode = "body"

        def flush_para():
            nonlocal para_lines, para_html
            if not para_lines:
                return
            text = join_lines([collapse_spaces(t) for t in para_lines], lang)
            html = join_lines(para_html, lang)
            html = merge_anchors(html)
            if text:
                blocks.append({"type": "p", "text": text, "html": html})
            para_lines = []
            para_html = []

        def flush_dek():
            nonlocal dek_lines, dek_html
            if not dek_lines:
                return
            text = join_lines([collapse_spaces(t) for t in dek_lines], lang)
            html = join_lines(dek_html, lang)
            if text:
                blocks.append({"type": "dek", "text": text, "html": merge_anchors(html)})
            dek_lines = []
            dek_html = []

        for pi in range(start, end):
            page = pages_lines[pi]
            if any(it["size"] >= 30 for it in page["items"]):
                flush_para()
                flush_dek()
                continue
            if pi in contents_pages:
                flush_para()
                flush_dek()
                continue
            table_rects = []
            table_blocks = []
            for table in page["tables"]:
                table_rects.append((table["y0"], table["y1"]))
                table_blocks.append(
                    (
                        table["y0"],
                        {
                            "type": "table",
                            "rows": table["rows"],
                            "html_rows": table["html_rows"],
                            "header": table.get("header", False),
                        },
                    )
                )

            consumed_table_ys = set()
            pending_tables = sorted(table_blocks, key=lambda x: x[0])

            def emit_tables_before(y: float):
                while pending_tables and pending_tables[0][0] <= y + 2:
                    flush_para()
                    flush_dek()
                    blocks.append(pending_tables.pop(0)[1])

            # Skip the title lines themselves.
            body_items = []
            skipping_title = pi == start
            title_bits = 0
            for it in page["items"]:
                if skipping_title and title_size <= it["size"] <= 28:
                    title_bits += 1
                    continue
                if it["size"] >= 30:
                    continue
                if skipping_title and it["size"] <= 8.2:
                    # chapter kicker
                    continue
                body_items.append(it)

            last_body_y = None
            for it in body_items:
                # Skip text that sits inside a detected table.
                inside = False
                for y0, y1 in table_rects:
                    bb = it["bbox"]
                    if bb[1] >= y0 - 2 and bb[1] <= y1 + 1:
                        inside = True
                        break
                emit_tables_before(it["y"])
                if inside:
                    continue

                size = it["size"]
                text = collapse_spaces(it["text"])
                font = it["font"]

                # Section heading
                if (lang == "en" and 12.6 <= size <= 14.2 and "SemiBold" in font) or (
                    lang == "zh" and 12.2 <= size <= 14.5 and ("Bold" in font or "SemiBold" in font)
                ):
                    flush_para()
                    flush_dek()
                    blocks.append({"type": "h2", "text": text})
                    mode = "body"
                    continue

                # Callout label: tracked small caps
                letters = re.sub(r"[^A-Za-z]", "", text)
                if lang == "en" and size <= 8.6 and letters and letters.isupper() and len(letters) > 8:
                    flush_para()
                    flush_dek()
                    label = re.sub(r"\s+", " ", text)
                    # tracked caps come through with spaces between letters
                    if label.count(" ") > len(label) / 3:
                        label = re.sub(r"(?<=\b\w) (?=\w\b)", "", label)
                        label = re.sub(r"\s{2,}", " ", label)
                    cleaned = untrack_label(label)
                    if cleaned:
                        blocks.append({"type": "label", "text": cleaned})
                    continue

                # Dek under chapter title
                if size >= 12.0 and size < title_size and not para_lines and not blocks:
                    dek_lines.append(text)
                    dek_html.append(it["html"])
                    continue

                if dek_lines:
                    flush_dek()

                if last_body_y is not None and it["y"] - last_body_y > 8 and para_lines:
                    flush_para()
                last_body_y = it["bbox"][3]
                para_lines.append(text)
                para_html.append(collapse_spaces(it["html"]) if lang == "zh" else it["html"].strip())

            # leftover tables
            while pending_tables:
                flush_para()
                flush_dek()
                blocks.append(pending_tables.pop(0)[1])
            flush_para()
            flush_dek()


        # Merge paragraphs that were split only because a page ended mid-sentence.
        merged = []
        for block in blocks:
            if (
                merged
                and block["type"] == "p"
                and merged[-1]["type"] == "p"
                and merged[-1]["text"]
                and merged[-1]["text"][-1] not in ".?!:;”\"')]）。！？；"
                and block["text"]
                and (block["text"][0].islower() or lang == "zh")
            ):
                joiner = "" if lang == "zh" else " "
                merged[-1]["text"] = join_lines([merged[-1]["text"], block["text"]], lang)
                merged[-1]["html"] = join_lines([merged[-1]["html"], block["html"]], lang)
            else:
                merged.append(block)

        if slug == "glossary":
            restored = []
            seen_b = False
            inserted_c = False
            for block in merged:
                heading = block.get("text", "").strip()
                body = block.get("text", "").strip()
                if block.get("type") == "h2" and heading == "B":
                    seen_b = True
                if (
                    seen_b
                    and not inserted_c
                    and block.get("type") == "p"
                    and ("Chain of thought" in body[:24] or "chain of thought" in body[:24])
                ):
                    restored.append({"type": "h2", "text": "C"})
                    inserted_c = True
                if block.get("type") == "h2" and heading == "D":
                    seen_b = False
                restored.append(block)
            merged = restored

        if True:
            for block in merged:
                if "text" in block:
                    block["text"] = join_lines([block["text"]], lang)
                if "html" in block:
                    block["html"] = join_lines([block["html"]], lang)
                if "text" in block:
                    block["text"] = block["text"].replace("**", "")
                if "html" in block:
                    block["html"] = block["html"].replace("**", "")
                if block.get("type") == "table":
                    block["rows"] = [[join_lines([cell], lang) for cell in row] for row in block["rows"]]
                    block["html_rows"] = [[join_lines([cell], lang) for cell in row] for row in block.get("html_rows", [])]

        documents.append(
            {
                "slug": slug,
                "number": number,
                "title": title,
                "blocks": merged,
            }
        )

    return {
        "lang": lang,
        "parts": PARTS[lang],
        "docs": documents,
    }


def main() -> None:
    out_dir = ROOT / "src" / "content"
    out_dir.mkdir(parents=True, exist_ok=True)
    for lang in ("en", "zh"):
        data = extract_doc(lang)
        path = out_dir / f"{lang}.json"
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        nblocks = sum(len(d["blocks"]) for d in data["docs"])
        print(lang, "docs", len(data["docs"]), "blocks", nblocks, "->", path)


if __name__ == "__main__":
    main()
