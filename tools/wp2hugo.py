#!/usr/bin/env python3
"""Migracja z WordPressa do Hugo.

Wczytuje plik eksportu WordPressa (Narzędzia -> Eksport -> Wszystkie treści, plik .xml)
i zapisuje:

  content/posts/<slug>.md            wpisy (front matter + treść w Markdown)
  content/category/<slug>/_index.md  nazwy kategorii (żeby adresy /category/... były jak w WP)
  content/tag/<slug>/_index.md       nazwy tagów
  data/comments/<slug>.json          zatwierdzone komentarze (tylko autor, data, treść i odpowiedź na)

Adresy mailowe, IP i strony autorów komentarzy NIE są przenoszone.
Szkice i wpisy prywatne są pomijane. Strony statyczne (Kontakt itp.) są wypisywane na koniec,
a z opcją --pages zapisywane do content/<slug>.md (nadpisują istniejące pliki o tych nazwach).

Użycie:
  pip install markdownify
  python tools/wp2hugo.py eksport.xml            # z katalogu projektu Hugo
  python tools/wp2hugo.py eksport.xml --out .. --site-host tramwajowy.pl --pages
"""
import argparse
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote
import xml.etree.ElementTree as ET

try:
    from markdownify import markdownify
except ImportError:
    sys.exit("Brakuje biblioteki markdownify. Zainstaluj ją: pip install markdownify")

BLOCK_START = re.compile(
    r"\s*<(ul|ol|li|h[1-6]|blockquote|div|figure|table|pre|iframe|hr|p|script|style|!--)", re.I
)
RAW_BLOCKS = re.compile(r"<(iframe|video|audio|script|table)\b.*?</\1>", re.I | re.S)
INVALID_XML = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def yaml_str(value):
    # Łańcuch JSON w cudzysłowie jest poprawnym łańcuchem YAML.
    return json.dumps(value, ensure_ascii=False)


def safe_name(slug):
    return re.sub(r'[\\/:*?"<>|\s]+', "-", slug).strip("-.") or "bez-nazwy"


def load_wxr(path):
    raw = Path(path).read_bytes().decode("utf-8", errors="replace")
    raw = INVALID_XML.sub("", raw)
    ns = {}
    for prefix in ("wp", "content", "excerpt", "dc"):
        m = re.search(r'xmlns:%s="([^"]+)"' % prefix, raw)
        if not m:
            sys.exit("To nie wygląda na eksport WordPressa (brak przestrzeni nazw %s)." % prefix)
        ns[prefix] = m.group(1)
    root = ET.fromstring(raw)
    channel = root.find("channel")
    if channel is None:
        sys.exit("Nieprawidłowy plik: brak elementu <channel>.")
    return channel, ns


def wpautop(text):
    """Uproszczone odtworzenie akapitów, które WordPress dodaje przy wyświetlaniu."""
    if re.search(r"<p[\s>]", text, re.I):
        return text
    blocks = re.split(r"\n\s*\n", text.strip())
    out = []
    for b in blocks:
        if not b.strip():
            continue
        if BLOCK_START.match(b):
            out.append(b)
        else:
            out.append("<p>" + b.strip().replace("\n", "<br />\n") + "</p>")
    return "\n\n".join(out)


def convert_body(text, site_host, warnings, slug):
    if not text:
        return ""
    # [caption ...]<img> podpis[/caption] -> sama zawartość
    text = re.sub(r"\[caption[^\]]*\](.*?)\[/caption\]", r"\1", text, flags=re.S)
    # inne skróty WordPressa: zostawiamy komentarz i ostrzegamy
    def shortcode(m):
        warnings.append("%s: nieprzeniesiony skrót [%s]" % (slug, m.group(1)))
        return "<!-- %s -->" % m.group(0)
    text = re.sub(r"\[(gallery|playlist|audio|video|embed)\b[^\]]*\]", shortcode, text)

    # adresy zdjęć z wp-content/uploads zostają pod tą samą ścieżką
    host = re.escape(site_host)
    text = re.sub(r"(https?:)?//(www\.)?%s/wp-content/uploads/" % host, "/wp-content/uploads/", text)

    text = text.replace("&nbsp;", " ").replace("\xa0", " ")

    # stare skrypty reklamowe (AdSense) nie mają sensu na nowej stronie
    def drop_ads(m):
        if re.search(r"google_ad|adsbygoogle|googlesyndication", m.group(0), re.I):
            dropped.append(slug)
            return ""
        return m.group(0)
    dropped = []
    text = re.sub(r"<script\b.*?</script>", drop_ads, text, flags=re.I | re.S)
    if dropped:
        warnings.append("%s: usunięto skrypt reklamowy Google" % slug)

    # iframe, video, audio, script i tabele zostają jako surowy HTML. Chowamy je przed
    # dalszą obróbką, żeby nie dostały dodatkowych <br /> w środku.
    raws = []
    def keep_raw(m):
        raws.append(m.group(0))
        return "@@RAW%d@@" % (len(raws) - 1)
    text = RAW_BLOCKS.sub(keep_raw, text)

    text = wpautop(text)

    more = "@@WPMORE@@"
    text = re.sub(r"<!--\s*more\s*-->", "\n\n<p>%s</p>\n\n" % more, text, flags=re.I)

    markdown = markdownify(text, heading_style="ATX", bullets="-", escape_asterisks=False,
                           escape_underscores=False)
    markdown = markdown.replace(more, "<!--more-->")
    for i, raw in enumerate(raws):
        markdown = markdown.replace("@@RAW%d@@" % i, "\n\n" + raw + "\n\n")
    markdown = re.sub(r"\n{3,}", "\n\n", markdown)
    return markdown.strip() + "\n"


