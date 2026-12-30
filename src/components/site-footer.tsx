export function SiteFooter({ tone = "landing" }: { tone?: "landing" | "read" }) {
  const landing = tone === "landing";
  return (
    <footer
      className={
        landing
          ? "border-t border-[#408BDF]/25 bg-[#408BDF] px-5 py-8 text-[#0E1A2B]"
          : "mt-16 border-t border-black/10 bg-[#F3EBDD] px-5 py-8 text-[#141414]"
      }
    >
      <div className="mx-auto flex max-w-6xl flex-col gap-1">
        <p className="font-[family-name:var(--font-serif)] text-lg">AI Safety Handbook</p>
        <p className="text-sm tracking-wide">Author: Akhil Manga</p>
      </div>
    </footer>
  );
}
