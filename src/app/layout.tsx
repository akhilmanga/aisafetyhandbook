import type { Metadata } from "next";
import { Noto_Sans_SC, Noto_Serif_SC, Source_Serif_4, Source_Sans_3 } from "next/font/google";
import { HtmlLang } from "@/components/html-lang";
import "./globals.css";

const sans = Source_Sans_3({
  subsets: ["latin"],
  variable: "--font-sans",
});

const serif = Source_Serif_4({
  subsets: ["latin"],
  variable: "--font-serif",
});

const sansSc = Noto_Sans_SC({
  subsets: ["latin"],
  weight: ["400", "500", "700"],
  variable: "--font-sans-sc",
});

const serifSc = Noto_Serif_SC({
  subsets: ["latin"],
  weight: ["500", "700"],
  variable: "--font-serif-sc",
});

export const metadata: Metadata = {
  title: "AI Safety Handbook",
  description:
    "A field manual for alignment, evaluation, control, governance, compute and security.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html
      lang="en"
      suppressHydrationWarning
      className={`${sans.variable} ${serif.variable} ${sansSc.variable} ${serifSc.variable} h-full antialiased`}
    >
      <body
        suppressHydrationWarning
        className="min-h-full bg-[#DFE8F6] font-[family-name:var(--font-sans)] text-[#141414]"
      >
        <HtmlLang lang="en" />
        {children}
      </body>
    </html>
  );
}