def plain_comment(text):
    text = re.sub(r"<br\s*/?>|</p>", "\n", text or "", flags=re.I)
    text = re.sub(r"<[^>]+>", "", text)
    return html.unescape(text).strip()


def main():
    ap = argparse.ArgumentParser(description="Eksport WordPressa -> Hugo")
    ap.add_argument("export", help="plik eksportu WordPressa (.xml)")
    ap.add_argument("--out", default=".", help="katalog projektu Hugo (domyślnie bieżący)")
    ap.add_argument("--site-host", default="tramwajowy.pl", help="domena bloga (do adresów zdjęć)")
    ap.add_argument("--pages", action="store_true",
                    help="zapisz też strony statyczne (np. Kontakt) do content/<slug>.md")
    args = ap.parse_args()

    out = Path(args.out)
    channel, ns = load_wxr(args.export)
    wp = lambda tag: "{%s}%s" % (ns["wp"], tag)
    content_encoded = "{%s}encoded" % ns["content"]

    posts = {}
    skipped = {"szkice/prywatne": 0, "pingi": 0, "niezatwierdzone komentarze": 0}
    pages = []
    page_files = {}
    warnings = []
    terms = {"category": {}, "tag": {}}
    used_slugs = set()
    comment_total = 0

    for item in channel.findall("item"):
        ptype = item.findtext(wp("post_type"))
        status = item.findtext(wp("status"))
        title = (item.findtext("title") or "").strip()
        if ptype == "page" and status == "publish":
            page_slug = safe_name(unquote(item.findtext(wp("post_name")) or "") or title)
            pages.append((title, page_slug))
            page_files[page_slug] = "---\ntitle: %s\n---\n\n%s" % (
                yaml_str(title or page_slug),
                convert_body(item.findtext(content_encoded) or "", args.site_host, warnings, page_slug))
            continue
        if ptype != "post":
            continue
        if status != "publish":
            skipped["szkice/prywatne"] += 1
            continue

        post_id = item.findtext(wp("post_id")) or "0"
        slug = safe_name(unquote(item.findtext(wp("post_name")) or "") or "wpis-" + post_id)
        if slug in used_slugs:
            slug = "%s-%s" % (slug, post_id)
        used_slugs.add(slug)

        date = (item.findtext(wp("post_date")) or "").strip()
        if not date or date.startswith("0000"):
            date = (item.findtext(wp("post_date_gmt")) or "1970-01-01 00:00:00").strip()
        date = date.replace(" ", "T")

        cats, tags = [], []
        for c in item.findall("category"):
            domain = c.get("domain")
            nice = c.get("nicename") or ""
            name = (c.text or "").strip()
            if not nice:
                continue
            if domain == "category":
                cats.append(nice)
                terms["category"][nice] = name
            elif domain == "post_tag":
                tags.append(nice)
                terms["tag"][nice] = name

        body = convert_body(item.findtext(content_encoded) or "", args.site_host, warnings, slug)

        fm = ["---", "title: " + yaml_str(title or slug), "date: " + date]
        if cats:
            fm.append("category: " + json.dumps(cats, ensure_ascii=False))
        if tags:
            fm.append("tag: " + json.dumps(tags, ensure_ascii=False))
        fm.append("---\n")
        posts[slug] = "\n".join(fm) + "\n" + body

        # komentarze
        authors = {}
        raw_comments = item.findall(wp("comment"))
        for c in raw_comments:
            authors[c.findtext(wp("comment_id"))] = (c.findtext(wp("comment_author")) or "").strip()
        comments = []
        for c in raw_comments:
            if (c.findtext(wp("comment_type")) or "") in ("pingback", "trackback"):
                skipped["pingi"] += 1
                continue
            if (c.findtext(wp("comment_approved")) or "") != "1":
                skipped["niezatwierdzone komentarze"] += 1
                continue
            entry = {
                "author": (c.findtext(wp("comment_author")) or "").strip() or "Anonim",
                "date": (c.findtext(wp("comment_date")) or "").strip().replace(" ", "T"),
                "content": plain_comment(c.findtext(wp("comment_content"))),
            }
            parent = authors.get(c.findtext(wp("comment_parent")))
            if parent:
                entry["reply_to"] = parent
            comments.append(entry)
        comments.sort(key=lambda e: e["date"])
        if comments:
            cdir = out / "data" / "comments"
            cdir.mkdir(parents=True, exist_ok=True)
            (cdir / (slug + ".json")).write_text(
                json.dumps(comments, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            comment_total += len(comments)

    pdir = out / "content" / "posts"
    pdir.mkdir(parents=True, exist_ok=True)
    for slug, text in posts.items():
        (pdir / (slug + ".md")).write_text(text, encoding="utf-8")

    if args.pages:
        for slug, text in page_files.items():
            (out / "content" / (slug + ".md")).write_text(text, encoding="utf-8")

    for kind, mapping in terms.items():
        for nice, name in mapping.items():
            d = out / "content" / kind / safe_name(nice)
            d.mkdir(parents=True, exist_ok=True)
            (d / "_index.md").write_text("---\ntitle: %s\n---\n" % yaml_str(name or nice), encoding="utf-8")

    print("Wpisy: %d" % len(posts))
    print("Komentarze: %d" % comment_total)
    for k, v in skipped.items():
        if v:
            print("Pominięto (%s): %d" % (k, v))
    if pages:
        print("\nStrony statyczne (%s):" % ("zapisane" if args.pages else "NIE zapisane, użyj --pages"))
        for title, slug in pages:
            print("  - %s (%s)" % (title, slug))
    if warnings:
        print("\nUwagi:")
        for w in sorted(set(warnings)):
            print("  - " + w)


if __name__ == "__main__":
    main()
