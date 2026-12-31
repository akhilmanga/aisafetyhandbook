import Link from "next/link";
import { SiteFooter } from "@/components/site-footer";
import { homeHref, type Lang } from "@/lib/handbook";
import { landing } from "@/lib/landing";

export function PdfViewer({ lang }: { lang: Lang }) {
  const copy = landing[lang];
  const zh = lang === "zh";

  return (
    <div className="flex min-h-screen flex-col bg-[#F4EFE4] text-[#141414]">
      <header className="sticky top-0 z-20 border-b border-black/10 bg-[#DFE8F6] px-5 py-4 text-[#102033]">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3">
          <div>
            <p className="text-xs font-medium tracking-[0.18em] text-[#1d4f86] uppercase">{copy.title}</p>
            <h1 className="mt-1 font-[family-name:var(--font-serif)] text-2xl">{zh ? "手册 PDF" : "Handbook PDF"}</h1>
          </div>
          <div className="flex flex-wrap items-center gap-4 text-sm">
            <Link href={homeHref(lang)} className="underline-offset-4 hover:underline">
              {zh ? "返回手册" : "Back to the handbook"}
            </Link>
            <a href={copy.pdfFile} target="_blank" rel="noopener noreferrer" className="underline-offset-4 hover:underline">
              {zh ? "在新标签页打开" : "Open in a new tab"}
            </a>
            <a href={copy.pdfFile} download className="bg-[#408BDF] px-4 py-2 text-white hover:bg-[#2f74c4]">
              {zh ? "下载 PDF" : "Download the PDF"}
            </a>
          </div>
        </div>
      </header>
      <main className="mx-auto flex w-full max-w-6xl flex-1 flex-col px-3 py-4 sm:px-5">
        <p className="mb-3 hidden text-sm text-[#1c334d] md:block">
          {zh
            ? "可以在本页阅读 PDF。若浏览器没有显示页面，请用上方的链接打开或下载。"
            : "Read the PDF on this page. If the pages do not appear, use the links above to open or download the file."}
        </p>
        <div className="border border-[#408BDF]/30 bg-[#DFE8F6] p-5 md:hidden">
          <p className="text-sm leading-relaxed text-[#1c334d]">
            {zh
              ? "手机上请用浏览器的整页阅读器打开手册，页面会按屏幕宽度显示。"
              : "On a phone, open the handbook in the browser reader so each page fits the screen."}
          </p>
          <a href={copy.pdfFile} className="mt-4 inline-block bg-[#408BDF] px-4 py-2 text-sm text-white hover:bg-[#2f74c4]">
            {zh ? "阅读 PDF" : "Read the PDF"}
          </a>
        </div>
        <iframe
          title={zh ? "AI 安全手册 PDF" : "AI Safety Handbook PDF"}
          src={copy.pdfFile}
          className="hidden min-h-[75vh] w-full flex-1 border border-black/10 bg-white md:block"
        />
      </main>
      <SiteFooter tone="read" />
    </div>
  );
}
