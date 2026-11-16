#!/usr/bin/env python3
"""
Regenerates index.html from adhd-education-guide.md.

Run this after any edit to the guide:
    python3 build.py

No React, no build tooling, no framework — just markdown -> HTML,
styled with shadcn/ui's default (zinc) design tokens for typography,
color, and spacing. Static file, works by double-clicking it open
in a browser.
"""
import re
import markdown
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "adhd-education-guide.md"
OUT = ROOT / "index.html"

CSS = """
:root {
  --background: 0 0% 100%;
  --foreground: 240 10% 3.9%;
  --muted: 240 4.8% 95.9%;
  --muted-foreground: 240 3.8% 46.1%;
  --border: 240 5.9% 90%;
  --accent: 240 4.8% 95.9%;
  --radius: 0.5rem;
  --link: 217 91% 45%;
  --link-hover: 217 91% 35%;
}
@media (prefers-color-scheme: dark) {
  :root {
    --background: 240 10% 3.9%;
    --foreground: 0 0% 98%;
    --muted: 240 3.7% 15.9%;
    --muted-foreground: 240 5% 64.9%;
    --border: 240 3.7% 15.9%;
    --accent: 240 3.7% 15.9%;
    --link: 213 94% 68%;
    --link-hover: 213 94% 78%;
  }
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  background: hsl(var(--background));
  color: hsl(var(--foreground));
  font-family: ui-sans-serif, system-ui, -apple-system, "Inter", "Segoe UI", sans-serif;
  font-size: 16px;
  line-height: 1.7;
  -webkit-font-smoothing: antialiased;
}
.layout {
  display: grid;
  grid-template-columns: 240px minmax(0, 720px);
  gap: 3rem;
  max-width: 1040px;
  margin: 0 auto;
  padding: 3rem 1.5rem 6rem;
}
/* Desktop-default nav (sticky sidebar). The mobile media query below
   overrides this — it must come AFTER this block in the stylesheet for
   the override to win the cascade on small screens. */
.toc-fab { display: none; }
.toc-backdrop { display: none; }
nav.toc {
  position: sticky;
  top: 2rem;
  align-self: start;
  font-size: 0.875rem;
  border-right: 1px solid hsl(var(--border));
  padding-right: 1.5rem;
  max-height: calc(100vh - 4rem);
  overflow-y: auto;
}
nav.toc .toc-title {
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  font-size: 0.75rem;
  color: hsl(var(--muted-foreground));
  margin-bottom: 0.75rem;
}
nav.toc .toc-close { display: none; }
nav.toc ul { list-style: none; margin: 0; padding: 0; }
nav.toc li { margin: 0.35rem 0; }
nav.toc a {
  color: hsl(var(--muted-foreground));
  text-decoration: none;
  display: block;
  padding: 0.15rem 0;
}
nav.toc a:hover { color: hsl(var(--foreground)); }

@media (max-width: 860px) {
  .layout { grid-template-columns: 1fr; padding: 1.5rem 1.25rem 6rem; gap: 1.5rem; }
  h1 { font-size: 1.5rem; }
  h2 { font-size: 1.25rem; }

  /* Collapsed by default. The trigger looks like a shadcn outline button;
     opening it pops a compact menu directly above the trigger — a jump
     menu, not a full-screen sheet. */
  .toc-fab {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
    position: fixed;
    left: 1.1rem;
    right: 1.1rem;
    bottom: 1.1rem;
    width: auto;
    background: hsl(var(--background));
    color: hsl(var(--foreground));
    border: 1px solid hsl(var(--border));
    border-radius: var(--radius);
    padding: 0.75rem 1rem;
    font-size: 0.9rem;
    font-weight: 500;
    box-shadow: 0 2px 10px hsl(0 0% 0% / 0.15);
    cursor: pointer;
    z-index: 40;
  }
  .toc-fab .chevron {
    width: 1rem;
    height: 1rem;
    flex-shrink: 0;
    color: hsl(var(--muted-foreground));
    transition: transform 0.15s ease;
  }
  body.toc-open .toc-fab .chevron { transform: rotate(180deg); }

  .toc-backdrop {
    display: block;
    position: fixed;
    inset: 0;
    background: transparent;
    pointer-events: none;
    z-index: 45;
  }
  body.toc-open .toc-backdrop { pointer-events: auto; }

  nav.toc {
    position: fixed;
    left: 1.1rem;
    right: 1.1rem;
    top: auto;
    bottom: 4.6rem;
    width: auto;
    max-height: 55vh;
    overflow-y: auto;
    border-right: none;
    background: hsl(var(--background));
    border: 1px solid hsl(var(--border));
    border-radius: var(--radius);
    padding: 0.4rem;
    box-shadow: 0 12px 30px hsl(0 0% 0% / 0.2);
    transform: translateY(0.5rem) scale(0.97);
    transform-origin: bottom center;
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.15s ease, transform 0.15s ease;
    z-index: 50;
  }
  body.toc-open nav.toc {
    opacity: 1;
    transform: translateY(0) scale(1);
    pointer-events: auto;
  }
  nav.toc .toc-title {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.4rem 0.5rem;
    margin-bottom: 0.15rem;
  }
  nav.toc .toc-close {
    display: flex;
    align-items: center;
    justify-content: center;
    background: none;
    border: none;
    color: hsl(var(--muted-foreground));
    width: 1.5rem;
    height: 1.5rem;
    font-size: 1rem;
    line-height: 1;
    cursor: pointer;
  }
  nav.toc li { margin: 0.1rem 0; }
  nav.toc a {
    padding: 0.5rem 0.55rem;
    border-radius: calc(var(--radius) - 2px);
    font-size: 0.85rem;
  }
  nav.toc a:hover { background: hsl(var(--accent)); color: hsl(var(--foreground)); }
}

main { min-width: 0; }
h1 {
  font-size: 1.875rem;
  font-weight: 700;
  letter-spacing: -0.025em;
  margin: 0 0 0.5rem;
}
h2 {
  font-size: 1.5rem;
  font-weight: 600;
  letter-spacing: -0.02em;
  border-bottom: 1px solid hsl(var(--border));
  padding-bottom: 0.5rem;
  margin: 2.5rem 0 1rem;
  scroll-margin-top: 2rem;
}
h2 .heading-copy {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  vertical-align: middle;
  margin-left: 0.5rem;
  width: 1.1rem;
  height: 1.1rem;
  padding: 0;
  background: none;
  border: none;
  color: hsl(var(--muted-foreground));
  cursor: pointer;
  opacity: 0;
  transition: opacity 0.15s ease, color 0.15s ease;
}
h2 .heading-copy svg { width: 100%; height: 100%; }
h2 .heading-copy:hover { color: hsl(var(--foreground)); }
@media (hover: hover) {
  h2:hover .heading-copy { opacity: 1; }
}
@media (hover: none) {
  h2 .heading-copy { opacity: 0.55; }
}
h3 {
  font-size: 1.15rem;
  font-weight: 600;
  margin: 1.75rem 0 0.5rem;
  scroll-margin-top: 2rem;
}
p { margin: 0.9rem 0; }
p:first-of-type { margin-top: 0.25rem; }
ul, ol { margin: 0.75rem 0; padding-left: 1.4rem; }
li { margin: 0.4rem 0; }
li > ul, li > ol { margin: 0.4rem 0; }
strong { font-weight: 600; }
em { font-style: italic; }
hr { border: none; border-top: 1px solid hsl(var(--border)); margin: 2.5rem 0; }
code {
  background: hsl(var(--muted));
  padding: 0.15rem 0.4rem;
  border-radius: calc(var(--radius) - 2px);
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.875em;
}
blockquote {
  border-left: 2px solid hsl(var(--border));
  margin: 1rem 0;
  padding-left: 1rem;
  color: hsl(var(--muted-foreground));
  font-style: italic;
}
.table-wrap { overflow-x: auto; margin: 1.25rem 0; -webkit-overflow-scrolling: touch; }
table {
  width: 100%;
  border-collapse: collapse;
  margin: 0;
  font-size: 0.9rem;
}
th, td {
  border: 1px solid hsl(var(--border));
  padding: 0.5rem 0.75rem;
  text-align: left;
  vertical-align: top;
}
th {
  background: hsl(var(--muted));
  font-weight: 600;
}
tr:nth-child(even) td { background: hsl(var(--accent) / 0.5); }
a { color: hsl(var(--link)); text-decoration: underline; text-decoration-color: hsl(var(--link) / 0.4); text-underline-offset: 3px; }
a:hover { color: hsl(var(--link-hover)); text-decoration-color: hsl(var(--link-hover)); }
.subtitle { color: hsl(var(--muted-foreground)); font-size: 0.95rem; margin-bottom: 2rem; }

.book-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(110px, 1fr));
  gap: 1.5rem 1rem;
  margin: 1rem 0 1.75rem;
}
.book-card {
  display: flex;
  flex-direction: column;
  text-decoration: none;
  color: inherit;
}
.book-card img {
  width: 100%;
  aspect-ratio: 2 / 3;
  object-fit: cover;
  background: hsl(var(--muted));
  border: 1px solid hsl(var(--border));
  border-radius: calc(var(--radius) - 2px);
  box-shadow: 0 1px 3px hsl(0 0% 0% / 0.12);
  transition: transform 0.15s ease, box-shadow 0.15s ease;
}
.book-card:hover img {
  transform: translateY(-3px);
  box-shadow: 0 8px 18px hsl(0 0% 0% / 0.2);
}
.book-title {
  margin-top: 0.55rem;
  font-size: 0.8rem;
  font-weight: 600;
  line-height: 1.3;
}
.book-author {
  font-size: 0.75rem;
  color: hsl(var(--muted-foreground));
  margin-top: 0.15rem;
  line-height: 1.3;
}

/* Callouts — Apple Notes-style highlight: tinted background + matching
   tinted foreground text, not just a bordered quote. */
.callout {
  border-radius: var(--radius);
  padding: 1rem 1.25rem;
  margin: 1.25rem 0;
}
.callout p { margin: 0.5rem 0; }
.callout p:first-of-type { margin-top: 0; }
.callout p:last-of-type { margin-bottom: 0; }
.callout-label {
  font-weight: 700;
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  margin-bottom: 0.35rem !important;
}
.callout-important {
  background: hsl(24 100% 95%);
  color: hsl(21 90% 28%);
}
.callout-important strong { color: hsl(21 90% 24%); }
.callout-important code { background: hsl(24 90% 90%); }
.callout-note {
  background: hsl(210 100% 96%);
  color: hsl(215 85% 30%);
}
.callout-note strong { color: hsl(215 85% 26%); }
.callout-note code { background: hsl(210 90% 91%); }
.callout-tip {
  background: hsl(150 60% 95%);
  color: hsl(152 60% 24%);
}
.callout-tip strong { color: hsl(152 60% 20%); }
.callout-tip code { background: hsl(150 55% 89%); }
@media (prefers-color-scheme: dark) {
  .callout-important { background: hsl(20 45% 16%); color: hsl(30 100% 78%); }
  .callout-important strong { color: hsl(30 100% 82%); }
  .callout-important code { background: hsl(20 40% 22%); }
  .callout-note { background: hsl(215 45% 16%); color: hsl(210 100% 80%); }
  .callout-note strong { color: hsl(210 100% 84%); }
  .callout-note code { background: hsl(215 40% 22%); }
  .callout-tip { background: hsl(152 40% 14%); color: hsl(150 80% 78%); }
  .callout-tip strong { color: hsl(150 80% 82%); }
  .callout-tip code { background: hsl(152 35% 20%); }
}
"""


