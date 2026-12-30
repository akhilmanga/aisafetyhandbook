"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import { Input } from "@/components/ui/input";
import { docHref, type Lang } from "@/lib/handbook";

type Item = { slug: string; title: string; number: string; text: string };

export function HandbookSearch({
  lang,
  items,
  placeholder,
}: {
  lang: Lang;
  items: Item[];
  placeholder: string;
}) {
  const [query, setQuery] = useState("");
  const results = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (q.length < 2) return [];
    return items
      .filter((item) => item.title.toLowerCase().includes(q) || item.text.toLowerCase().includes(q))
      .slice(0, 8);
  }, [items, query]);

  return (
    <div className="relative w-full max-w-md">
      <Input
        value={query}
        onChange={(event) => setQuery(event.target.value)}
        placeholder={placeholder}
        aria-label={placeholder}
        className="h-11 rounded-none border-black/20 bg-[#F7F1E6] text-[#141414] placeholder:text-black/45"
      />
      {results.length > 0 && (
        <ul className="absolute z-30 mt-1 max-h-80 w-full overflow-auto border border-black/10 bg-[#F7F1E6] shadow-lg">
          {results.map((item) => (
            <li key={item.slug}>
              <Link
                href={docHref(lang, item.slug)}
                className="block px-3 py-2 text-sm text-[#141414] hover:bg-[#EFE4D2]"
                onClick={() => setQuery("")}
              >
                {/^\d+$/.test(item.number) ? <span className="mr-2 text-black/45">{item.number}</span> : null}
                {item.title}
              </Link>
            </li>
          ))}
        </ul>
      )}
      {query.trim().length >= 2 && results.length === 0 && (
        <p className="absolute z-30 mt-1 w-full border border-black/10 bg-[#F7F1E6] px-3 py-2 text-sm text-black/60">
          {lang === "zh" ? "没有找到相符的章节。" : "No chapter matches that search."}
        </p>
      )}
    </div>
  );
}
