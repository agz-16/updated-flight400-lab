#!/usr/bin/env python3
"""One-off: flatten the FLIGHT400 lab-guide site (docs/tracks/*.html) into one knowledge-base .md."""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TRACKS = ROOT / "docs" / "tracks"
OUT = ROOT / "FLIGHT400-LAB-SITE-KNOWLEDGE.md"

# file slug -> display order (lab-number order)
ORDER = ["setup", "overview", "track-5", "track-2", "track-1", "track-7", "track-3", "track-4", "track-6"]

SKIP = {"svg", "button", "input", "script", "style", "label", "source"}
VOID = {"img", "br", "input", "hr", "meta", "link", "source"}
INLINE = {"strong", "b", "em", "i", "code", "a", "span", "br", "img", "u"}


class Node:
    def __init__(self, tag, attrs, parent):
        self.tag, self.attrs, self.parent, self.children = tag, attrs, parent, []

    def has(self, cls):
        return cls in (self.attrs.get("class") or "").split()

    def els(self):
        return [c for c in self.children if isinstance(c, Node)]

    def find(self, cls):
        for c in self.els():
            if c.has(cls):
                return c
            h = c.find(cls)
            if h:
                return h
        return None

    def find_all(self, cls):
        out = []
        for c in self.els():
            if c.has(cls):
                out.append(c)
            out.extend(c.find_all(cls))
        return out

    def find_tag(self, tag):
        out = []
        for c in self.els():
            if c.tag == tag:
                out.append(c)
            out.extend(c.find_tag(tag))
        return out


class Tree(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root", {}, None)
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, dict(attrs), self.cur)
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def collapse(t):
    return re.sub(r"\s+", " ", t.replace("\xa0", " ")).strip()


def raw(node):
    if isinstance(node, str):
        return node
    if node.tag in SKIP:
        return ""
    if node.tag == "br":
        return "\n"
    return "".join(raw(c) for c in node.children)


def inline(node):
    out = []
    for c in node.children:
        if isinstance(c, str):
            out.append(c)
            continue
        t = c.tag
        if t in SKIP:
            continue
        if t in ("strong", "b"):
            s = inline(c).strip()
            out.append("**" + s + "**" if s else "")
        elif t in ("em", "i"):
            s = inline(c).strip()
            out.append("*" + s + "*" if s else "")
        elif t == "code":
            out.append("`" + collapse(raw(c)) + "`")
        elif t == "a":
            href = c.attrs.get("href", "")
            label = collapse(inline(c)).rstrip("↗").strip()
            out.append("[%s](%s)" % (label, href) if href.startswith("http") else label)
        elif t == "br":
            out.append(" ")
        elif t == "img":
            out.append("[Screenshot: %s]" % c.attrs.get("alt", ""))
        else:
            out.append(inline(c))
    return "".join(out)


def para(node):
    return collapse(inline(node))


def fence(text, lang=""):
    text = text.strip("\n")
    f = "```"
    while f in text:
        f += "`"
    return "%s%s\n%s\n%s" % (f, lang, text, f)


def quote(label, body):
    lines = body.split("\n")
    return "\n".join(("> " + l) if l.strip() else ">" for l in lines)


def is_inline_only(node):
    for c in node.children:
        if isinstance(c, Node):
            if c.tag in SKIP:
                continue
            if c.tag not in INLINE:
                return False
            if c.tag in ("span", "strong", "a", "em", "b", "i", "code") and not is_inline_only(c):
                return False
    return True


def children_blocks(node):
    """Group consecutive inline children into paragraphs; recurse into block children."""
    blocks, run = [], []

    def flush():
        if run:
            holder = Node("span", {}, None)
            holder.children = list(run)
            t = para(holder)
            if t:
                blocks.append(t)
            run.clear()

    for c in node.children:
        if isinstance(c, str):
            run.append(c)
        elif c.tag in INLINE and is_inline_only(c):
            run.append(c)
        elif c.tag in SKIP:
            continue
        else:
            flush()
            blocks.extend(block(c))
    flush()
    return blocks


def list_block(node, depth=0):
    ordered = node.tag == "ol"
    lines = []
    n = 0
    for li in node.els():
        if li.tag != "li":
            continue
        n += 1
        mark = ("%d. " % n) if ordered else "- "
        inl = Node("span", {}, None)
        nested = []
        for c in li.children:
            if isinstance(c, Node) and c.tag in ("ul", "ol"):
                nested.append(c)
            else:
                inl.children.append(c)
        lines.append("  " * depth + mark + para(inl))
        for sub in nested:
            lines.append(list_block(sub, depth + 1))
    return "\n".join(lines)


def table_block(table):
    rows = []
    for tr in table.find_tag("tr"):
        cells = [c for c in tr.els() if c.tag in ("th", "td")]
        rows.append([c for c in cells])
    if not rows:
        return ""
    # drop columns whose body cells are only buttons (e.g. the "Select" column)
    ncol = len(rows[0])
    keep = []
    for i in range(ncol):
        body = [r[i] for r in rows[1:] if i < len(r)]
        if body and all(not collapse(raw(c)) and c.find_tag("button") for c in body):
            continue
        keep.append(i)

    def cell(c):
        return para(c).replace("|", "\\|")

    out = []
    for ri, r in enumerate(rows):
        out.append("| " + " | ".join(cell(r[i]) if i < len(r) else "" for i in keep) + " |")
        if ri == 0:
            out.append("|" + "|".join("---" for _ in keep) + "|")
    return "\n".join(out)


