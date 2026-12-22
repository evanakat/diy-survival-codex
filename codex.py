#!/usr/bin/env python3
"""codex.py - turn Wikipedia, PDF manuals and maps into files a CrossPoint
e-reader (Waveshare ESP32-S3-ePaper-3.97 or similar 480x800 screen) can open.

  python codex.py wiki    articles.zim  OUT_DIR [--titles list.txt] [--name Medicine]
  python codex.py manual  manual.pdf    OUT_DIR [--title "First Aid"]
  python codex.py map     map.pdf       OUT_DIR [--title "Bear Lake"] [--dpi 200]

Install once:  python -m pip install libzim beautifulsoup4 lxml pymupdf pillow
"""
import argparse, html, re, struct, sys, uuid, zipfile
from pathlib import Path

W, H = 480, 800  # screen, held upright


def safe(name, limit=60):
    """A file name that FAT32 accepts."""
    name = re.sub(r'[\\/:*?"<>|\x00-\x1f]+', " ", name)
    return re.sub(r"\s+", " ", name).strip(" .")[:limit].strip(" .") or "untitled"


# ---------------------------------------------------------------- Wikipedia

DROP = ("script,style,link,meta,img,figure,picture,audio,video,svg,math,noscript,"
        "sup.reference,.mw-editsection,.navbox,.reflist,.references,.metadata,.ambox,"
        ".sistersitebox,.noprint,.mw-empty-elt,.hatnote,#toc,.toc,.zim-footer")
KEEP = {"h1", "h2", "h3", "h4", "h5", "h6", "p", "ul", "ol", "li", "b", "strong", "i",
        "em", "sub", "sup", "blockquote", "pre", "br", "dl", "dt", "dd", "a"}
SKIP_SECTIONS = {"references", "external links", "see also", "further reading", "notes",
                 "bibliography", "sources", "citations", "footnotes"}


def clean_article(raw, title):
    """Reduce an article to plain reading HTML. Returns (body_tag, lead_html)."""
    from bs4 import BeautifulSoup, Comment
    soup = BeautifulSoup(raw, "lxml")
    body = soup.select_one("#mw-content-text, .mw-parser-output") or soup.body
    if body is None:
        return None, ""
    for c in body.find_all(string=lambda s: isinstance(s, Comment)):
        c.extract()
    for t in body.select(DROP):
        t.decompose()
    # Drop reference-style sections: the heading and everything up to the next equal heading.
    for h in body.find_all(["h2", "h3"]):
        if h.parent is None or h.get_text(" ", strip=True).lower() not in SKIP_SECTIONS:
            continue
        holder = h
        while holder.parent is not None and holder.parent.name in ("div", "summary", "details", "section") \
                and holder.parent is not body and holder.parent.find(["h2", "h3"]) is h \
                and len(holder.parent.find_all(h.name)) == 1:
            holder = holder.parent
        if holder is h or not holder.find(["p", "ul", "ol"]):
            for sib in list(holder.next_siblings):
                if getattr(sib, "name", None) and (sib.name == h.name or sib.find(h.name)):
                    break
                sib.extract()
        holder.decompose()
    # Tables become one line per row, which always fits a small screen.
    for table in body.find_all("table"):
        if table.parent is None:
            continue
        rows = []
        for tr in table.find_all("tr"):
            cells = [c.get_text(" ", strip=True) for c in tr.find_all(["th", "td"])]
            cells = [c for c in cells if c]
            if cells:
                p = soup.new_tag("p")
                p.string = (cells[0] + ": " + " | ".join(cells[1:])) if len(cells) > 1 else cells[0]
                rows.append(p)
        table.replace_with(*rows) if rows else table.decompose()
    for t in body.find_all(True):
        if t.name not in KEEP:
            t.unwrap()
        else:
            t.attrs = {"href": t["href"]} if t.name == "a" and t.get("href") else {}
    for h1 in body.find_all("h1"):
        h1.decompose()
    for t in body.find_all(["p", "li", "ul", "ol", "h2", "h3", "h4", "b", "i"]):
        if t.parent is not None and not t.get_text(strip=True):
            t.decompose()
    lead, size = [], 0
    for p in body.find_all("p"):
        text = p.get_text(" ", strip=True)
        if len(text) < 40 or p.find_parent("li"):
            continue
        lead.append("<p>" + html.escape(re.sub(r"\s+([,.;:)])", r"\1", text)) + "</p>")
        size += len(text)
        if size > 900 or len(lead) == 3:
            break
    return body, "".join(lead)


