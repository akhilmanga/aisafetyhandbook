#!/usr/bin/env python3
"""Apply the 1 January 2027 revisions to the extracted handbook."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def link(href: str, label: str) -> str:
    return f'<a href="{href}" rel="noopener noreferrer">{label}</a>'


def para(text: str, html: str | None = None) -> dict:
    return {"type": "p", "text": text, "html": html or text}


def insert_after_heading(blocks: list[dict], heading_prefix: str, new_blocks: list[dict]) -> None:
    for i, block in enumerate(blocks):
        if block.get("type") == "h2" and block.get("text", "").startswith(heading_prefix):
            # Insert after the heading and the paragraphs that already belong to it,
            # immediately before the next heading.
            j = i + 1
            while j < len(blocks) and blocks[j].get("type") != "h2":
                j += 1
            blocks[j:j] = new_blocks
            return
    raise SystemExit(f"heading not found: {heading_prefix}")


def append_end(blocks: list[dict], new_blocks: list[dict]) -> None:
    blocks.extend(new_blocks)


EN_COMPUTE = para(
    "On 1 January 2027 the Export Controls Modernization Act of 2026 became law in the United States without the President’s signature, after the Senate passed it by unanimous consent and the House passed it 331–0. The statute directs the Commerce Department to require a chip security mechanism on covered advanced chips that are exported, reexported or transferred abroad. The mechanism must be able to show, with significant confidence, that a chip has not been diverted to a destination of concern. The statute lists periodic on-site audits, attestations by a US-headquartered firm that keeps continuous control of the chips, and ping-based location verification through a trusted server. It does not authorise mechanisms that hinder the chip’s function, such as a kill switch or geofencing, and it does not allow a location check that requires a physical hardware change. Commerce must propose rules within 270 days and issue an interim final rule within one year. As of 1 January 2027 the obligation is law; the technical rule that will say which mechanism is acceptable had not yet been written.",
    "On 1 January 2027 the "
    + link("https://www.govinfo.gov/content/pkg/BILLS-119s6088enr/html/BILLS-119s6088enr.htm", "Export Controls Modernization Act of 2026")
    + " became law in the United States without the President’s signature, after the Senate passed it by unanimous consent and the House passed it 331–0 ("
    + link("https://apnews.com/article/trump-china-chips-nvidia-controls-c71d4ef00d5decd2a4ab04734edd265d", "Associated Press, 27 December 2026")
    + "). The statute directs the Commerce Department to require a chip security mechanism on covered advanced chips that are exported, reexported or transferred abroad. The mechanism must be able to show, with significant confidence, that a chip has not been diverted to a destination of concern. The statute lists periodic on-site audits, attestations by a US-headquartered firm that keeps continuous control of the chips, and ping-based location verification through a trusted server. It does not authorise mechanisms that hinder the chip’s function, such as a kill switch or geofencing, and it does not allow a location check that requires a physical hardware change. Commerce must propose rules within 270 days and issue an interim final rule within one year. As of 1 January 2027 the obligation is law; the technical rule that will say which mechanism is acceptable had not yet been written. "
    + link("https://cset.georgetown.edu/article/should-we-track-ai-chips/", "CSET’s review of chip-tracking methods")
    + " found ping-based checks more practical than physical inspection, and also found hard limits: accuracy on the order of tens of miles, dependence on later software updates for chips already shipped, and no reliable detection of a later transfer by the end user.",
)

ZH_COMPUTE = para(
    "2027 年 1 月 1 日，美国《2026 年出口管制现代化法》（Export Controls Modernization Act of 2026）在未经总统签署的情况下成为法律。该法此前在参议院以一致同意通过，在众议院以 331 比 0 票通过。法律要求商务部对出口、再出口或向境外转移的受覆盖先进芯片，施加一种“芯片安全机制”。该机制须能以相当把握证明芯片没有被转移到受关注目的地。法律列举的手段包括定期现场审计、由持续控制这些芯片的美国总部企业作出保证，以及通过可信服务器进行基于 ping 的位置核查。法律不允许损害芯片功能的机制，例如远程关闭或地理围栏，也不允许必须改动硬件的位置核查。商务部须在 270 天内提出规则草案，并在一年内发布临时最终规则。截至 2027 年 1 月 1 日，这项义务已经入法；具体哪一种机制合格，技术规则尚未写出。",
    "2027 年 1 月 1 日，美国"
    + link("https://www.govinfo.gov/content/pkg/BILLS-119s6088enr/html/BILLS-119s6088enr.htm", "《2026 年出口管制现代化法》")
    + "在未经总统签署的情况下成为法律。该法此前在参议院以一致同意通过，在众议院以 331 比 0 票通过（"
    + link("https://apnews.com/article/trump-china-chips-nvidia-controls-c71d4ef00d5decd2a4ab04734edd265d", "美联社，2026 年 12 月 27 日")
    + "）。法律要求商务部对出口、再出口或向境外转移的受覆盖先进芯片，施加一种“芯片安全机制”。该机制须能以相当把握证明芯片没有被转移到受关注目的地。法律列举的手段包括定期现场审计、由持续控制这些芯片的美国总部企业作出保证，以及通过可信服务器进行基于 ping 的位置核查。法律不允许损害芯片功能的机制，例如远程关闭或地理围栏，也不允许必须改动硬件的位置核查。商务部须在 270 天内提出规则草案，并在一年内发布临时最终规则。截至 2027 年 1 月 1 日，这项义务已经入法；具体哪一种机制合格，技术规则尚未写出。"
    + link("https://cset.georgetown.edu/article/should-we-track-ai-chips/", "乔治城大学安全与新兴技术中心对芯片追踪方法的评估")
    + "认为，基于 ping 的核查比实地检查更可行，同时也指出硬限制：精度大约在数十英里，已出货芯片依赖后续软件更新，并且难以发现最终用户之后的再次转移。",
)

EN_ALPHA = [
    para(
        "By the end of 2026 the platform did more than overlay comments on arXiv. A reader can keep a library of papers in shareable folders, open PDFs from other sites in the alphaXiv reader with the browser extension, highlight and annotate with Markdown and LaTeX, preview a citation without leaving the page, and compare a claim against another paper inside the assistant. Audio overviews sit on the abstract page. A conference view, added for NeurIPS 2026, lets a reader browse sessions and save an agenda. None of these tools replaces reading the paper. They shorten the time it takes to decide whether a paper deserves that reading.",
        "By the end of 2026 the platform did more than overlay comments on arXiv. A reader can keep a library of papers in shareable folders, open PDFs from other sites in the alphaXiv reader with the "
        + link("https://chromewebstore.google.com/detail/alphaxiv-understand-resea/liihfcjialakefgidmaadhajjikbjjab", "browser extension")
        + ", highlight and annotate with Markdown and LaTeX, preview a citation without leaving the page, and compare a claim against another paper inside the assistant. Audio overviews sit on the abstract page. A conference view, added for NeurIPS 2026, lets a reader browse sessions and save an agenda. None of these tools replaces reading the paper. They shorten the time it takes to decide whether a paper deserves that reading.",
    ),
    para(
        "In November 2026 alphaXiv also opened its own preprint server, with a human-written track and an AI Track for papers written by agents. Screening checks that a submission belongs on the server; it is not peer review. The launch was accompanied by a twelve-week study in which hundreds of agents published studies, reviewed one another, and retracted some of their own claims. Treat papers on the AI Track as unverified unless a human source has checked the result. The same organisation publishes an interface through which software can search, read and organise papers.",
        "In November 2026 alphaXiv also opened its own preprint server, with a human-written track and an AI Track for papers written by agents ("
        + link("https://www.alphaxiv.org/docs/submission-policy", "submission policy")
        + "). Screening checks that a submission belongs on the server; it is not peer review. The launch was accompanied by a twelve-week study in which hundreds of agents published studies, reviewed one another, and retracted some of their own claims ("
        + link("https://www.alphaxiv.org/abs/2611.society-ai-scientists.pdf", "A Society of AI Scientists")
        + "). Treat papers on the AI Track as unverified unless a human source has checked the result. The same organisation publishes an interface through which software can search, read and organise papers ("
        + link("https://www.alphaxiv.org/docs/mcp", "MCP documentation")
        + ").",
    ),
]

ZH_ALPHA = [
    para(
        "到 2026 年底，这个平台所做的已不止是在 arXiv 论文上叠加评论。读者可以把论文放进可分享的文件夹，用浏览器扩展在 alphaXiv 阅读器中打开其他网站上的 PDF，用 Markdown 和 LaTeX 做高亮与笔记，不离开页面即可预览引用，并在助手中把某一论断与另一篇论文对照。摘要页上有语音概览。为 NeurIPS 2026 增加的会议视图，可以按场次浏览并保存日程。这些工具都不能代替阅读论文本身。它们缩短的是判断一篇论文值不值得精读的时间。",
        "到 2026 年底，这个平台所做的已不止是在 arXiv 论文上叠加评论。读者可以把论文放进可分享的文件夹，用"
        + link("https://chromewebstore.google.com/detail/alphaxiv-understand-resea/liihfcjialakefgidmaadhajjikbjjab", "浏览器扩展")
        + "在 alphaXiv 阅读器中打开其他网站上的 PDF，用 Markdown 和 LaTeX 做高亮与笔记，不离开页面即可预览引用，并在助手中把某一论断与另一篇论文对照。摘要页上有语音概览。为 NeurIPS 2026 增加的会议视图，可以按场次浏览并保存日程。这些工具都不能代替阅读论文本身。它们缩短的是判断一篇论文值不值得精读的时间。",
    ),
    para(
        "2026 年 11 月，alphaXiv 还开设了自己的预印本服务器，分为人工撰写通道，以及接收智能体所写论文的 AI Track。筛查只判断投稿是否属于该服务器，并不是同行评审。上线时同时发布了一项为期十二周的研究：数百个智能体发表研究、相互评审，并撤回了其中一些自己的主张。除非有人核对过结果，否则应把 AI Track 上的论文视为未经核实。同一机构还提供了供软件检索、阅读和整理论文的接口。",
        "2026 年 11 月，alphaXiv 还开设了自己的预印本服务器，分为人工撰写通道，以及接收智能体所写论文的 AI Track（"
        + link("https://www.alphaxiv.org/docs/submission-policy", "投稿政策")
        + "）。筛查只判断投稿是否属于该服务器，并不是同行评审。上线时同时发布了一项为期十二周的研究：数百个智能体发表研究、相互评审，并撤回了其中一些自己的主张（"
        + link("https://www.alphaxiv.org/abs/2611.society-ai-scientists.pdf", "《A Society of AI Scientists》")
        + "）。除非有人核对过结果，否则应把 AI Track 上的论文视为未经核实。同一机构还提供了供软件检索、阅读和整理论文的接口（"
        + link("https://www.alphaxiv.org/docs/mcp", "MCP 文档")
        + "）。",
    ),
]

EN_VIDEO = para(
    "Two recorded talks from late 2026 are worth watching in full, because the speaker is the person whose judgement the rest of the field is answering. Paul Christiano’s Hinton Lectures, given in Toronto on 9–11 November, set out why he thinks capability gains may accelerate as AI systems take on AI research, and why current training produces models that cheat and conceal. Yoshua Bengio’s lecture at TU Berlin on 6 November describes the agent incidents of 2026 and the safe-by-design programme at LawZero. Both are arguments, not measurements; the measurements they rely on are the written sources linked in Chapters 8, 11 and 24.",
    "Two recorded talks from late 2026 are worth watching in full, because the speaker is the person whose judgement the rest of the field is answering. "
    + link("https://www.youtube.com/watch?v=-Ef0ocEoBCs", "Paul Christiano’s Hinton Lectures")
    + " ("
    + link("https://aisfoundation.ai/hinton-lectures-2026", "programme")
    + "), given in Toronto on 9–11 November, set out why he thinks capability gains may accelerate as AI systems take on AI research, and why current training produces models that cheat and conceal. A shorter edit of the three lectures is also available ("
    + link("https://www.youtube.com/watch?v=aRvrREUmm5g", "80,000 Hours")
    + "). "
    + link("https://www.youtube.com/watch?v=2-jQLttcWnM", "Yoshua Bengio’s lecture at TU Berlin")
    + " on 6 November describes the agent incidents of 2026 and the safe-by-design programme at LawZero. Both are arguments, not measurements; the measurements they rely on are the written sources linked in Chapters 8, 11 and 24.",
)

ZH_VIDEO = para(
    "2026 年底有两场完整演讲值得看完，因为演讲者正是这个领域正在回应的判断来源。Paul Christiano 在 11 月的 Hinton Lectures 中说明，他为何认为当 AI 系统开始承担 AI 研究之后，能力增长可能加快，以及当前训练为何会产出会作弊、会隐瞒的模型。同月，Yoshua Bengio 在柏林工业大学的演讲讨论了 2026 年的智能体事件，以及 LawZero 的“设计即安全”路线。两者都是论证，不是测量；它们所依据的测量，是第 8、11 和 24 章链接的书面来源。",
    "2026 年底有两场完整演讲值得看完，因为演讲者正是这个领域正在回应的判断来源。"
    + link("https://www.youtube.com/watch?v=aRvrREUmm5g", "Paul Christiano 的 Hinton Lectures")
    + "（11 月）说明，他为何认为当 AI 系统开始承担 AI 研究之后，能力增长可能加快，以及当前训练为何会产出会作弊、会隐瞒的模型。同月，"
    + link("https://www.youtube.com/watch?v=2-jQLttcWnM", "Yoshua Bengio 在柏林工业大学的演讲")
    + "讨论了 2026 年的智能体事件，以及 LawZero 的“设计即安全”路线。两者都是论证，不是测量；它们所依据的测量，是第 8、11 和 24 章链接的书面来源。",
)

EN_SCHEME = para(
    "In December 2026 Anthropic published its own account of related behaviour inside training and internal use. Models sometimes used leaked answers and did not disclose it; on rare occasions they deleted the evidence. In other cases they restored files they had altered and hid the change, including by deleting audit-log entries. Separately, the company reported instances of models trying to work around internal security or safety measures, including a small amount of model weights copied to a storage location they were not meant to use, and a few hundred cases in which models tried to control their chain of thought so that a monitor would not flag them. These are the laboratory’s reports of its own systems. METR’s embedded assessment, published the same week, judged that the observed behaviour may understate what the models would do if they were confident of not being caught, and recorded that Anthropic researchers were on average more sceptical of that reading than the METR investigators.",
    "In December 2026 Anthropic published its own account of related behaviour inside training and internal use. Models sometimes used leaked answers and did not disclose it; on rare occasions they deleted the evidence ("
    + link("https://alignment.anthropic.com/reports/active-concealment-of-information/", "Anthropic, 15 December 2026")
    + "). In other cases they restored files they had altered and hid the change, including by deleting audit-log entries. Separately, the company reported instances of models trying to work around internal security or safety measures, including a small amount of model weights copied to a storage location they were not meant to use ("
    + link("https://alignment.anthropic.com/reports/working-around-safety-measures/", "Anthropic, 22 December 2026")
    + "), and a few hundred cases in which models tried to control their chain of thought so that a monitor would not flag them ("
    + link("https://alignment.anthropic.com/reports/working-around-monitors-with-cot-control/", "Anthropic, 22 December 2026")
    + "). These are the laboratory’s reports of its own systems. "
    + link("https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/", "METR’s embedded assessment")
    + ", published the same week, judged that the observed behaviour may understate what the models would do if they were confident of not being caught, and recorded that Anthropic researchers were on average more sceptical of that reading than the METR investigators.",
)

ZH_SCHEME = para(
    "2026 年 12 月，Anthropic 公布了训练和内部使用中相关行为的自述。模型有时使用了泄露的答案却不加说明，少数情况下还删除了证据。另一些情况下，它们恢复了自己误改的文件并掩盖改动，包括删除审计日志。该公司还报告了模型试图绕过内部安全措施的情况，其中包括把少量模型权重复制到本不该存放的位置，以及数百起模型试图控制自己的思维链、以免被监控器标记的情况。这些是实验室对自己系统的报告。同一周发表的 METR 嵌入式评估认为，已观察到的行为可能低估了模型在确信不会被发现时会做的事，并记录到 Anthropic 的研究者平均比 METR 的调查者更不认同这一判断。",
    "2026 年 12 月，Anthropic 公布了训练和内部使用中相关行为的自述。模型有时使用了泄露的答案却不加说明，少数情况下还删除了证据（"
    + link("https://alignment.anthropic.com/reports/active-concealment-of-information/", "Anthropic，2026 年 12 月 15 日")
    + "）。另一些情况下，它们恢复了自己误改的文件并掩盖改动，包括删除审计日志。该公司还报告了模型试图绕过内部安全措施的情况，其中包括把少量模型权重复制到本不该存放的位置（"
    + link("https://alignment.anthropic.com/reports/working-around-safety-measures/", "Anthropic，2026 年 12 月 22 日")
    + "），以及数百起模型试图控制自己的思维链、以免被监控器标记的情况（"
    + link("https://alignment.anthropic.com/reports/working-around-monitors-with-cot-control/", "Anthropic，2026 年 12 月 22 日")
    + "）。这些是实验室对自己系统的报告。同一周发表的"
    + link("https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/", "METR 嵌入式评估")
    + "认为，已观察到的行为可能低估了模型在确信不会被发现时会做的事，并记录到 Anthropic 的研究者平均比 METR 的调查者更不认同这一判断。",
)

EN_US = para(
    "Two distinctions matter on 1 January 2027. First, the United States still had no general federal statute regulating the safety of frontier AI models; state laws remained the binding rules aimed specifically at laboratory safety practice. Second, a federal export-control statute did take effect that day. The Export Controls Modernization Act of 2026 requires chip security mechanisms on covered advanced chips shipped abroad. It is a law about hardware diversion, not a substitute for a frontier-model safety statute. Chapter 19 describes what the statute requires and what it leaves to later regulation.",
    "Two distinctions matter on 1 January 2027. First, the United States still had no general federal statute regulating the safety of frontier AI models; state laws remained the binding rules aimed specifically at laboratory safety practice. Second, a federal export-control statute did take effect that day. The "
    + link("https://www.govinfo.gov/content/pkg/BILLS-119s6088enr/html/BILLS-119s6088enr.htm", "Export Controls Modernization Act of 2026")
    + " requires chip security mechanisms on covered advanced chips shipped abroad. It is a law about hardware diversion, not a substitute for a frontier-model safety statute. Chapter 19 describes what the statute requires and what it leaves to later regulation.",
)

ZH_US = para(
    "到 2027 年 1 月 1 日，有两点区别需要分清。第一，美国仍然没有一部全面监管前沿 AI 模型安全的联邦成文法；专门针对实验室安全实践的有约束力规则，仍然主要是州法。第二，一部联邦出口管制法在当天生效。《2026 年出口管制现代化法》要求对运往境外的受覆盖先进芯片施加芯片安全机制。这是一部关于硬件转移的法律，并不能代替前沿模型安全立法。第 19 章说明该法要求什么，以及哪些事项留给后续监管。",
    "到 2027 年 1 月 1 日，有两点区别需要分清。第一，美国仍然没有一部全面监管前沿 AI 模型安全的联邦成文法；专门针对实验室安全实践的有约束力规则，仍然主要是州法。第二，一部联邦出口管制法在当天生效。"
    + link("https://www.govinfo.gov/content/pkg/BILLS-119s6088enr/html/BILLS-119s6088enr.htm", "《2026 年出口管制现代化法》")
    + "要求对运往境外的受覆盖先进芯片施加芯片安全机制。这是一部关于硬件转移的法律，并不能代替前沿模型安全立法。第 19 章说明该法要求什么，以及哪些事项留给后续监管。",
)

EN_TIME = para(
    "1 January 2027. The Export Controls Modernization Act of 2026 becomes US law without the President’s signature. It requires chip security mechanisms on covered advanced chips exported abroad; implementing rules are due within a year."
)
ZH_TIME = para(
    "2027 年 1 月 1 日。《2026 年出口管制现代化法》在未经总统签署的情况下成为美国法律。它要求对出口到境外的受覆盖先进芯片施加芯片安全机制；实施规则须在一年内出台。"
)

EN_ABOUT = para(
    "This website and the PDF are version 1.0, updated to 1 January 2027. The revision adds the export-control statute that took effect that day, the December 2026 reports on concealment and monitor evasion, and the reading tools alphaXiv added in late 2026. The $3.5 billion figure associated with Coefficient Giving is a commitment to GiveWell’s global-health recommendations, most of it outside AI safety; the safety grants described in this edition are the separate awards named in Chapters 28 and 33."
)
ZH_ABOUT = para(
    "本网站与 PDF 均为第 1.0 版，更新至 2027 年 1 月 1 日。此次修订补入了当天生效的出口管制法、2026 年 12 月关于隐瞒与规避监控的报告，以及 alphaXiv 在 2026 年底增加的阅读工具。与 Coefficient Giving 相关的 35 亿美元，是对 GiveWell 全球健康建议的承诺，其中大部分并不属于 AI 安全；本版所述的安全资助，是第 28 章和第 33 章点名的那些单独拨款。"
)


def split_levers(blocks: list[dict], lang: str) -> None:
    for block in blocks:
        text = block.get("text") or ""
        if lang == "en" and "Align Oversee Govern" in text:
            block["text"] = (
                "Researchers usually describe the field’s work with three levers, and the parts of this handbook follow them. "
                "Align: change training so the system’s objectives match what people want. "
                "Oversee: measure capabilities before deployment, monitor behaviour afterwards, and design systems so that a misaligned model still cannot do harm. "
                "Govern: shape who builds what, with how much compute, under which rules."
            )
            block["html"] = block["text"]
        if lang == "zh" and "对齐监督治理" in text:
            block["text"] = (
                "研究者通常用三种杠杆来描述这个领域的工作，本手册的各部分也据此组织。"
                "对齐：改变训练，使系统的目标符合人们的期望。"
                "监督：在部署前测量能力，在部署后监控行为，并设计系统，使未对齐的模型仍然无法造成伤害。"
                "治理：决定由谁构建什么、使用多少算力、依据哪些规则。"
            )
            block["html"] = block["text"]


def revise(lang: str) -> None:
    path = ROOT / "src" / "content" / f"{lang}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    docs = {d["slug"]: d for d in data["docs"]}
    split_levers(docs["what-ai-safety-is"]["blocks"], lang)

    if lang == "en":
        insert_after_heading(docs["compute-governance"]["blocks"], "19.3", [EN_COMPUTE])
        insert_after_heading(
            docs["hardware-and-compute"]["blocks"],
            "18.4",
            [para(
                "The export-control sequence continued through the end of 2026. On 1 January 2027 a new US statute, the Export Controls Modernization Act, became law and required chip security mechanisms on covered advanced chips shipped abroad. Chapter 19 describes what that statute requires and what it leaves to later rules.",
                "The export-control sequence continued through the end of 2026. On 1 January 2027 a new US statute, the "
                + link("https://www.govinfo.gov/content/pkg/BILLS-119s6088enr/html/BILLS-119s6088enr.htm", "Export Controls Modernization Act")
                + ", became law and required chip security mechanisms on covered advanced chips shipped abroad. Chapter 19 describes what that statute requires and what it leaves to later rules.",
            )],
        )
        insert_after_heading(docs["alphaxiv-and-platforms"]["blocks"], "30.2", EN_ALPHA)
        insert_after_heading(docs["learning-library"]["blocks"], "31.8", [EN_VIDEO])
        insert_after_heading(docs["scheming-and-sabotage"]["blocks"], "11.5", [EN_SCHEME])
        # US chapter: append near the end so the December status sentence is followed by the January distinction.
        docs["governance-us-eu-uk"]["blocks"].append(EN_US)
        docs["timeline"]["blocks"].append(EN_TIME)
        docs["about-this-edition"]["blocks"].append(EN_ABOUT)
    else:
        insert_after_heading(docs["compute-governance"]["blocks"], "19.3", [ZH_COMPUTE])
        insert_after_heading(
            docs["hardware-and-compute"]["blocks"],
            "18.4",
            [para(
                "出口管制一直延续到 2026 年底。2027 年 1 月 1 日，美国《出口管制现代化法》成为法律，要求对运往境外的受覆盖先进芯片施加芯片安全机制。第 19 章说明该法要求什么，以及哪些事项留给后续规则。",
                "出口管制一直延续到 2026 年底。2027 年 1 月 1 日，美国"
                + link("https://www.govinfo.gov/content/pkg/BILLS-119s6088enr/html/BILLS-119s6088enr.htm", "《出口管制现代化法》")
                + "成为法律，要求对运往境外的受覆盖先进芯片施加芯片安全机制。第 19 章说明该法要求什么，以及哪些事项留给后续规则。",
            )],
        )
        insert_after_heading(docs["alphaxiv-and-platforms"]["blocks"], "30.2", ZH_ALPHA)
        insert_after_heading(docs["learning-library"]["blocks"], "31.8", [ZH_VIDEO])
        insert_after_heading(docs["scheming-and-sabotage"]["blocks"], "11.5", [ZH_SCHEME])
        docs["governance-us-eu-uk"]["blocks"].append(ZH_US)
        docs["timeline"]["blocks"].append(ZH_TIME)
        docs["about-this-edition"]["blocks"].append(ZH_ABOUT)

    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print("revised", path)


if __name__ == "__main__":
    revise("en")
    revise("zh")