def video_block(node):
    src = node.find_tag("source")
    return "[Video: %s]" % (src[0].attrs.get("src", "") if src else "")


def block(node):
    if isinstance(node, str):
        t = collapse(node)
        return [t] if t else []
    t = node.tag
    if t in SKIP:
        return []
    if t == "pre":
        return [fence(raw(node))]
    if t == "table":
        s = table_block(node)
        return [s] if s else []
    if t in ("ul", "ol"):
        return [list_block(node)]
    if t == "video":
        return [video_block(node)]
    if t == "img":
        return ["[Screenshot: %s]" % node.attrs.get("alt", "")]
    if t == "details":
        summ = node.find_tag("summary")
        title = collapse(raw(summ[0])) if summ else "Details"
        inner = [b for c in node.els() if c.tag != "summary" for b in block(c)]
        return ["**[Expandable section: %s]**" % title] + inner
    if t == "p":
        s = para(node)
        return [s] if s else []

    if node.has("copy-btn") or node.has("uc-arrow") or node.has("card-chevron") or node.has("card-icon"):
        return []
    if node.has("overview-video-link") or node.has("overview-video-title"):
        return []
    if node.has("overview-video"):
        ti = node.find("overview-video-title")
        title = collapse(raw(ti)) if ti else "video"
        src = node.find_tag("source")
        return ["*[Video — %s: %s]*" % (title, src[0].attrs.get("src", "") if src else "")]
    if node.has("step-screenshot"):
        img = node.find_tag("img")
        alt = img[0].attrs.get("alt", "") if img else ""
        cap = node.find("step-screenshot-caption")
        s = "[Screenshot: %s" % alt
        if cap and collapse(raw(cap)) and collapse(raw(cap)) != alt:
            s += " — caption: %s" % collapse(raw(cap))
        return [s + "]"]
    if node.has("step-prompt"):
        pre = node.find_tag("pre")
        return ["Copy-paste text (use the site's Copy button):", fence(raw(pre[0]))] if pre else []
    if node.has("info-box") or node.has("warn-box"):
        label = "Warning:" if node.has("warn-box") else "Note:"
        body = "\n\n".join(children_blocks(node))
        return [quote(label, body)]
    if node.has("mode-pill"):
        return ["*[Mode: %s]*" % collapse(raw(node))]
    if node.has("mode-step"):
        num = collapse(raw(node.find("step-num")))
        body = node.find("step-body")
        title = body.find("step-title")
        out = []
        head = "#### Step %s" % num
        if title is not None:
            head += " — " + para(title)
        out.append(head)
        for c in body.els():
            if c is title:
                continue
            out.extend(block(c))
        return out
    if node.has("use-case"):
        title = para(node.find("uc-title"))
        body = node.find("uc-body")
        return ["### " + title] + children_blocks(body)
    if node.has("step-title") or node.has("uc-title") or node.has("step-num"):
        return []
    return children_blocks(node)


def render_card(path):
    tree = Tree()
    tree.feed(path.read_text(encoding="utf-8"))
    card = tree.root.find("bubble-card")
    label = collapse(raw(card.find("card-label")))
    title = collapse(raw(card.find("card-title")))
    desc = para(card.find("card-desc"))
    meta = card.find("card-meta")
    tags = []
    for s in meta.els():
        tags.append(collapse(raw(s)))
    detail = card.find("card-detail-inner")

    md = ["## %s: %s" % (label, title)]
    md.append("*Source file: `docs/tracks/%s`*" % path.name)
    md.append("**Card summary on site:** " + desc)
    md.append("**Tags / modes shown on the card:** " + " · ".join(tags))
    md.extend(children_blocks(detail))
    return "\n\n".join(md)


def main():
    parts = []
    for slug in ORDER:
        parts.append(render_card(TRACKS / (slug + ".html")))
    body = "\n\n---\n\n".join(parts)
    # tidy: collapse 3+ newlines
    body = re.sub(r"\n{3,}", "\n\n", body)
    pre = (ROOT / ".bob" / "tmp" / "preface.md").read_text(encoding="utf-8")
    app = (ROOT / "FLIGHT400-GUIDE.md").read_text(encoding="utf-8")
    app = app.replace("# Flight Reservation System (FLGHT400) — Quick Reference Guide", "## Appendix A: FLIGHT400 application quick reference (from FLIGHT400-GUIDE.md)", 1)
    app = re.sub(r"^(#{2,4}) ", lambda m: "#" + m.group(1) + " " if not m.group(0).startswith("## Appendix") else m.group(0), app, flags=re.M)
    OUT.write_text(pre.rstrip() + "\n\n---\n\n" + body + "\n\n---\n\n" + app.strip() + "\n", encoding="utf-8")
    print("wrote", OUT, OUT.stat().st_size)


if __name__ == "__main__":
    main()