def fix_links(body, base_path, targets):
    """Keep links to articles in the same volume. Turn the rest into plain text."""
    from posixpath import normpath, dirname, join
    from urllib.parse import unquote
    for a in body.find_all("a"):
        href = a.get("href", "").split("#")[0]
        dest = None
        if href and "://" not in href and not href.startswith("mailto:"):
            dest = targets.get(normpath(join(dirname(base_path), unquote(href))).lstrip("/"))
        if dest:
            a["href"] = dest
        else:
            a.unwrap()


def xhtml(title, inner):
    return ('<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n'
            '<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="en" lang="en"><head>'
            f"<title>{html.escape(title)}</title></head><body>{inner}</body></html>")


def body_to_xhtml(body):
    """Serialise as strict XHTML, with loose text wrapped in paragraphs."""
    from bs4 import BeautifulSoup, NavigableString
    block = {"h2", "h3", "h4", "h5", "h6", "p", "ul", "ol", "blockquote", "pre", "dl"}
    soup = BeautifulSoup("", "lxml")
    out, loose = [], None
    for node in list(body.children):
        if getattr(node, "name", None) in block:
            loose = None
            out.append(node.extract())
        elif isinstance(node, NavigableString) and not node.strip():
            if loose is not None:
                loose.append(" ")
        else:
            if loose is None:
                loose = soup.new_tag("p")
                out.append(loose)
            loose.append(node.extract())
    for n in out:
        # list items must sit in a list, and lists may only hold list items
        for li in n.find_all("li"):
            if li.parent is None or li.parent.name not in ("ul", "ol"):
                li.name = "p"
        for t in [n, *n.find_all(["ul", "ol"])]:
            if t.name in ("ul", "ol"):
                for c in list(t.children):
                    if getattr(c, "name", None) != "li":
                        if isinstance(c, NavigableString) and not c.strip():
                            c.extract()
                        else:
                            li = soup.new_tag("li")
                            c.replace_with(li)
                            li.append(c)
        for t in [n, *n.find_all("dl")]:
            if t.name == "dl":
                t.name = "div"
        for t in n.find_all(["dt", "dd"]):
            t.name = "div"
        # a block cannot live inside a paragraph
        for p in [n, *n.find_all("p")]:
            if p.name == "p" and p.find(list(block | {"div"})):
                p.name = "div"
        for t in n.find_all(["b", "strong", "i", "em", "a", "sub", "sup"]):
            if t.parent is not None and t.find(list(block | {"div", "li"})):
                t.unwrap()
    text = "".join(n.decode(formatter="minimal") for n in out)
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)


def write_epub(path, title, author, chapters):
    """chapters: list of (chapter_title, file_name, xhtml_text)."""
    uid = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, title + author))
    man = "".join(f'<item id="c{i}" href="{f}" media-type="application/xhtml+xml"/>'
                  for i, (_, f, _) in enumerate(chapters))
    spine = "".join(f'<itemref idref="c{i}"/>' for i in range(len(chapters)))
    nav = "".join(f'<li><a href="{f}">{html.escape(t)}</a></li>' for t, f, _ in chapters)
    ncx = "".join(f'<navPoint id="n{i}" playOrder="{i+1}"><navLabel><text>{html.escape(t)}</text>'
                  f'</navLabel><content src="{f}"/></navPoint>' for i, (t, f, _) in enumerate(chapters))
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr("mimetype", "application/epub+zip", zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml",
                   '<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
                   '<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>'
                   "</rootfiles></container>")
        z.writestr("OEBPS/content.opf",
                   '<?xml version="1.0" encoding="utf-8"?><package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="id">'
                   '<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">'
                   f'<dc:identifier id="id">{uid}</dc:identifier><dc:title>{html.escape(title)}</dc:title>'
                   f'<dc:creator>{html.escape(author)}</dc:creator><dc:language>en</dc:language>'
                   "<dc:rights>Text from Wikipedia contributors, CC BY-SA 4.0</dc:rights>"
                   '<meta property="dcterms:modified">2026-01-01T00:00:00Z</meta></metadata>'
                   '<manifest><item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>'
                   f'<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>{man}</manifest>'
                   f'<spine toc="ncx">{spine}</spine></package>')
        z.writestr("OEBPS/nav.xhtml",
                   '<?xml version="1.0" encoding="utf-8"?><!DOCTYPE html><html xmlns="http://www.w3.org/1999/xhtml" '
                   'xmlns:epub="http://www.idpf.org/2007/ops"><head><title>Contents</title></head><body>'
                   f'<nav epub:type="toc"><h1>Contents</h1><ol>{nav}</ol></nav></body></html>')
        z.writestr("OEBPS/toc.ncx",
                   '<?xml version="1.0" encoding="utf-8"?><ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">'
                   f'<head><meta name="dtb:uid" content="{uid}"/></head><docTitle><text>{html.escape(title)}</text></docTitle>'
                   f"<navMap>{ncx}</navMap></ncx>")
        for _, f, text in chapters:
            z.writestr("OEBPS/" + f, text)


