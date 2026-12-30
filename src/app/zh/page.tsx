import { HtmlLang } from "@/components/html-lang";
import { LandingPage } from "@/components/landing-page";

export default function ChineseHomePage() {
  return (
    <div lang="zh-Hans" className="font-[family-name:var(--font-sans-sc)] [&_h1]:font-[family-name:var(--font-serif-sc)] [&_h2]:font-[family-name:var(--font-serif-sc)]">
      <HtmlLang lang="zh-Hans" />
      <LandingPage lang="zh" />
    </div>
  );
}