def slugify(text: str) -> str:
    text = re.sub(r"[^\w\s-]", "", text).strip().lower()
    return re.sub(r"[\s]+", "-", text)


CALLOUT_LABELS = {
    "important": "Important",
    "note": "Note",
    "tip": "Tip",
}


def convert_callouts(text: str) -> str:
    """Turn ':::important ... :::' fences into raw HTML callout divs
    (with markdown="1" so the content inside still gets processed as
    markdown by the md_in_html extension)."""

    def repl(match):
        kind = match.group(1).lower()
        label = CALLOUT_LABELS.get(kind, kind.title())
        inner = match.group(2).strip()
        return (
            f'\n<div class="callout callout-{kind}" markdown="1">\n'
            f'<p class="callout-label">{label}</p>\n\n'
            f"{inner}\n\n</div>\n"
        )

    pattern = re.compile(r":::(important|note|tip)\n(.*?)\n:::", re.DOTALL)
    return pattern.sub(repl, text)


def convert_book_grid(text: str) -> str:
    """Turn a ':::book-grid ... :::' fence into a grid of cover-thumbnail
    cards linking out to Amazon.ca. Each line inside is pipe-delimited:
    Title | Author/citation | Open Library cover ID (or isbn:<ISBN-13>) | Amazon.ca URL
    """

    def repl(match):
        lines = [l.strip() for l in match.group(1).strip().splitlines() if l.strip()]
        cards = []
        for line in lines:
            parts = [p.strip() for p in line.split("|")]
            if len(parts) != 4:
                continue
            title, author, cover_id, url = parts
            if cover_id.startswith("isbn:"):
                img = f"https://covers.openlibrary.org/b/isbn/{cover_id[5:]}-M.jpg"
            else:
                img = f"https://covers.openlibrary.org/b/id/{cover_id}-M.jpg"
            cards.append(
                f'<a class="book-card" href="{url}" target="_blank" rel="noopener noreferrer">'
                f'<img src="{img}" alt="Cover of {title}" loading="lazy">'
                f'<span class="book-title">{title}</span>'
                f'<span class="book-author">{author}</span>'
                f"</a>"
            )
        return '\n<div class="book-grid">\n' + "\n".join(cards) + "\n</div>\n"

    pattern = re.compile(r":::book-grid\n(.*?)\n:::", re.DOTALL)
    return pattern.sub(repl, text)


