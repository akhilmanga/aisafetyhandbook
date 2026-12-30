import { Suspense } from "react";
import { notFound } from "next/navigation";
import { HtmlLang } from "@/components/html-lang";
import { Reader } from "@/components/reader";
import { getDoc, getHandbook } from "@/lib/handbook";

export function generateStaticParams() {
  return getHandbook("zh").docs.map((doc) => ({ slug: doc.slug }));
}

async function ReadBody({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const doc = getDoc("zh", slug);
  if (!doc) notFound();
  return (
    <div lang="zh-Hans" className="font-[family-name:var(--font-sans-sc)] [&_h1]:font-[family-name:var(--font-serif-sc)] [&_h2]:font-[family-name:var(--font-serif-sc)]">
      <HtmlLang lang="zh-Hans" />
      <Reader lang="zh" doc={doc} />
    </div>
  );
}

export default function ChineseReadPage({ params }: { params: Promise<{ slug: string }> }) {
  return (
    <Suspense>
      <ReadBody params={params} />
    </Suspense>
  );
}