def write_stardict(folder, name, entries, synonyms):
    """entries: {title: html}. synonyms: {alternative title: title}."""
    folder.mkdir(parents=True, exist_ok=True)
    stem = safe(name).replace(" ", "_").lower()

    def key(s):  # the order the StarDict format requires
        b = s.encode("utf-8")
        return bytes(c + 32 if 65 <= c <= 90 else c for c in b), b

    words = sorted((w for w in entries if 0 < len(w.encode()) < 255), key=key)
    pos = {w: i for i, w in enumerate(words)}
    idx, off = bytearray(), 0
    with open(folder / f"{stem}.dict", "wb") as d:
        for w in words:
            data = f"<h3>{html.escape(w)}</h3>{entries[w]}".encode()
            d.write(data)
            idx += w.encode() + b"\0" + struct.pack(">II", off, len(data))
            off += len(data)
    (folder / f"{stem}.idx").write_bytes(idx)
    syn = sorted(((s, pos[t]) for s, t in synonyms.items()
                  if t in pos and s not in pos and 0 < len(s.encode()) < 255), key=lambda x: key(x[0]))
    if syn:
        (folder / f"{stem}.syn").write_bytes(b"".join(s.encode() + b"\0" + struct.pack(">I", i) for s, i in syn))
    (folder / f"{stem}.ifo").write_text(
        f"StarDict's dict ifo file\nversion=2.4.2\nbookname={name}\nwordcount={len(words)}\n"
        + (f"synwordcount={len(syn)}\n" if syn else "")
        + f"idxfilesize={len(idx)}\nsametypesequence=h\n", encoding="utf-8")
    return len(words), len(syn)


def read_title_list(path):
    """Lines starting with # name a topic. Other lines are article titles."""
    topics, cur = [], None
    for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if line.startswith("#"):
            cur = (line.lstrip("# ").strip(), [])
            topics.append(cur)
        elif line:
            if cur is None:
                cur = ("Articles", [])
                topics.append(cur)
            cur[1].append(line)
    return [t for t in topics if t[1]]