def build():
    src_text = SRC.read_text(encoding="utf-8")
    src_text = convert_callouts(src_text)
    src_text = convert_book_grid(src_text)

    # Split off the H1 title + intro line so we can render the rest as the
    # scrollable body, and collect H2s for the sidebar TOC.
    lines = src_text.splitlines()
    title = lines[0].lstrip("# ").strip()

    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "md_in_html"])
    body_html = md.convert(src_text)

    # Build TOC from H2s (## ...) in source order.
    toc_items = []
    for line in lines:
        if line.startswith("## "):
            heading = line[3:].strip()
            toc_items.append((slugify(heading), heading))

    # Inject id= into each <h2> in the rendered HTML so TOC links resolve.
    idx = 0

    def add_id(match):
        nonlocal idx
        slug, _ = toc_items[idx]
        idx += 1
        # Heading text stays plain (not a link). A small grey icon after
        # it copies a direct URL to this section to the clipboard —
        # click to copy, no navigation, no "copied" indicator.
        copy_js = f"navigator.clipboard.writeText(location.href.split('#')[0]+'#{slug}')"
        icon = (
            f'<button class="heading-copy" type="button" onclick="{copy_js}" '
            f'aria-label="Copy link to this section">'
            f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/>'
            f'<path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>'
            f"</svg></button>"
        )
        return f'<h2 id="{slug}">{match.group(1)}{icon}</h2>'

    body_html = re.sub(r"<h2>(.*?)</h2>", add_id, body_html)

    # Wrap tables so wide ones scroll horizontally instead of breaking the
    # layout on narrow/mobile screens.
    body_html = re.sub(
        r"(<table>.*?</table>)",
        r'<div class="table-wrap">\1</div>',
        body_html,
        flags=re.DOTALL,
    )

    toc_html = "\n".join(
        f'<li><a href="#{slug}">{heading}</a></li>' for slug, heading in toc_items
    )

    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>{CSS}</style>
</head>
<body>
<div class="toc-backdrop" onclick="document.body.classList.remove('toc-open')"></div>
<button class="toc-fab" onclick="document.body.classList.add('toc-open')" aria-label="Open contents">
  <span>Jump to section</span>
  <svg class="chevron" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg>
</button>
<div class="layout">
<nav class="toc">
  <div class="toc-title">
    <span>On this page</span>
    <button class="toc-close" onclick="document.body.classList.remove('toc-open')" aria-label="Close contents">&times;</button>
  </div>
  <ul>
    {toc_html}
  </ul>
</nav>
<main>
{body_html}
</main>
</div>
<script>
document.querySelectorAll('.toc a').forEach(function (a) {{
  a.addEventListener('click', function () {{ document.body.classList.remove('toc-open'); }});
}});
</script>
</body>
</html>
"""
    OUT.write_text(html, encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    build()
