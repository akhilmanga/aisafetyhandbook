import Link from "next/link";
import { HandbookSearch } from "@/components/handbook-search";
import { SafeHtml } from "@/components/safe-html";
import { SiteFooter } from "@/components/site-footer";
import {
  adjacent,
  chapterLabel,
  docHref,
  getHandbook,
  homeHref,
  otherLang,
  searchIndex,
  type Block,
  type Doc,
  type Lang,
} from "@/lib/handbook";

function withContinuedHeaders(blocks: Block[]): Block[] {
  let previous: Extract<Block, { type: "table" }> | null = null;
  return blocks.map((block) => {
    if (block.type !== "table") return block;
    if (block.header) {
      previous = block;
      return block;
    }
    if (previous && previous.rows[0]?.length === block.rows[0]?.length && previous.rows[0]) {
      const continued = {
        ...block,
        header: true,
        rows: [previous.rows[0], ...block.rows],
        html_rows: previous.html_rows?.[0]
          ? [previous.html_rows[0], ...(block.html_rows ?? block.rows)]
          : block.html_rows,
      };
      previous = continued;
      return continued;
    }
    previous = block;
    return block;
  });
}

function visibleBlocks(doc: Doc): Block[] {
  if (doc.slug === "field-at-a-glance") {
    return [];
  }
  if (doc.slug === "how-to-use") {
    return doc.blocks.filter((block) => {
      const text = "text" in block ? block.text : "";
      if (text.startsWith("Part What it covers") || text.startsWith("部分涵盖内容")) return false;
      if (text.startsWith("If you are") || text.startsWith("本书可以从头到尾通读")) return false;
      if (block.type === "table") return false;
      return true;
    });
  }
  return withContinuedHeaders(doc.blocks);
}

