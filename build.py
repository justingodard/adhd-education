#!/usr/bin/env python3
"""
Regenerates index.html from adhd-education-guide.md.

Run this after any edit to the guide:
    python3 build.py

No React, no build tooling, no framework — just markdown -> HTML,
styled with shadcn/ui's default (zinc) color tokens and the Geist font,
on a 1.25 modular type scale. Static file, works by double-clicking it open
in a browser.
"""
import re
import html as htmllib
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

  --callout-important-bg: hsl(24 100% 95%);
  --callout-important-fg: hsl(21 90% 28%);
  --callout-important-strong: hsl(21 90% 24%);
  --callout-important-code: hsl(24 90% 90%);
  --callout-note-bg: hsl(210 100% 96%);
  --callout-note-fg: hsl(215 85% 30%);
  --callout-note-strong: hsl(215 85% 26%);
  --callout-note-code: hsl(210 90% 91%);
  --callout-tip-bg: hsl(150 60% 95%);
  --callout-tip-fg: hsl(152 60% 24%);
  --callout-tip-strong: hsl(152 60% 20%);
  --callout-tip-code: hsl(150 55% 89%);
  color-scheme: light dark;

  --font-sans: "Geist", ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
  --font-mono: "Geist Mono", ui-monospace, SFMono-Regular, Menlo, monospace;

  /* Type scale: a 1.25 (major third) ratio anchored on a 17px body.
     Each step is the previous one x1.25, rounded to a clean rem value. */
  --text-xs: 0.75rem;     /* labels, callout tags, book authors */
  --text-sm: 0.875rem;    /* tables, captions, book titles */
  --text-base: 1.0625rem; /* body copy (17px) */
  --text-lg: 1.25rem;     /* lead paragraph, h3 */
  --text-xl: 1.75rem;     /* h2 */
  --text-2xl: clamp(2.125rem, 1.6rem + 2.2vw, 2.75rem); /* h1, fluid */

  --leading-tight: 1.15;
  --leading-snug: 1.3;
  --leading-body: 1.65;
}
/* Theme: follows the system unless the toggle has set data-theme. */
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --background: 240 10% 3.9%;
    --foreground: 0 0% 98%;
    --muted: 240 3.7% 15.9%;
    --muted-foreground: 240 5% 64.9%;
    --border: 240 3.7% 15.9%;
    --accent: 240 3.7% 15.9%;
    --link: 213 94% 68%;
    --link-hover: 213 94% 78%;
    --callout-important-bg: hsl(20 45% 16%);
    --callout-important-fg: hsl(30 100% 78%);
    --callout-important-strong: hsl(30 100% 82%);
    --callout-important-code: hsl(20 40% 22%);
    --callout-note-bg: hsl(215 45% 16%);
    --callout-note-fg: hsl(210 100% 80%);
    --callout-note-strong: hsl(210 100% 84%);
    --callout-note-code: hsl(215 40% 22%);
    --callout-tip-bg: hsl(152 40% 14%);
    --callout-tip-fg: hsl(150 80% 78%);
    --callout-tip-strong: hsl(150 80% 82%);
    --callout-tip-code: hsl(152 35% 20%);
  }
}
:root[data-theme="dark"] {
  color-scheme: dark;
  --background: 240 10% 3.9%;
  --foreground: 0 0% 98%;
  --muted: 240 3.7% 15.9%;
  --muted-foreground: 240 5% 64.9%;
  --border: 240 3.7% 15.9%;
  --accent: 240 3.7% 15.9%;
  --link: 213 94% 68%;
  --link-hover: 213 94% 78%;
  --callout-important-bg: hsl(20 45% 16%);
  --callout-important-fg: hsl(30 100% 78%);
  --callout-important-strong: hsl(30 100% 82%);
  --callout-important-code: hsl(20 40% 22%);
  --callout-note-bg: hsl(215 45% 16%);
  --callout-note-fg: hsl(210 100% 80%);
  --callout-note-strong: hsl(210 100% 84%);
  --callout-note-code: hsl(215 40% 22%);
  --callout-tip-bg: hsl(152 40% 14%);
  --callout-tip-fg: hsl(150 80% 78%);
  --callout-tip-strong: hsl(150 80% 82%);
  --callout-tip-code: hsl(152 35% 20%);
}
:root[data-theme="light"] { color-scheme: light; }
* { box-sizing: border-box; }
html { scroll-behavior: smooth; -webkit-text-size-adjust: 100%; }
body {
  margin: 0;
  background: hsl(var(--background));
  color: hsl(var(--foreground));
  font-family: var(--font-sans);
  font-size: var(--text-base);
  line-height: var(--leading-body);
  font-feature-settings: "kern", "liga", "calt";
  text-rendering: optimizeLegibility;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}
.layout {
  max-width: 46rem;
  margin: 0 auto;
  padding: 3rem 1.5rem 7rem;
}
@media (max-width: 640px) {
  .layout { padding: 2rem 1.25rem 5rem; }
  h2 { margin-top: 2.75rem; }
}