def cmd_wiki(a):
    from libzim.reader import Archive
    zim = Archive(a.zim)
    name = a.name or safe(Path(a.zim).stem)
    synonyms, wanted, missing = {}, [], []

    def resolve(e):
        for _ in range(5):
            if not e.is_redirect:
                return e
            e = e.get_redirect_entry()
        return None

    print(f"Reading {a.zim} ({zim.all_entry_count:,} entries)...")
    by_id = getattr(zim, "get_entry_by_id", None) or zim._get_entry_by_id  # name varies by libzim version
    articles = {}  # path -> title
    for i in range(zim.all_entry_count):
        e = by_id(i)
        try:
            if e.is_redirect:
                t = resolve(e)
                if t is not None and t.title != e.title:
                    synonyms[e.title] = t.title
            elif e.get_item().mimetype.startswith("text/html"):
                articles[e.path] = e.title
        except (KeyError, RuntimeError):
            continue
    main = None
    try:
        main = resolve(zim.main_entry).path
    except (KeyError, RuntimeError):
        pass
    articles.pop(main, None)
    by_title = {}
    for p, t in articles.items():
        by_title.setdefault(t.lower(), p)
    alt = {s.lower(): t.lower() for s, t in synonyms.items()}

    if a.titles:
        for topic, titles in read_title_list(a.titles):
            paths = []
            for t in titles:
                k = t.replace("_", " ").lower()
                p = by_title.get(k) or by_title.get(alt.get(k, ""))
                if p and p not in paths:
                    paths.append(p)
                elif not p:
                    missing.append(t)
            for n in range(0, len(paths), a.per_volume):
                part = paths[n:n + a.per_volume]
                suffix = f" {n // a.per_volume + 1}" if len(paths) > a.per_volume else ""
                wanted.append((f"{topic}{suffix}", part))
    else:
        paths = sorted(articles, key=lambda p: articles[p].lower())
        if a.limit:
            paths = paths[:a.limit]
        for n in range(0, len(paths), a.per_volume):
            part = paths[n:n + a.per_volume]
            first, last = (safe(articles[p], 18) for p in (part[0], part[-1]))
            wanted.append((f"{name} {n // a.per_volume + 1:03d} {first} to {last}", part))
    if not wanted:
        sys.exit("No matching articles. Check the titles against the ones shown in Kiwix.")

    out = Path(a.out)
    books = out / "Wikipedia" / safe(name)
    books.mkdir(parents=True, exist_ok=True)
    leads, count = {}, 0
    for vol, paths in wanted:
        files = {p: f"a{i:04d}.xhtml" for i, p in enumerate(paths)}
        chapters = []
        for p in paths:
            title = articles[p]
            raw = bytes(zim.get_entry_by_path(p).get_item().content).decode("utf-8", "replace")
            body, lead = clean_article(raw, title)
            if body is None or not body.get_text(strip=True):
                continue
            fix_links(body, p, files)
            chapters.append((title, files[p], xhtml(title, f"<h1>{html.escape(title)}</h1>" + body_to_xhtml(body))))
            if lead:
                leads[title] = lead
        present = {f for _, f, _ in chapters}
        chapters = [(t, f, re.sub(r'<a href="(a\d{4}\.xhtml)">(.*?)</a>',
                                  lambda m: m[0] if m[1] in present else m[2], x, flags=re.S))
                    for t, f, x in chapters]
        if chapters:
            write_epub(books / (safe(vol, 80) + ".epub"), vol, "Wikipedia", chapters)
            count += len(chapters)
            print(f"  {vol}: {len(chapters)} articles")
    words, syns = write_stardict(out / "dictionaries" / safe(name), f"Wikipedia {name}", leads, synonyms)
    print(f"Done: {count} articles, {words} lookup entries, {syns} alternative names.")
    if missing:
        print(f"Not in this ZIM ({len(missing)}): " + ", ".join(missing[:20]) + (" ..." if len(missing) > 20 else ""))


# ---------------------------------------------------------- page-image books

def pack_1bit(img):
    """1-bit page: rows top to bottom, left pixel in the high bit, 1 = white."""
    data = img.convert("1", dither=0).tobytes()
    return b"XTG\0" + struct.pack("<HHBBIQ", W, H, 0, 0, len(data), 0) + data


