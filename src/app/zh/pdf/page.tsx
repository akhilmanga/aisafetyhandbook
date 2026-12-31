import { HtmlLang } from "@/components/html-lang";
import { PdfViewer } from "@/components/pdf-viewer";

export default function ChinesePdfPage() {
  return (
    <div lang="zh-Hans" className="font-[family-name:var(--font-sans-sc)] [&_h1]:font-[family-name:var(--font-serif-sc)]">
      <HtmlLang lang="zh-Hans" />
      <PdfViewer lang="zh" />
    </div>
  );
}
