#!/usr/bin/env python3
"""Check internal links, anchors and assets (a/link/img/script/source/video poster/srcset) in the built site (stdlib only).

Lesson sources must not write out the labs address; they call lab() instead.
Links under extra.labs_url (mkdocs.yml) are resolved against a labs checkout:
$LABS_DIR, else ../labs next to this repo (or next to the main checkout when
run from a worktree). With no checkout present they are skipped with a notice.
"""
import html
import os
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urldefrag, urlparse

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"


def labs_url():
    m = re.search(r"^\s*labs_url:\s*(\S+)", (ROOT / "mkdocs.yml").read_text(), re.M)
    return m.group(1).rstrip("/") if m else None


def labs_dir():
    cands = []
    if os.environ.get("LABS_DIR"):
        cands.append(Path(os.environ["LABS_DIR"]))
    cands.append(ROOT.parent / "labs")
    try:
        common = subprocess.run(
            ["git", "-C", str(ROOT), "rev-parse", "--path-format=absolute", "--git-common-dir"],
            capture_output=True, text=True, check=True).stdout.strip()
        cands.append(Path(common).parent.parent / "labs")
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass
    return next((c for c in cands if c.is_dir()), None)


_ENCODED = re.compile(
    r"(?:%[0-9a-f]{2})+|&(?:#x[0-9a-f]+|#[0-9]+|[a-z][a-z0-9]*);?", re.I)
_INVISIBLE = "\\\u00ad\u200b\u200c\u200d\u200e\u200f\u2060\ufeff"


def fold(text):
    """Make `text` comparable: decode, then drop what hides an address.

    Percent-encoding and HTML entities are decoded until the text stops
    changing (at most 3 passes); backslashes, zero-width characters and soft
    hyphens are removed. Whitespace stays, so an address still ends at a space.
    Returns (folded, offsets): offsets[i] is the index in `text` of the source
    of folded[i], so a match maps back to the original line.
    """
    chars, offs = list(text), list(range(len(text)))
    for _ in range(3):
        before = "".join(chars)
        out, out_offs, i = [], [], 0
        for m in _ENCODED.finditer(before):
            for j in range(i, m.start()):
                out.append(before[j]); out_offs.append(offs[j])
            tok = m.group()
            dec = html.unescape(tok) if tok[0] == "&" else unquote(tok)
            out.extend(dec); out_offs.extend([offs[m.start()]] * len(dec))
            i = m.end()
        for j in range(i, len(before)):
            out.append(before[j]); out_offs.append(offs[j])
        keep = [k for k, c in enumerate(out) if c not in _INVISIBLE]
        chars, offs = [out[k] for k in keep], [out_offs[k] for k in keep]
        if "".join(chars) == before:
            break
    return "".join(chars), offs


def source_errors(docs, base):
    """Errors for every labs address written out in a Markdown source under `docs`.

    Lessons link to the labs through the lab() macro (tools/site_macros.py), so
    the address lives only in extra.labs_url.
    """
    u = urlparse(base.rstrip("/"))
    host = re.sub(r"^www\.", "", u.netloc)
    # Scheme, //, git@ and www. are optional; ':' or '/' joins host and path.
    # Whitespace may fall between any two characters (an address split by a line break).
    loose = lambda s: r"\s*".join(re.escape(c) for c in s)
    path = u.path.strip("/")
    sep = r"\s*[:/]\s*" if path else ""
    pat = re.compile(
        r"(?<![\w.-])(?:www\.)?" + loose(host) + sep + loose(path) + r"(?![\w-])", re.I)
    errors = []
    for md in sorted(Path(docs).rglob("*.md")):
        text = md.read_text(encoding="utf-8")
        folded, offs = fold(text)
        lines = sorted({text.count("\n", 0, offs[m.start()]) + 1 for m in pat.finditer(folded)})
        for n in lines:
            errors.append(f"{md.relative_to(docs).as_posix()}:{n}: labs address written out; use {{{{ lab(...) }}}}")
    return errors


def github_slugs(text):
    """Set of GitHub heading anchors for the ATX headings in markdown `text`.

    Lowercase, drop everything but letters, digits, spaces, `-` and `_`, turn
    spaces into `-`; a repeated slug gets -1, -2, ... in document order.
    Lines inside fenced code blocks are not headings.
    """
    slugs, seen, fence = set(), {}, None
    for line in text.splitlines():
        m = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if m:
            if fence is None:
                fence = m.group(1)
            elif m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence):
                fence = None
            continue
        if fence is not None:
            continue
        h = re.match(r"^ {0,3}#{1,6}(?:[ \t]+(.*?))?[ \t]*$", line)
        if not h:
            continue
        title = re.sub(r"[ \t]+#+$", "", h.group(1) or "")
        slug = re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")
        n = seen.get(slug, 0)
        seen[slug] = n + 1
        slugs.add(slug if n == 0 else f"{slug}-{n}")
    return slugs