def pack_2bit(img):
    """4-grey page: two planes, columns right to left. 0 white, 2 light, 1 dark, 3 black."""
    from PIL import ImageOps
    px = ImageOps.mirror(img.convert("L")).load()  # column 0 is now the right-hand edge
    p1, p2 = bytearray(W * H // 8), bytearray(W * H // 8)
    k = 0
    for col in range(W):
        for y0 in range(0, H, 8):
            b1 = b2 = 0
            for y in range(y0, y0 + 8):
                v = px[col, y]
                level = 0 if v > 212 else 2 if v > 140 else 1 if v > 64 else 3
                b1 = b1 << 1 | level >> 1
                b2 = b2 << 1 | level & 1
            p1[k], p2[k] = b1, b2
            k += 1
    data = bytes(p1 + p2)
    return b"XTH\0" + struct.pack("<HHBBIQ", W, H, 0, 0, len(data), 0) + data


def write_xtc(path, title, author, pages, chapters, grey):
    """pages: iterable of packed pages. chapters: list of (name, first_page) counted from 1."""
    n = len(pages)
    if not 0 < n <= 65535:
        sys.exit(f"{title}: {n} screens is outside the 1 to 65,535 the format allows. Split the PDF.")

    def text(s, size):
        return s.encode("utf-8")[:size - 1].decode("utf-8", "ignore").encode().ljust(size, b"\0")

    chap_off = 0x38 + 256
    chap = b""
    for i, (name, start) in enumerate(chapters):
        end = chapters[i + 1][1] - 1 if i + 1 < len(chapters) else n
        chap += text(name, 80) + struct.pack("<HH12x", start, max(start, end))
    table_off = chap_off + len(chap)
    data_off = table_off + 16 * n
    head = struct.pack("<4sBBHBBBBIQQQQII", b"XTCH" if grey else b"XTC\0", 1, 0, n, 0, 1, 0,
                       1 if chapters else 0, 1, 0x38, table_off, data_off, 0, chap_off if chapters else 0, 0)
    with open(path, "wb") as f:
        f.write(head + text(title, 128) + text(author, 64) + bytes(64) + chap)
        off = data_off
        for p in pages:
            f.write(struct.pack("<QIHH", off, len(p), W, H))
            off += len(p)
        for p in pages:
            f.write(p)


def crisp(img):
    """Threshold text pages. Dither pages that are mostly photo or shading."""
    from PIL import ImageOps
    img = ImageOps.autocontrast(img.convert("L"), cutoff=1)
    hist = img.histogram()
    mid = sum(hist[60:200]) / (img.width * img.height)
    if mid > 0.22:
        return img.convert("1").convert("L")
    return img.point(lambda v: 255 if v > 150 else 0)


def cmd_manual(a):
    import pymupdf
    from PIL import Image
    doc = pymupdf.open(a.pdf)
    if doc.needs_pass:
        sys.exit("This PDF is password protected.")
    title = a.title or (doc.metadata or {}).get("title") or Path(a.pdf).stem
    long_side, short_side = (H, W)  # held sideways: 800 wide, 480 high
    step = short_side - 40          # 40 px overlap, so no line is cut in half
    pages, first = [], {}
    for num, page in enumerate(doc):
        first[num] = len(pages) + 1
        probe = page.get_pixmap(dpi=50, colorspace=pymupdf.csGRAY)
        im = Image.frombytes("L", (probe.width, probe.height), probe.samples)
        box = im.point(lambda v: 255 if v < 225 else 0).getbbox()
        if box is None:
            continue                # blank page
        k = 72 / 50
        r = page.rect
        clip = pymupdf.Rect(r.x0 + box[0] * k - 6, r.y0 + box[1] * k - 6,
                            r.x0 + box[2] * k + 6, r.y0 + box[3] * k + 6) & r
        # Never blow up a narrow page past about 1.6x: it wastes pages without adding detail.
        zoom = min(long_side / clip.width, 1.6 * long_side / r.width)
        pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=clip, colorspace=pymupdf.csGRAY)
        full = Image.frombytes("L", (pix.width, pix.height), pix.samples)
        full = crisp(full)
        y = 0
        while True:
            strip = Image.new("L", (long_side, short_side), 255)
            strip.paste(full, ((long_side - full.width) // 2, -y))
            pages.append(pack_1bit(strip.rotate(90 if a.flip else -90, expand=True)))
            if y + short_side >= full.height:
                break
            y = min(y + step, full.height - short_side)
        if (num + 1) % 50 == 0:
            print(f"  {num + 1}/{len(doc)} pages")
    if not pages:
        sys.exit("No printable pages found.")
    total = len(pages)
    toc = [(("  " * (lvl - 1) + name.strip())[:70], min(first.get(p - 1, 1), total))
           for lvl, name, p in doc.get_toc() if p > 0 and lvl <= 2]
    if not toc:
        toc = [(f"Page {p + 1}", min(first[p], total)) for p in range(0, len(doc), max(1, len(doc) // 60))]
    toc.sort(key=lambda t: t[1])
    out = Path(a.out) / "Manuals"
    out.mkdir(parents=True, exist_ok=True)
    dest = out / (safe(title) + ".xtc")
    write_xtc(dest, title, a.author, pages, toc[:400], grey=False)
    print(f"Done: {dest} ({len(doc)} pages became {total} screens, {dest.stat().st_size / 1e6:.1f} MB)")


def cmd_map(a):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageMath, ImageOps
    Image.MAX_IMAGE_PIXELS = None
    src = Path(a.image)
    if src.suffix.lower() == ".pdf":
        import pymupdf
        doc = pymupdf.open(src)
        # USGS maps carry aerial photo and shading pictures that turn to mud on e-ink. Remove them.
        if not a.keep_photos and doc.get_ocgs():  # layered map, not a scan
            wide = [im[0] for im in doc[a.page - 1].get_images() if im[2] > 2000]
            for xref in wide:
                doc.update_object(xref, "<</Type/XObject/Subtype/Form/BBox[0 0 0 0]>>")
                doc.update_stream(xref, b" ")
            if wide:
                print(f"  Removed {len(wide)} background picture(s)")
        pix = doc[a.page - 1].get_pixmap(dpi=a.dpi, colorspace=pymupdf.csGRAY)
        img = Image.frombytes("L", (pix.width, pix.height), pix.samples)
    else:
        img = ImageOps.exif_transpose(Image.open(src)).convert("L")
        if a.scale != 1:
            img = img.resize((round(img.width * a.scale), round(img.height * a.scale)), Image.LANCZOS)
    # Lift tinted backgrounds to white so contour lines and labels stand out.
    k = 8
    bg = img.resize((max(1, img.width // k), max(1, img.height // k)), Image.BOX)
    bg = bg.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(4)).resize(img.size, Image.BILINEAR)
    bg = bg.point(lambda v: max(v, 90))
    img = ImageMath.lambda_eval(lambda m: m["convert"](m["min"](m["i"] * 255 / m["b"], 255), "L"), i=img, b=bg)
    title = a.title or src.stem
    sx, sy = W - 60, H - 60         # neighbouring squares overlap by 60 px
    cols = max(1, -(-(img.width - 60) // sx))
    rows = max(1, -(-(img.height - 60) // sy))
    if rows > 26:
        sys.exit("The map is too tall. Use a lower --dpi or --scale, or crop it.")
    font = ImageFont.load_default(size=22)

    def tag(d, x, y, s):
        l, t, r, b = d.textbbox((x, y), s, font=font)
        d.rectangle((l - 5, t - 5, r + 5, b + 5), fill=255, outline=0, width=2)
        d.text((x, y), s, font=font, fill=0)

    k = min(W / img.width, (H - 40) / img.height)
    small = img.resize((max(1, round(img.width * k)), max(1, round(img.height * k))), Image.LANCZOS)
    over = Image.new("L", (W, H), 255)
    ox, oy = (W - small.width) // 2, 40
    over.paste(small, (ox, oy))
    d = ImageDraw.Draw(over)
    d.text((8, 6), title[:36], font=font, fill=0)
    small_font = ImageFont.load_default(size=max(9, min(20, int(sx * k * 0.45))))
    for r in range(rows):
        for c in range(cols):
            x0, y0 = ox + c * sx * k, oy + r * sy * k
            x1 = min(ox + small.width - 1, x0 + sx * k)
            y1 = min(oy + small.height - 1, y0 + sy * k)
            if x1 > x0 and y1 > y0:
                d.rectangle((x0, y0, x1, y1), outline=0)
                d.text((x0 + 3, y0 + 1), f"{chr(65 + r)}{c + 1}", font=small_font, fill=0,
                       stroke_width=2, stroke_fill=255)
    pages, chapters = [pack_2bit(over)], [("Overview", 1)]
    for r in range(rows):
        for c in range(cols):
            tile = Image.new("L", (W, H), 255)
            tile.paste(img, (-c * sx, -r * sy))
            if tile.point(lambda v: 255 if v < 200 else 0).getbbox() is None:
                continue            # empty margin
            label = f"{chr(65 + r)}{c + 1}"
            tag(ImageDraw.Draw(tile), 10, 8, label)
            pages.append(pack_2bit(tile))
            chapters.append((label, len(pages)))
    out = Path(a.out) / "Maps"
    out.mkdir(parents=True, exist_ok=True)
    dest = out / (safe(title) + ".xtch")
    write_xtc(dest, title, "Maps", pages, chapters, grey=True)
    print(f"Done: {dest} ({rows} rows x {cols} columns, {dest.stat().st_size / 1e6:.1f} MB)")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    w = s.add_parser("wiki", help="Kiwix ZIM file to EPUB books and a lookup dictionary")
    w.add_argument("zim"); w.add_argument("out")
    w.add_argument("--titles", help="text file of article titles, with # Topic lines")
    w.add_argument("--name", help="name for this collection")
    w.add_argument("--limit", type=int, help="only the first N articles, for a trial run")
    w.add_argument("--per-volume", type=int, default=100)
    w.set_defaults(fn=cmd_wiki)
    m = s.add_parser("manual", help="PDF to page images that you read sideways")
    m.add_argument("pdf"); m.add_argument("out")
    m.add_argument("--title"); m.add_argument("--author", default="Manuals")
    m.add_argument("--flip", action="store_true", help="turn the pages the other way round")
    m.set_defaults(fn=cmd_manual)
    g = s.add_parser("map", help="map image or PDF to an overview plus grid squares")
    g.add_argument("image"); g.add_argument("out"); g.add_argument("--title")
    g.add_argument("--dpi", type=int, default=200, help="detail when the map is a PDF")
    g.add_argument("--keep-photos", action="store_true", help="keep aerial photos and shading in a PDF map")
    g.add_argument("--page", type=int, default=1); g.add_argument("--scale", type=float, default=1)
    g.set_defaults(fn=cmd_map)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