function BlockView({ block }: { block: Block }) {
  if (block.type === "h2") {
    return <h2 className="mt-10 font-[family-name:var(--font-serif)] text-2xl text-[#141414]">{block.text}</h2>;
  }
  if (block.type === "label") {
    return <p className="mt-8 text-xs font-semibold tracking-[0.16em] text-[#141414] uppercase">{block.text}</p>;
  }
  if (block.type === "dek") {
    return (
      <p className="mt-5 text-xl leading-relaxed text-[#141414]">
        <SafeHtml html={block.html} />
      </p>
    );
  }
  if (block.type === "table") {
    return (
      <div className="mt-6 overflow-x-auto">
        <table className="w-full border-collapse text-left text-sm">
          <tbody>
            {block.rows.map((row, i) => (
              <tr key={i} className="border-b border-black/10">
                {row.map((cell, j) => {
                  const html = "html_rows" in block ? block.html_rows?.[i]?.[j] : undefined;
                  const header = Boolean(block.header) && i === 0;
                  const Cell = header ? "th" : "td";
                  return (
                    <Cell key={j} className={`px-2 py-2 align-top text-[#141414] ${header ? "font-semibold" : ""}`}>
                      {html ? <SafeHtml html={html} /> : cell}
                    </Cell>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  }
  return (
    <p className="mt-4 text-[1.05rem] leading-8 text-[#141414]">
        <SafeHtml html={"html" in block ? block.html : block.text} />
    </p>
  );
}

function Instruments({ lang }: { lang: Lang }) {
  const rows =
    lang === "zh"
      ? [
          ["《欧盟人工智能法案》通用模型章节", "技术文档、版权政策与训练内容摘要；超过算力门槛的模型还有额外的评估、安全保障与事故报告义务。"],
          ["美国《出口管制现代化法》", "2027 年 1 月 1 日生效。要求对出口的受覆盖先进芯片施加芯片安全机制。实施规则尚未写出。"],
          ["加州 SB 53", "前沿实验室须公布安全承诺框架、报告重大安全事故，并说明举报人政策。"],
          ["实验室框架（自愿）", "Anthropic 负责任扩展政策、OpenAI 准备框架与安全论证、Google DeepMind 前沿安全框架。"],
        ]
      : [
          ["EU AI Act, general-purpose chapter", "Technical documentation, a copyright policy and a training-content summary; extra evaluation, security and incident duties above the compute threshold."],
          ["US Export Controls Modernization Act", "In force on 1 January 2027. Requires chip security mechanisms on covered advanced chips shipped abroad. The implementing rule is not yet written."],
          ["California SB 53", "Frontier laboratories publish a safety framework, report critical incidents, and state a whistleblower policy."],
          ["Laboratory frameworks, voluntary", "Anthropic’s Responsible Scaling Policy, OpenAI’s preparedness framework and safety cases, Google DeepMind’s Frontier Safety Framework."],
        ];
  return (
    <div className="mt-10">
      <h2 className="font-[family-name:var(--font-serif)] text-2xl">
        {lang === "zh" ? "约束前沿实验室的文书" : "Instruments that bind frontier laboratories"}
      </h2>
      <dl className="mt-4 divide-y divide-black/10">
        {rows.map(([name, detail]) => (
          <div key={name} className="grid gap-1 py-3 sm:grid-cols-[220px_1fr]">
            <dt className="font-medium">{name}</dt>
            <dd className="text-sm leading-relaxed">{detail}</dd>
          </div>
        ))}
      </dl>
    </div>
  );
}

function Glance({ lang }: { lang: Lang }) {
  const facts =
    lang === "zh"
      ? [
          ["3.6 个月", "软件任务时长的翻倍时间"],
          ["4% → 41%", "Remote Labor Index，2026 年 1 月至 11 月"],
          ["100+", "《国际 AI 安全报告 2026》的作者"],
          ["2027 年 1 月 1 日", "美国芯片安全机制法律生效"],
        ]
      : [
          ["3.6 months", "Doubling time of agent software-task length"],
          ["4% → 41%", "Remote Labor Index, January to November 2026"],
          ["100+", "Authors of the International AI Safety Report 2026"],
          ["1 January 2027", "US chip-security statute takes effect"],
        ];
  return (
    <div className="mt-8 grid gap-3 sm:grid-cols-2">
      {facts.map(([value, label]) => (
        <div key={value} className="border-t-2 border-[#141414] pt-3">
          <p className="font-[family-name:var(--font-serif)] text-3xl text-[#141414]">{value}</p>
          <p className="mt-1 text-sm text-[#141414]">{label}</p>
        </div>
      ))}
    </div>
  );
}

function HowToUseLists({ lang }: { lang: Lang }) {
  const book = getHandbook(lang);
  const paths =
    lang === "zh"
      ? [
          ["初次接触", "how-to-use", "第一部分，然后按顺序读第二部分"],
          ["工程师或研究者", "how-modern-ai-works", "第 3 章，然后读与你专业相关的章节"],
          ["政策研究者", "safety-frameworks", "第 13 章和第五部分"],
          ["安全保障从业者", "hardware-and-compute", "第四部分"],
          ["考虑以此为业", "career-roadmaps", "第一部分和第九部分"],
        ]
      : [
          ["New to the field", "what-ai-safety-is", "Part I, then Part II in order"],
          ["Engineer or researcher", "how-modern-ai-works", "Chapter 3, then the chapters that match your work"],
          ["Policy researcher", "safety-frameworks", "Chapter 13 and Part V"],
          ["Security professional", "hardware-and-compute", "Part IV"],
          ["Considering a career", "career-roadmaps", "Parts I and IX"],
        ];
  return (
    <div className="mt-8 space-y-8">
      <div>
        <h2 className="font-[family-name:var(--font-serif)] text-2xl">{lang === "zh" ? "各部分" : "The parts"}</h2>
        <ul className="mt-3 divide-y divide-black/10">
          {book.parts.map((part) => (
            <li key={part.id} className="py-2">
              <Link href={docHref(lang, part.slugs[0])} className="font-medium hover:underline">
                {part.id === "ref" ? "" : `${part.id} · `}
                {part.title}
              </Link>
            </li>
          ))}
        </ul>
      </div>
      <div>
        <h2 className="font-[family-name:var(--font-serif)] text-2xl">{lang === "zh" ? "阅读路线" : "Reading paths"}</h2>
        <ul className="mt-3 space-y-3">
          {paths.map(([who, slug, note]) => (
            <li key={who}>
              <Link href={docHref(lang, slug)} className="font-medium hover:underline">
                {who}
              </Link>
              <p className="text-sm">{note}</p>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}

function navLabel(number: string): string {
  return /^\d+$/.test(number) ? `${number}  ` : "";
}

function ContentsNav({ lang, doc, book }: { lang: Lang; doc: Doc; book: ReturnType<typeof getHandbook> }) {
  return (
    <div className="space-y-4">
      {book.parts.map((part) => (
        <div key={part.id}>
          <p className="text-xs font-semibold">{part.title}</p>
          <ul className="mt-1 space-y-1">
            {part.slugs.map((slug) => {
              const item = book.docs.find((entry) => entry.slug === slug);
              if (!item) return null;
              const active = item.slug === doc.slug;
              return (
                <li key={slug}>
                  <Link
                    href={docHref(lang, slug)}
                    className={`block text-sm leading-snug ${active ? "font-semibold underline" : "text-black/75 hover:text-black"}`}
                  >
                    {navLabel(item.number)}
                    {item.title}
                  </Link>
                </li>
              );
            })}
          </ul>
        </div>
      ))}
      <div>
        <p className="text-xs font-semibold">{lang === "zh" ? "开始之前" : "Before you begin"}</p>
        <ul className="mt-1 space-y-1">
          {["how-to-use", "field-at-a-glance"].map((slug) => {
            const item = book.docs.find((entry) => entry.slug === slug);
            if (!item) return null;
            return (
              <li key={slug}>
                <Link href={docHref(lang, slug)} className={`block text-sm ${item.slug === doc.slug ? "font-semibold underline" : "text-black/75"}`}>
                  {item.title}
                </Link>
              </li>
            );
          })}
        </ul>
      </div>
    </div>
  );
}

export function Reader({ lang, doc }: { lang: Lang; doc: Doc }) {
  const book = getHandbook(lang);
  const { prev, next } = adjacent(lang, doc.slug);
  const other = otherLang(lang);
  const otherDoc = getHandbook(other).docs.find((item) => item.slug === doc.slug);

  return (
    <div className="min-h-screen bg-[#F4EFE4] text-[#141414]">
      <header className="sticky top-0 z-20 border-b border-black/10 bg-[#F4EFE4]/95 backdrop-blur">
        <div className="mx-auto flex max-w-6xl flex-col gap-3 px-4 py-3 lg:flex-row lg:items-center lg:justify-between">
          <div className="flex items-center justify-between gap-4">
            <Link href={homeHref(lang)} className="font-[family-name:var(--font-serif)] text-lg">
              {lang === "zh" ? "AI 安全手册" : "AI Safety Handbook"}
            </Link>
            <Link href={otherDoc ? docHref(other, doc.slug) : homeHref(other)} className="text-sm underline-offset-4 hover:underline lg:hidden">
              {lang === "zh" ? "English" : "中文"}
            </Link>
          </div>
          <HandbookSearch
            lang={lang}
            items={searchIndex(lang)}
            placeholder={lang === "zh" ? "搜索章节" : "Search the handbook"}
          />
          <Link href={otherDoc ? docHref(other, doc.slug) : homeHref(other)} className="hidden text-sm underline-offset-4 hover:underline lg:inline">
            {lang === "zh" ? "English" : "中文"}
          </Link>
        </div>
      </header>

      <div className="mx-auto grid max-w-6xl gap-8 px-4 py-8 lg:grid-cols-[240px_minmax(0,1fr)]">
        <nav className="lg:sticky lg:top-24 lg:max-h-[calc(100vh-7rem)] lg:overflow-auto" aria-label={lang === "zh" ? "目录" : "Contents"}>
          <details className="group lg:hidden">
            <summary className="cursor-pointer text-sm font-medium">
              <span className="group-open:hidden">{lang === "zh" ? "打开目录" : "Open contents"}</span>
              <span className="hidden group-open:inline">{lang === "zh" ? "收起目录" : "Close contents"}</span>
            </summary>
            <div className="mt-3">
              <ContentsNav lang={lang} doc={doc} book={book} />
            </div>
          </details>
          <div className="hidden lg:block">
            <p className="mb-3 text-xs tracking-[0.16em] uppercase">{lang === "zh" ? "目录" : "Contents"}</p>
            <ContentsNav lang={lang} doc={doc} book={book} />
          </div>
        </nav>

        <article className="min-w-0 pb-8">
          <p className="text-xs tracking-[0.16em] uppercase">{chapterLabel(doc, lang)}</p>
          <h1 className="mt-2 font-[family-name:var(--font-serif)] text-4xl leading-tight text-[#141414] sm:text-5xl">{doc.title}</h1>
          {doc.slug === "field-at-a-glance" && (
            <>
              <p className="mt-5 text-lg leading-relaxed">
                {lang === "zh"
                  ? "下面这些数字截至 2027 年 1 月 1 日。估计值和预测值都链到其来源；方法写在被链接的文件里。"
                  : "These figures are current as of 1 January 2027. Estimates and forecasts link to the source that states the method."}
              </p>
              <Glance lang={lang} />
              <Instruments lang={lang} />
            </>
          )}
          {doc.slug === "how-to-use" && <HowToUseLists lang={lang} />}
          <div className="handbook-prose mt-2">
            {visibleBlocks(doc).map((block, index) => (
              <BlockView key={index} block={block} />
            ))}
          </div>
          <div className="mt-12 flex flex-col gap-3 border-t border-black/10 pt-6 sm:flex-row sm:justify-between">
            {prev ? (
              <Link href={docHref(lang, prev.slug)} className="text-sm hover:underline">
                ← {prev.title}
              </Link>
            ) : (
              <span />
            )}
            {next ? (
              <Link href={docHref(lang, next.slug)} className="text-sm hover:underline sm:text-right">
                {next.title} →
              </Link>
            ) : null}
          </div>
        </article>
      </div>
      <SiteFooter tone="read" />
    </div>
  );
}
