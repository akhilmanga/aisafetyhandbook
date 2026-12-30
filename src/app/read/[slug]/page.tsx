import { Suspense } from "react";
import { notFound } from "next/navigation";
import { Reader } from "@/components/reader";
import { getDoc, getHandbook } from "@/lib/handbook";

export function generateStaticParams() {
  return getHandbook("en").docs.map((doc) => ({ slug: doc.slug }));
}

async function ReadBody({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const doc = getDoc("en", slug);
  if (!doc) notFound();
  return <Reader lang="en" doc={doc} />;
}

export default function ReadPage({ params }: { params: Promise<{ slug: string }> }) {
  return (
    <Suspense>
      <ReadBody params={params} />
    </Suspense>
  );
}
