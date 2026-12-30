import Link from "next/link";
import { SiteFooter } from "@/components/site-footer";

export default function NotFound() {
  return (
    <div className="flex min-h-screen flex-col bg-[#F4EFE4] text-[#141414]">
      <main className="mx-auto flex w-full max-w-3xl flex-1 flex-col justify-center px-5">
        <p className="text-xs tracking-[0.16em] uppercase">AI Safety Handbook</p>
        <h1 className="mt-3 font-[family-name:var(--font-serif)] text-4xl">This page is not in the handbook.</h1>
        <p className="mt-4 text-lg">The chapter may have moved. The contents list is the reliable way back.</p>
        <Link href="/" className="mt-6 underline underline-offset-4">
          Return to the start
        </Link>
      </main>
      <SiteFooter tone="read" />
    </div>
  );
}