def srcset_urls(value):
    """URLs from a srcset, following the HTML candidate-parsing rules.

    A URL runs to whitespace (so a data: URI keeps its commas); trailing commas
    on the URL end the candidate; otherwise descriptors run to the next comma.
    """
    urls, i, n = [], 0, len(value)
    while True:
        while i < n and (value[i].isspace() or value[i] == ","):
            i += 1
        if i >= n:
            return urls
        j = i
        while j < n and not value[j].isspace():
            j += 1
        url, i = value[i:j], j
        if url.endswith(","):
            url = url.rstrip(",")
        else:  # skip descriptors up to the next comma outside parentheses
            depth = 0
            while i < n and not (value[i] == "," and depth == 0):
                depth += (value[i] == "(") - (value[i] == ")")
                i += 1
        if url:
            urls.append(url)


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "a" and a.get("name"):
            self.ids.add(a["name"])
        if tag in ("a", "link") and a.get("href") is not None:
            self.links.append(a["href"])
        elif tag in ("img", "script", "source") and a.get("src") is not None:
            self.links.append(a["src"])
        if tag == "video" and a.get("poster") is not None:
            self.links.append(a["poster"])
        if tag in ("img", "source") and a.get("srcset"):
            self.links.extend(srcset_urls(a["srcset"]))


def parse(path):
    p = Page()
    p.feed(path.read_text(encoding="utf-8"))
    return p


def resolve(page, href):
    """Map an internal href from `page` to a file under site/."""
    target = (page.parent / unquote(href)).resolve() if href else page
    try:
        target.relative_to(SITE.resolve())
    except ValueError:
        return None
    if target.is_dir():
        target = target / "index.html"
    return target


def main():
    if not SITE.is_dir():
        print("linkcheck: site/ missing; run `task docs:build` first", file=sys.stderr)
        return 2
    base = labs_url()
    ldir = labs_dir()
    if base and ldir is None:
        print(f"linkcheck: notice: no labs checkout found; skipping links under {base}")
    pages = {p: parse(p) for p in SITE.rglob("*.html")}
    if not pages:
        print("linkcheck: error: site/ has no HTML pages", file=sys.stderr)
        return 2
    errors, checked, labs_checked = [], 0, 0
    if base and (ROOT / "docs").is_dir():
        errors.extend(source_errors(ROOT / "docs", base))
    for page, info in pages.items():
        rel = page.relative_to(SITE)
        if rel.as_posix() == "404.html":
            continue  # served from any depth; uses root-absolute links without site_url
        for href in info.links:
            if href.startswith(("mailto:", "tel:", "javascript:", "data:")):
                continue
            if base and (href == base or href.startswith(base + "/")):
                if ldir is not None:
                    sub, lfrag = urldefrag(href[len(base):])
                    sub = sub.strip("/")
                    sub = re.sub(r"^(tree|blob)/[^/]+/?", "", sub)
                    labs_checked += 1
                    if sub and not (ldir / sub).exists():
                        errors.append(f"{rel}: labs path missing: {sub}")
                    elif lfrag and sub.endswith(".md") and (ldir / sub).is_file():
                        text = (ldir / sub).read_text(encoding="utf-8")
                        if unquote(lfrag) not in github_slugs(text):
                            errors.append(f"{rel}: labs anchor missing: {sub}#{lfrag}")
                continue
            if urlparse(href).scheme in ("http", "https") or href.startswith("//"):
                continue  # external: not checked
            path, frag = urldefrag(href)
            path = path.split("?", 1)[0]  # query-only href means the current page
            target = resolve(page, path)
            checked += 1
            if target is None or not target.is_file():
                errors.append(f"{rel}: broken link: {href}")
                continue
            if frag and target.suffix == ".html":
                tinfo = pages.get(target) or parse(target)
                if unquote(frag) not in tinfo.ids:
                    errors.append(f"{rel}: missing anchor: {href}")
    for e in errors:
        print(e)
    print(f"linkcheck: {len(pages)} pages, {checked} internal links, {labs_checked} labs links, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