/* Sticky top bar with a native <select> jump control. */
.topbar {
  position: sticky;
  top: 0;
  z-index: 30;
  background: hsl(var(--background) / 0.85);
  -webkit-backdrop-filter: saturate(180%) blur(12px);
  backdrop-filter: saturate(180%) blur(12px);
  border-bottom: 1px solid hsl(var(--border));
}
.topbar-inner {
  max-width: 46rem;
  margin: 0 auto;
  padding: 0.6rem 1.5rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  position: relative;
}
.topbar-title {
  flex: none;
  font-size: var(--text-sm);
  font-weight: 600;
  letter-spacing: -0.01em;
  color: hsl(var(--foreground));
  text-decoration: none;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.topbar-actions {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  min-width: 0;
}
.theme-toggle, .jump {
  height: 2.25rem;
  font-family: inherit;
  font-size: var(--text-sm);
  color: hsl(var(--foreground));
  background-color: hsl(var(--background));
  border: 1px solid hsl(var(--border));
  border-radius: var(--radius);
  cursor: pointer;
}
.theme-toggle {
  flex: none;
  width: 2.25rem;
  padding: 0;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}
.theme-toggle:hover { background-color: hsl(var(--accent)); }
.theme-toggle svg { width: 1.1rem; height: 1.1rem; }
/* Show the icon for the theme you would switch TO: moon in light, sun in dark. */
.theme-toggle .i-sun { display: none; }
:root[data-theme="dark"] .theme-toggle .i-sun { display: block; }
:root[data-theme="dark"] .theme-toggle .i-moon { display: none; }
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) .theme-toggle .i-sun { display: block; }
  :root:not([data-theme="light"]) .theme-toggle .i-moon { display: none; }
}
.jump {
  /* Always shows the "Jump to section" placeholder when closed, so a fixed
     width is fine; the open list sizes itself to the section names. */
  width: 12rem;
  min-width: 0;
  max-width: 100%;
  padding: 0 2rem 0 0.7rem;
  text-overflow: ellipsis;
  /* Replace the browser's edge-hugging arrow with an inset chevron. The
     control is still a native <select>, so the OS picker is unchanged. */
  -webkit-appearance: none;
  appearance: none;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%2371717a' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='m6 9 6 6 6-6'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 0.65rem center;
  background-size: 1rem 1rem;
}
/* Small screens: drop the title (the page heading is right below), and let
   the toggle + select span the bar. */
@media (max-width: 640px) {
  .topbar-inner { padding: 0.5rem 1.25rem; }
  .topbar-title { display: none; }
  .topbar-actions { flex: 1; }
  .jump { flex: 1; width: auto; }
}

main { min-width: 0; }
h1 {
  font-size: var(--text-2xl);
  font-weight: 650;
  line-height: var(--leading-tight);
  letter-spacing: -0.035em;
  margin: 0 0 1rem;
  text-wrap: balance;
}
/* The intro paragraph directly under the title reads as a lead. */
h1 + p {
  font-size: var(--text-lg);
  line-height: 1.5;
  color: hsl(var(--muted-foreground));
  letter-spacing: -0.01em;
  margin: 0 0 1.5rem;
}
h2 {
  font-size: var(--text-xl);
  font-weight: 600;
  line-height: var(--leading-snug);
  letter-spacing: -0.028em;
  border-bottom: 1px solid hsl(var(--border));
  padding-bottom: 0.6rem;
  margin: 3.5rem 0 1.25rem;
  scroll-margin-top: 4.5rem;
  text-wrap: balance;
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
  font-size: var(--text-lg);
  font-weight: 600;
  line-height: var(--leading-snug);
  letter-spacing: -0.02em;
  margin: 2.25rem 0 0.5rem;
  scroll-margin-top: 2rem;
}
p { margin: 1rem 0; }
p:first-of-type { margin-top: 0.25rem; }
ul, ol { margin: 0.9rem 0; padding-left: 1.5rem; }
li { margin: 0.45rem 0; }
li > ul, li > ol { margin: 0.45rem 0; }
li::marker { color: hsl(var(--muted-foreground)); }
strong { font-weight: 600; }
em { font-style: italic; }
hr { border: none; border-top: 1px solid hsl(var(--border)); margin: 3rem 0; }
code {
  background: hsl(var(--muted));
  padding: 0.15rem 0.4rem;
  border-radius: calc(var(--radius) - 2px);
  font-family: var(--font-mono);
  font-size: 0.85em;
}
blockquote {
  border-left: 2px solid hsl(var(--border));
  margin: 1.25rem 0;
  padding-left: 1rem;
  color: hsl(var(--muted-foreground));
  font-style: italic;
}
.table-wrap { overflow-x: auto; margin: 1.5rem 0; -webkit-overflow-scrolling: touch; }
table {
  width: 100%;
  border-collapse: collapse;
  margin: 0;
  font-size: var(--text-sm);
  line-height: 1.5;
}
th, td {
  border: 1px solid hsl(var(--border));
  padding: 0.6rem 0.8rem;
  text-align: left;
  vertical-align: top;
}
th {
  background: hsl(var(--muted));
  font-weight: 600;
  letter-spacing: -0.005em;
}
tr:nth-child(even) td { background: hsl(var(--accent) / 0.5); }
a { color: hsl(var(--link)); text-decoration: underline; text-decoration-color: hsl(var(--link) / 0.4); text-underline-offset: 3px; }
a:hover { color: hsl(var(--link-hover)); text-decoration-color: hsl(var(--link-hover)); }
.subtitle { color: hsl(var(--muted-foreground)); font-size: var(--text-sm); margin-bottom: 2rem; }

