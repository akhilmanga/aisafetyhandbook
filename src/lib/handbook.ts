import en from "@/content/en.json";
import zh from "@/content/zh.json";

export type Lang = "en" | "zh";

export type Block =
  | { type: "p" | "dek"; text: string; html: string }
  | { type: "h2" | "label"; text: string }
  | { type: "table"; rows: string[][]; html_rows?: string[][]; header?: boolean };

export type Doc = {
  slug: string;
  number: string;
  title: string;
  blocks: Block[];
};

export type Part = {
  id: string;
  title: string;
  slugs: string[];
};

export type Handbook = {
  lang: Lang;
  parts: Part[];
  docs: Doc[];
};

const books: Record<Lang, Handbook> = {
  en: en as Handbook,
  zh: zh as Handbook,
};

export function getHandbook(lang: Lang): Handbook {
  return books[lang];
}

export function getDoc(lang: Lang, slug: string): Doc | undefined {
  return books[lang].docs.find((doc) => doc.slug === slug);
}

export function docHref(lang: Lang, slug: string): string {
  return lang === "zh" ? `/zh/read/${slug}` : `/read/${slug}`;
}

export function homeHref(lang: Lang): string {
  return lang === "zh" ? "/zh" : "/";
}

export function otherLang(lang: Lang): Lang {
  return lang === "en" ? "zh" : "en";
}

export function chapterLabel(doc: Doc, lang: Lang): string {
  if (/^\d+$/.test(doc.number)) {
    return lang === "zh" ? `第 ${doc.number} 章` : `Chapter ${doc.number}`;
  }
  return lang === "zh" ? "参考" : "Reference";
}

export function adjacent(lang: Lang, slug: string): { prev?: Doc; next?: Doc } {
  const docs = books[lang].docs;
  const index = docs.findIndex((doc) => doc.slug === slug);
  return {
    prev: index > 0 ? docs[index - 1] : undefined,
    next: index >= 0 && index < docs.length - 1 ? docs[index + 1] : undefined,
  };
}

export function searchIndex(lang: Lang) {
  return books[lang].docs.map((doc) => ({
    slug: doc.slug,
    title: doc.title,
    number: doc.number,
    text: doc.blocks
      .map((block) => ("text" in block ? block.text : block.rows.flat().join(" ")))
      .join(" ")
      .slice(0, 4000),
  }));
}
