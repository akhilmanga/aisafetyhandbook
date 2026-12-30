"use client";

import Link from "next/link";
import { Button } from "@/components/ui/button";
import { SiteFooter } from "@/components/site-footer";
import { docHref, getHandbook, homeHref, otherLang, type Lang } from "@/lib/handbook";
import { landing } from "@/lib/landing";

export function LandingPage({ lang }: { lang: Lang }) {
  const copy = landing[lang];
  const book = getHandbook(lang);
  const other = otherLang(lang);

  return (
    <div className="landing min-h-screen bg-[#DFE8F6] text-[#102033]">
      <header className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-5 py-5">
        <p className="text-xs font-medium tracking-[0.18em] text-[#1d4f86] uppercase">{copy.kicker}</p>
        <Link href={homeHref(other)} className="shrink-0 text-sm text-[#102033] underline-offset-4 hover:underline">
          {copy.other}
        </Link>
      </header>

      <main className="mx-auto max-w-6xl px-5 pb-16">
        <section className="grid gap-10 border-y border-[#408BDF]/30 py-12 lg:grid-cols-[1.15fr_0.85fr] lg:items-end">
          <div>
            <p className="mb-4 text-sm tracking-[0.18em] text-[#408BDF]">V1</p>
            <h1 className="max-w-xl font-[family-name:var(--font-serif)] text-5xl leading-[0.95] tracking-tight text-[#102033] sm:text-7xl">
              {copy.title}
            </h1>
            <p className="mt-6 max-w-lg text-lg leading-relaxed text-[#1c334d]">{copy.dek}</p>
            <div className="mt-8 flex flex-wrap gap-3">
              <Button
                className="h-11 rounded-none bg-[#408BDF] px-5 text-white hover:bg-[#2f74c4]"
                onClick={() => {
                  window.location.href = docHref(lang, "what-ai-safety-is");
                }}
              >
                {copy.enter}
              </Button>
              <Button
                variant="outline"
                className="h-11 rounded-none border-[#408BDF] bg-[#BAD3F1] px-5 text-[#102033] hover:bg-[#a9c8ec]"
                onClick={() => {
                  window.location.href = copy.pdfHref;
                }}
              >
                {copy.pdf}
              </Button>
            </div>
          </div>

          <ol className="grid gap-2">
            {book.parts.map((part) => (
              <li key={part.id}>
                <Link
                  href={docHref(lang, part.slugs[0])}
                  className="flex items-baseline justify-between gap-4 bg-[#BAD3F1] px-4 py-3 transition-colors hover:bg-[#408BDF] hover:text-white"
                >
                  <span className="text-xs tracking-[0.16em]">{part.id === "ref" ? "··" : part.id}</span>
                  <span className="flex-1 font-[family-name:var(--font-serif)] text-lg">{part.title}</span>
                  <span className="text-xs opacity-70">{part.slugs.length}</span>
                </Link>
              </li>
            ))}
          </ol>
        </section>

        <section className="py-12">
          <h2 className="mb-5 font-[family-name:var(--font-serif)] text-2xl text-[#102033]">{copy.factsTitle}</h2>
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            {copy.facts.map((fact) => {
              const external = fact.href.startsWith("http");
              const className = "block h-full bg-white/70 p-4 ring-1 ring-[#408BDF]/20 transition hover:bg-white";
              const body = (
                <>
                  <p className="font-[family-name:var(--font-serif)] text-3xl text-[#408BDF]">{fact.value}</p>
                  <p className="mt-3 text-sm leading-relaxed text-[#1c334d]">{fact.label}</p>
                </>
              );
              return external ? (
                <a key={fact.value + fact.label} href={fact.href} className={className} target="_blank" rel="noopener noreferrer">
                  {body}
                </a>
              ) : (
                <Link key={fact.value + fact.label} href={fact.href} className={className}>
                  {body}
                </Link>
              );
            })}
          </div>
        </section>

        <section className="grid gap-8 border-t border-[#408BDF]/30 py-10 lg:grid-cols-2">
          <div>
            <h2 className="font-[family-name:var(--font-serif)] text-2xl">{copy.pathsTitle}</h2>
            <ul className="mt-4 divide-y divide-[#408BDF]/20">
              {copy.paths.map((path) => (
                <li key={path.who}>
                  <Link href={docHref(lang, path.go)} className="flex flex-col gap-1 py-3 hover:text-[#1d4f86]">
                    <span className="font-medium">{path.who}</span>
                    <span className="text-sm text-[#1c334d]">{path.note}</span>
                  </Link>
                </li>
              ))}
            </ul>
          </div>
          <div className="bg-[#408BDF] p-6 text-white">
            <p className="text-xs tracking-[0.18em] uppercase">{copy.partsTitle}</p>
            <p className="mt-4 font-[family-name:var(--font-serif)] text-3xl leading-tight">
              {lang === "zh" ? "34 章，外加术语、年表与常见问题。" : "34 chapters, plus the glossary, the timeline and the questions newcomers ask."}
            </p>
            <p className="mt-4 text-sm leading-relaxed text-white/90">
              {lang === "zh"
                ? "每一项读者可能想核对的事实，都尽量链到原始来源。视频和博客只在它们本身就是最好来源时出现。"
                : "Claims a reader may want to check link to the primary source. Videos and blog posts appear only when they are themselves the best source."}
            </p>
            <Link href={docHref(lang, "field-at-a-glance")} className="mt-6 inline-block text-sm underline underline-offset-4">
              {lang === "zh" ? "领域概览" : "The field at a glance"}
            </Link>
          </div>
        </section>
      </main>
      <SiteFooter tone="landing" />
    </div>
  );
}