.book-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
  gap: 1.75rem 1.1rem;
  margin: 1.25rem 0 2rem;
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
  margin-top: 0.6rem;
  font-size: var(--text-sm);
  font-weight: 600;
  line-height: var(--leading-snug);
  letter-spacing: -0.01em;
}
.book-author {
  font-size: var(--text-xs);
  color: hsl(var(--muted-foreground));
  margin-top: 0.2rem;
  line-height: 1.35;
}

/* Callouts — Apple Notes-style highlight: tinted background + matching
   tinted foreground text, not just a bordered quote. */
.callout {
  border-radius: var(--radius);
  padding: 1.1rem 1.3rem;
  margin: 1.5rem 0;
}
.callout p { margin: 0.5rem 0; }
.callout p:first-of-type { margin-top: 0; }
.callout p:last-of-type { margin-bottom: 0; }
.callout-label {
  font-weight: 650;
  font-size: var(--text-xs);
  text-transform: uppercase;
  letter-spacing: 0.08em;
  margin-bottom: 0.4rem !important;
}
.callout-important { background: var(--callout-important-bg); color: var(--callout-important-fg); }
.callout-important strong { color: var(--callout-important-strong); }
.callout-important code { background: var(--callout-important-code); }
.callout-note { background: var(--callout-note-bg); color: var(--callout-note-fg); }
.callout-note strong { color: var(--callout-note-strong); }
.callout-note code { background: var(--callout-note-code); }
.callout-tip { background: var(--callout-tip-bg); color: var(--callout-tip-fg); }
.callout-tip strong { color: var(--callout-tip-strong); }
.callout-tip code { background: var(--callout-tip-code); }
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
    # scrollable body, and collect H2s so each can get an id for its copy-link button.
    lines = src_text.splitlines()
    title = lines[0].lstrip("# ").strip()

    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "md_in_html"])
    body_html = md.convert(src_text)

    # Collect H2s (## ...) in source order to generate heading ids.
    toc_items = []
    for line in lines:
        if line.startswith("## "):
            heading = line[3:].strip()
            toc_items.append((slugify(heading), heading))

    # Inject id= into each <h2> in the rendered HTML so copy-link URLs resolve.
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

    opts_html = "\n      ".join(
        f'<option value="{slug}">{htmllib.escape(heading)}</option>' for slug, heading in toc_items
    )

    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400..700&family=Geist+Mono:wght@400..600&display=swap" rel="stylesheet">
<script>
// Apply a saved theme before first paint to avoid a flash. With nothing
// saved, no attribute is set and the page follows the system setting.
try {{
  var t = localStorage.getItem('theme');
  if (t === 'light' || t === 'dark') document.documentElement.setAttribute('data-theme', t);
}} catch (e) {{}}
</script>
<style>{CSS}</style>
</head>
<body>
<header class="topbar">
  <div class="topbar-inner">
    <a class="topbar-title" href="#top">{title}</a>
    <div class="topbar-actions">
      <button class="theme-toggle" type="button" onclick="toggleTheme()" aria-label="Switch color theme" title="Switch color theme">
        <svg class="i-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>
        <svg class="i-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>
      </button>
      <select class="jump" aria-label="Jump to section" onchange="jumpTo(this)">
        <option value="">Jump to section</option>
        {opts_html}
      </select>
    </div>
  </div>
</header>
<div class="layout" id="top">
<main>
{body_html}
</main>
</div>
<script>
// Scroll to the chosen heading directly. Setting location.hash alone does
// nothing when the hash is already that value (e.g. picking the same
// section twice), so scrollIntoView does the scroll and history is updated
// only when the hash actually changes.
function toggleTheme() {{
  var root = document.documentElement;
  var current = root.getAttribute('data-theme') ||
    (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  var next = current === 'dark' ? 'light' : 'dark';
  root.setAttribute('data-theme', next);
  try {{ localStorage.setItem('theme', next); }} catch (e) {{}}
}}
function jumpTo(sel) {{
  var id = sel.value;
  sel.selectedIndex = 0;
  var el = id && document.getElementById(id);
  if (!el) return;
  el.scrollIntoView();
  if (location.hash !== '#' + id) history.pushState(null, '', '#' + id);
}}
</script>
</body>
</html>
"""
    OUT.write_text(html, encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    build()
