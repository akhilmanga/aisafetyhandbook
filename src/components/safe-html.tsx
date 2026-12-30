const ALLOWED = /<\/?(?:a|em|strong)(?:\s[^>]*)?>/gi;

/** Render handbook HTML that only contains anchors, emphasis and strong text. */
export function SafeHtml({ html, className }: { html: string; className?: string }) {
  const parts: string[] = [];
  let cursor = 0;
  const source = html || "";
  for (const match of source.matchAll(ALLOWED)) {
    const index = match.index ?? 0;
    parts.push(source.slice(cursor, index).replace(/</g, "&lt;"));
    const tag = match[0];
    if (/^<a\s/i.test(tag)) {
      const href = tag.match(/href="(https?:\/\/[^"]+)"/i)?.[1];
      if (href) {
        parts.push(
          `<a href="${href.replace(/"/g, "")}" target="_blank" rel="noopener noreferrer">`,
        );
      }
    } else if (/^<\/a>/i.test(tag)) {
      parts.push("</a>");
    } else if (/^<\/?(?:em|strong)>$/i.test(tag)) {
      parts.push(tag.toLowerCase());
    }
    cursor = index + tag.length;
  }
  parts.push(source.slice(cursor).replace(/</g, "&lt;"));
  return <span className={className} dangerouslySetInnerHTML={{ __html: parts.join("") }} />;
}
