"""Pravi docs/ (srpska i engleska naslovna, llms.txt, sitemap, bezbednosna zaglavlja).
Pokretanje: python3 src/build.py [--preview FOLDER]"""
import base64, hashlib, html, json, math, pathlib, re, shutil, sys
from content import *
from legal import PRIVACY, TERMS
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "src", ROOT / "docs"
PREVIEW = "--preview" in sys.argv
if PREVIEW:
    OUT = pathlib.Path(sys.argv[sys.argv.index("--preview") + 1])
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(ROOT / "docs", OUT)
DATE = "2026-12-26"
TEL, TELT = "tel:+381611500534", {"sr": "061 1500 534", "en": "+381 61 1500 534"}
MAIL = "fiziolifenis@gmail.com"
MAPS = "https://www.google.com/maps?cid=11575489302139328769"
FB, IG = "https://www.facebook.com/fiziolifenis", "https://www.instagram.com/fiziolifenis"
INS = [  # logo, širina, visina, ime
    ('os-triglav.svg', 190, 60, 'Triglav osiguranje'),
    ('os-dunav.svg', 186, 60, 'Dunav osiguranje'),
    ('os-milenijum.svg', 346, 60, 'Milenijum osiguranje'),
    ('os-globos.webp', 198, 60, 'Globos osiguranje'),
    ('os-uniqa.svg', 213, 60, 'UNIQA osiguranje'),
    ('os-wiener.svg', 102, 60, 'Wiener Städtische osiguranje'),
    ('os-ddor.svg', 277, 60, 'DDOR osiguranje'),
]
SERV = {s[0]: s for s in MANUAL + PHYSICAL}
e = html.escape

def spine(n):
    """Kriva kičme sa po jednim velikim pršljenom na svaki red."""
    x = lambda t: 50 + 32 * math.sin(t * 2 * math.pi)
    pts = [(x(i / 60), i * n * 100 / 60) for i in range(61)]
    line = "M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in pts)
    big, small = "", ""
    for i in range(n):
        big += f"M{x((i+.5)/n):.1f} {i*100+50}h.01"
        for k in (.8, 1.0, 1.2):
            if i < n - 1:
                small += f"M{x((i+k)/n):.1f} {(i+k)*100:.0f}h.01"
    v = 'fill="none" stroke-linecap="round" vector-effect="non-scaling-stroke"'
    return (f'<svg viewBox="0 0 100 {n*100}" preserveAspectRatio="none" aria-hidden="true">'
            f'<path d="{line}" stroke="#edeff7" stroke-width="16" {v}/>'
            f'<path d="{small}" stroke="#434c83" stroke-width="8" {v}/>'
            f'<path d="{big}" stroke="#8bc53f" stroke-width="30" {v}/><path d="{big}" stroke="#fff" stroke-width="12" {v}/></svg>')

def scurve():
    """S-linija iz loga između dve polovine."""
    p = [(100, 0), (-60, 330), (260, 670), (100, 1000)]
    def b(t, d=0):
        c = [(1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3]
        return sum(k*q[0] for k, q in zip(c, p)), sum(k*q[1] for k, q in zip(c, p))
    c = "M100 0C-60 330 260 670 100 1000"
    dots = "".join(f"M{b(t)[0]-26:.1f} {b(t)[1]:.1f}h.01" for t in [.07+i*.0956 for i in range(10)])
    v = 'stroke-linecap="round" vector-effect="non-scaling-stroke"'
    return (f'<svg viewBox="0 0 200 1000" preserveAspectRatio="none" aria-hidden="true"><path fill="#8bc53f" d="M0 0h200v1000H0z"/>'
            f'<path fill="#434c83" d="M0 0H100C-60 330 260 670 100 1000H0z"/><path d="{c}" fill="none" stroke="#fff" stroke-width="14" {v}/>'
            f'<path d="{dots}" stroke="#fff" stroke-width="13" {v}/></svg>')

CUR = ' aria-current="page"'

def legal_main(d, L, k, privacy):
    fill = lambda t: e(t, quote=False).replace("{mail}", f'<a href="mailto:{MAIL}">{MAIL}</a>').replace("{tel}", f'<a href="{TEL}">{TELT[k]}</a>').replace("{privacy}", privacy)
    out = f'<article class="band legal"><h1>{d["name"]}</h1><p class="lead">{d["lead"]}</p><p class="date">{L["updated"]}</p>'
    for h, ps in d["body"]:
        out += f"<section><h2>{h}</h2>"
        items = [p[2:] for p in ps if p.startswith("- ")]
        done = False
        for p in ps:
            if not p.startswith("- "):
                out += f"<p>{fill(p)}</p>"
            elif not done:
                out += "<ul>" + "".join(f"<li>{fill(x)}</li>" for x in items) + "</ul>"
                done = True
        out += "</section>"
    return out + "</article>"

def schema(L, k, base):
    org, person = B + "#ambulanta", B + "#aleksandar-jovanovic"
    i = 1 if k == "sr" else 2
    clinic = {
        "@type": ["MedicalBusiness", "Physiotherapy"], "@id": org, "name": "Fiziolife",
        "alternateName": ["Fiziolife Niš", "Centar zdravlja Fizio Life Niš"],
        "legalName": "Aleksandar Jovanović PR Ambulanta za rehabilitaciju Fiziolife Niš",
        "slogan": "Život, alternativa uvek i zauvek", "description": L["desc"], "url": B,
        "telephone": "+381611500534", "email": MAIL, "taxID": "113608474",
        "identifier": {"@type": "PropertyValue", "propertyID": "MB", "value": "66947157"},
        "logo": B + "assets/img/icon-512.png", "image": [B + "assets/img/og.jpg", B + "assets/img/izlog-900.webp", B + "assets/img/prostor-900.webp"],
        "address": {"@type": "PostalAddress", "streetAddress": "Bulevar Nemanjića 85a, TPC Zona II, lokal 10", "addressLocality": "Niš", "postalCode": "18000", "addressCountry": "RS"},
        "geo": {"@type": "GeoCoordinates", "latitude": 43.3176501, "longitude": 21.9239972}, "hasMap": MAPS,
        "openingHoursSpecification": [
            {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "12:00", "closes": "19:00"},
            {"@type": "OpeningHoursSpecification", "dayOfWeek": "Saturday", "opens": "09:00", "closes": "15:00"}],
        "currenciesAccepted": "RSD", "areaServed": {"@type": "City", "name": "Niš"}, "founder": {"@id": person}, "employee": {"@id": person},
        "knowsLanguage": ["sr"], "sameAs": [MAPS, FB, IG],
        "potentialAction": {"@type": "ReserveAction", "name": L["book"], "target": {"@type": "EntryPoint", "urlTemplate": TEL, "inLanguage": "sr"}},
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": L["price"], "itemListElement": [
            {"@type": "OfferCatalog", "name": n, "itemListElement": [offer(s, i) for s in g]} for n, g in ((L["m1"], MANUAL), (L["m2"], PHYSICAL))]},
    }
    cert = [{"@type": "EducationalOccupationalCredential", "credentialCategory": "certificate", "name": c[2 + i]} for c in CERTS]
    pers = {"@type": "Person", "@id": person, "name": "Aleksandar Jovanović", "jobTitle": L["ab_role"].split(",")[0], "description": L["ab_p"][0],
            "image": B + "assets/img/aleksandar-900.webp", "worksFor": {"@id": org},
            "alumniOf": {"@type": "CollegeOrUniversity", "name": "Visoka medicinska škola strukovnih studija Ćuprija"}, "hasCredential": cert,
            "knowsAbout": [L["m1"], L["m2"]] + [s[i] for s in MANUAL[:4]]}
    graph = [clinic, pers,
        {"@type": "WebSite", "@id": B + "#website", "url": B, "name": "Fiziolife", "inLanguage": ["sr-Latn-RS", "en"], "publisher": {"@id": org}},
        {"@type": ["WebPage", "FAQPage"], "@id": L["url"] + "#webpage", "url": L["url"], "name": L["title"], "description": L["desc"], "inLanguage": L["lang"],
         "isPartOf": {"@id": B + "#website"}, "about": {"@id": org}, "author": {"@id": person}, "publisher": {"@id": org}, "datePublished": "2018-10-16", "dateModified": DATE,
         "primaryImageOfPage": {"@type": "ImageObject", "url": B + "assets/img/og.jpg", "width": 1200, "height": 630},
         "speakable": {"@type": "SpeakableSpecification", "cssSelector": ["h1", "#lead", "#faq"]},
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in L["faq"]]},
        {"@type": "VideoObject", "@id": L["url"] + "#video-snimak", "name": L["vid_h"], "description": L["vid_p"], "thumbnailUrl": B + "assets/img/video-poster-1100.webp",
         "uploadDate": DATE + "T12:00:00+01:00", "duration": "PT2M24S", "contentUrl": B + "assets/fiziolife-video.mp4", "transcript": L["vid_text"], "inLanguage": "sr-Latn-RS", "publisher": {"@id": org}}]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1).replace("</", "<\\/")

def offer(s, i):
    o = {"@type": "Offer", "itemOffered": {"@type": "Service", "name": s[i], "url": B + s[0] + "/"}}
    if s[4]:
        frm = s[3].startswith("od")
        o["priceSpecification"] = {"@type": "UnitPriceSpecification", "priceCurrency": "RSD", ("minPrice" if frm else "price"): s[4]}
    return o

def img(a, name, w, h, alt, sizes, ws=(480, 900), extra='loading="lazy" decoding="async"'):
    ss = ", ".join(f"{a}/img/{name}-{x}.webp {x}w" for x in ws)
    return f'<img src="{a}/img/{name}-{ws[0]}.webp" srcset="{ss}" sizes="{sizes}" width="{w}" height="{h}" alt="{e(alt)}" {extra}>'

def hero():
    """Uvećan znak iz loga: dve polja, S-linija i pršljenovi."""
    P = [(1290, -30), (590, 170), (1190, 500), (330, 880)]
    def at(t):
        c = [(1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3]
        return sum(k*q[0] for k, q in zip(c, P)), sum(k*q[1] for k, q in zip(c, P))
    dots = ""
    for n in range(13):
        t = .05 + n * .072
        (x, y), (x2, y2) = at(t), at(t + .01)
        l = math.hypot(x2 - x, y2 - y)
        dots += f'<circle cx="{x - 62*(y2-y)/l:.0f}" cy="{y + 62*(x2-x)/l:.0f}" r="{17 - abs(n-4)*.7:.1f}"/>'
    c = "C590 170 1190 500 330 880"
    return (f'<svg class="sign" viewBox="0 0 1440 800" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><path fill="#8bc53f" d="M0 0h1440v800H0z"/>'
            f'<path fill="#434c83" d="M0-30H1290{c}H0z"/><path d="M1290-30{c}" fill="none" stroke="#fff" stroke-width="30"/><g fill="#fff">{dots}</g></svg>')

HERO = hero()
STAR = "M12 1.8l3.1 6.6 7.2.9-5.3 5 1.4 7.1L12 17.9l-6.4 3.5L7 14.3l-5.3-5 7.2-.9z"
STARS = '<svg class="stars" viewBox="0 0 120 24" width="130" height="26" role="img" aria-label="TXT">' + "".join(f'<path transform="translate({i*24})" d="{STAR}"/>' for i in range(5)) + "</svg>"
IDX = "index.html" if PREVIEW else ""
PHONE = '<svg viewBox="0 0 24 24" width="30" height="30" aria-hidden="true"><path fill="currentColor" d="M6.62 10.79c1.44 2.83 3.76 5.14 6.59 6.59l2.2-2.2c.27-.27.67-.36 1.02-.24 1.12.37 2.33.57 3.57.57.55 0 1 .45 1 1V20c0 .55-.45 1-1 1-9.39 0-17-7.61-17-17 0-.55.45-1 1-1h3.5c.55 0 1 .45 1 1 0 1.25.2 2.45.57 3.57.11.35.03.74-.25 1.02z"/></svg>'

def page(L, k, D=None):
    """Naslovna (D=None) ili pravna stranica (D = PRIVACY / TERMS)."""
    lk = {x: ("en/" if x == "en" else "") + (D[x]["slug"] + "/" if D else "") for x in ("sr", "en")}
    path = lk[k]
    root = "../" * path.count("/")
    a = root + "assets"
    i = 1 if k == "sr" else 2
    other = root + lk["en" if k == "sr" else "sr"] + IDX
    homeurl = root + ("en/" if k == "en" else "") + IDX if D else "#main"
    if not homeurl: homeurl = "./"
    legal = lambda d: root + ("en/" if k == "en" else "") + d[k]["slug"] + "/" + IDX
    url = B + path
    title, desc = (D[k]["title"], D[k]["desc"]) if D else (L["title"], L["desc"])
    ld = schema(L, k, B) if not D else json.dumps({"@context": "https://schema.org", "@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title, "description": desc, "inLanguage": L["lang"], "dateModified": DATE, "isPartOf": {"@id": B + "#website"}, "publisher": {"@id": B + "#ambulanta"}}, ensure_ascii=False)
    hl = ' hreflang="sr"' if k == "en" else ""
    ext = f'href="{B}%s/"{hl}'
    u = lambda s: ext % s
    name = lambda s: SERV[s][i]
    css = re.sub(r"\bASSETS\b", a, (SRC / "style.css").read_text())
    tel = TELT[k]
    sub = lambda key, slugs: "".join(f'<li><a {u(s)}>{name(s)}</a></li>' for s in slugs)
    drop = lambda slug, t, slugs: (f'<li><a {u(slug)}>{t}</a><button type="button" aria-expanded="false" aria-label="{L["sub"]}: {t}"></button><ul>{sub(t, slugs)}</ul></li>')
    half = lambda t, p, im, g: (f'<div class="half">{im}<h3>{t}</h3><p>{p}</p><ul>' + "".join(
        f'<li><a {u(s[0])}>{s[i]}' + (f'<span>{s[3] if k=="sr" else ("from " if s[3].startswith("od") else "") + f"{s[4]:,} RSD"}</span>' if s[3] else "") + "</a></li>" for s in g) + "</ul></div>")
    head = f'''<!DOCTYPE html>
<html lang="{L["lang"]}">
<head>
<meta charset="utf-8">
<title>{title}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{e(desc)}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="sr-RS" href="{B}{lk["sr"]}">
<link rel="alternate" hreflang="en" href="{B}{lk["en"]}">
<link rel="alternate" hreflang="x-default" href="{B}{lk["sr"]}">
<link rel="alternate" type="text/markdown" href="{B}llms.txt" title="llms.txt">
<meta name="theme-color" content="#434c83">
<meta name="format-detection" content="telephone=no">
<meta name="google-site-verification" content="O4I8d0T19sATdaxuiCnF0kz3GAsDggsNEHRmAQmNbak">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Fiziolife">
<meta property="og:locale" content="{L["og_locale"]}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{B}assets/img/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(L["hero_alt"])}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{a}/img/emblem.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{a}/img/apple-touch-icon.png">
<link rel="preload" href="{a}/fonts/sofia-sans-condensed-800.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{a}/fonts/sofia-sans.woff2" as="font" type="font/woff2" crossorigin>
<style>{css}</style>
<script type="application/ld+json">{ld}</script>
<script src="{a}/main.js" defer></script>
</head>'''
    if D:
        main, loc, dia = legal_main(D[k], L, k, f'<a href="{legal(PRIVACY)}">{PRIVACY[k]["name"]}</a>'), "", ""
    else:
        main = f'''<section class="hero" aria-labelledby="h1">
{HERO}
<img class="man" src="{a}/img/hero-720.webp" srcset="{a}/img/hero-480.webp 480w, {a}/img/hero-720.webp 720w, {a}/img/hero-950.webp 950w" sizes="(max-width:600px) 440px, 600px" width="950" height="1285" alt="{e(L["hero_alt"])}" fetchpriority="high">
<div><h1 id="h1">{L["h1"]}</h1><p id="lead">{L["lead"]}</p>
<div class="cta"><a class="btn go" href="{TEL}">{L["call"]}</a><a class="btn ghost" href="#kontakt">{L["route"]}</a></div></div>
</section>

<section class="band pain" id="tegobe" aria-labelledby="h-pain">
<h2 id="h-pain">{L["pain_h"]}</h2><p class="lead">{L["pain_p"]}</p>
<div class="spine">{spine(len(L["pain"]))}<ul>{"".join(f'<li><h3>{t}</h3><div><p>{d}</p><div class="links">' + "".join(f'<a {u(s)}>{name(s)}</a>' for s in ss) + "</div></div></li>" for t, d, ss in L["pain"])}</ul></div>
</section>

<section id="terapije" aria-labelledby="h-th">
<div class="halfhead"><h2 id="h-th">{L["th_h"]}</h2><p class="lead">{L["th_p"]}</p></div>
<div class="halves">{half(L["m1"], L["man_p"], img(a, "masaza", 190, 190, L["man_alt"], "190px"), MANUAL)}{half(L["m2"], L["phy_p"], img(a, "tecar", 190, 190, L["phy_alt"], "420px"), PHYSICAL)}{scurve()}</div>
<p class="note">{L["price_note"]} <a {u("cenovnik")}>{L["price_link"]}</a>. {L["langnote"]}</p>
</section>

<section class="band about" id="o-nama" aria-labelledby="h-ab">
{img(a, "aleksandar", 900, 1125, L["ab_alt"], "(max-width:900px) 460px, 480px")}
<div><h2 id="h-ab">{L["ab_h"]}</h2><p class="role">{L["ab_role"]}</p>{"".join(f"<p>{p}</p>" for p in L["ab_p"])}<blockquote>{L["quote"]}</blockquote></div>
<div class="certw"><h3>{L["cert_h"]}</h3><ul class="certs">{"".join(f'<li><button type="button" data-full="{a}/img/{c[0]}-1100.webp" data-title="{e(c[2+i])}"><img src="{a}/img/{c[0]}-320.webp" width="{c[1]}" height="{c[2]}" alt="" loading="lazy" decoding="async">{c[2+i]}</button></li>' for c in CERTS)}</ul></div>
</section>

<section class="band kiro" id="kiropraktika" aria-labelledby="h-ki"><div class="kgrid">
<div><h2 id="h-ki">{L["ki_h"]}</h2><p class="lead">{L["ki_p"]}</p><ul>{"".join(f"<li><h3>{t}</h3><p>{d}</p></li>" for t, d in L["ki"])}</ul></div>
{img(a, "manuelna", 800, 911, L["ki_alt"], "(max-width:900px) 92vw, 480px", (480, 800))}
</div></section>

<section class="band" id="prvi-dolazak" aria-labelledby="h-st"><h2 id="h-st">{L["st_h"]}</h2>
<ol class="steps">{"".join(f"<li><h3>{t}</h3><p>{d}</p></li>" for t, d in L["st"])}</ol>
<div class="safe">{img(a, "kicma-model", 900, 561, L["pain_alt"], "(max-width:900px) 92vw, 620px")}<div><h3>{L["safe_h"]}</h3><p>{L["safe_p"]}</p></div></div></section>

<section class="band vid" id="video" aria-labelledby="h-vid">
<div><h2 id="h-vid">{L["vid_h"]}</h2><p class="lead">{L["vid_p"]}</p><p class="links"><a {u("video")}>{L["vid_more"]}</a></p>
<details><summary>{L["vid_tr"]}</summary><p>{L["vid_text"]}</p></details></div>
<div><button class="play" id="play" type="button" aria-label="{L["vid_play"]}" data-title="{e(L["vid_h"])}" data-src="{a}/fiziolife-video.mp4"{f' data-track="{a}/fiziolife-video.en.vtt"' if k == "en" else ""}>{img(a, "video-poster", 1100, 619, "", "(max-width:1240px) 92vw, 1240px", (640, 1100, 1800))}</button></div>
</section>

<section class="band" id="oprema" aria-labelledby="h-eq"><h2 id="h-eq">{L["eq_h"]}</h2><p class="lead">{L["eq_p"]}</p>
<ul class="eq">{"".join(f'<li><figure>{img(a, n, w, h, c, "(max-width:600px) 92vw, 1240px" if n == "prostor" else "(max-width:600px) 92vw, 620px")}<figcaption>{c}</figcaption></figure></li>' for n, w, h, c in L["eq"])}</ul></section>

<section class="band rev" id="iskustva" aria-labelledby="h-rv"><h2 id="h-rv">{L["rv_h"]}</h2><p class="lead">{L["rv_p"]} {L["rv_note"]}</p>
<ul class="rv">{"".join(f"<li>{STARS.replace('TXT', L['rv_star'])}<blockquote>{q}</blockquote><p><b>{n}</b>, {w}</p></li>" for q, n, w in L["rv"])}</ul>
<p class="links"><a href="{MAPS}" rel="noopener">{L["rv_g"]}</a><a {u("iskustvo-korisnika")}>{L["rv_all"]}</a></p></section>

<section class="band faq" id="faq" aria-labelledby="h-faq"><div><h2 id="h-faq">{L["faq_h"]}</h2><p class="lead">{L["faq_p"]}</p></div>
<div>{"".join(f"<details{' open' if n == 0 else ''}><summary><h3>{q}</h3></summary><p>{x}</p></details>" for n, (q, x) in enumerate(L["faq"]))}</div></section>
'''
        loc = f'''

<section class="band loc" id="kontakt" aria-labelledby="h-loc">
<div><h2 id="h-loc">{L["loc_h"]}</h2><p class="lead">{L["loc_p"]}</p>
<dl class="info"><div><dt>{L["addr"]}</dt><dd><address>Bulevar Nemanjića 85a<br>TPC Zona II, lokal 10<br>18000 Niš</address></dd></div>
<div><dt>{L["hours"]}</dt><dd><table>{"".join(f'<tr><th scope="row">{d}</th><td>{h}</td></tr>' for d, h in L["hrs"])}</table></dd></div>
<div><dt>{L["tel"]}</dt><dd><a href="{TEL}">{tel}</a></dd></div><div><dt>{L["mail"]}</dt><dd><a href="mailto:{MAIL}">{MAIL}</a></dd></div></dl>
<div class="cta"><a class="btn go" href="{TEL}">{L["call"]}</a><a class="btn ghost" href="{MAPS}" rel="noopener">{L["map"]}</a></div></div>
<div class="photos">{img(a, "izlog", 900, 500, L["izlog_alt"], "(max-width:900px) 92vw, 590px")}{img(a, "ulaz", 900, 678, L["ulaz_alt"], "(max-width:900px) 92vw, 590px")}</div>
<div class="ins"><div><h3>{L["ins_h"]}</h3><p>{L["ins_p"]}</p></div><ul>{"".join(f'<li><img src="{a}/img/{f}" width="{w}" height="{h}" alt="{n}" loading="lazy" decoding="async"></li>' for f, w, h, n in INS)}</ul></div>
</section>
'''
        dia = f'''<dialog id="cert" aria-label="{L["cert_h"]}"><img alt=""><button class="btn go" type="button">{L["close"]}</button></dialog>
'''
    body = f'''
<body>
<a class="skip" href="#main">{L["skip"]}</a>
<div class="top"><div><span>{L["hours_short"]}</span><span>Bulevar Nemanjića 85a, TPC Zona II, lokal 10, Niš</span></div></div>
<header class="head"><div class="bar">
<a class="logo" href="{homeurl}"><img src="{a}/img/logo.svg" width="182" height="54" alt="Fiziolife, {L["breadcrumb"].lower()}"></a>
<nav aria-label="{L["nav"]}"><ul class="menu" id="menu">
<li><a href="{homeurl}"{"" if D else CUR}>{L["home"]}</a></li>
{drop("manuelna-terapija", L["m1"], MENU_MANUAL)}
{drop("fizikalna-terapija", L["m2"], MENU_PHYSICAL)}
<li><a {u("cenovnik")}>{L["price"]}</a></li>
<li><a {u("video")}>{L["video"]}</a></li>
<li><a {u("iskustvo-korisnika")}>{L["exp"]}</a></li>
<li><a {u("kontakt")}>{L["contact"]}</a></li>
</ul></nav>
<a class="lang" href="{other}" hreflang="{L["sw_lang"]}" lang="{L["sw_lang"]}">{L["switch"]}</a>
<button class="burger" id="burger" type="button" aria-expanded="false" aria-controls="menu" aria-label="{L["menu"]}"><span></span></button>
</div></header>
<main id="main" tabindex="-1">

{main}</main>
{loc}<footer><img class="mark" src="{a}/img/logo-light.svg" width="1240" height="369" alt="Fiziolife, život, alternativa uvek i zauvek" loading="lazy"><div class="fg">
<div><p>{L["f_about"]}</p><p><a href="{TEL}">{tel}</a><br><a href="mailto:{MAIL}">{MAIL}</a></p><p class="links"><a href="{FB}" rel="noopener">Facebook</a><a href="{IG}" rel="noopener">Instagram</a><a href="{MAPS}" rel="noopener">Google</a></p></div>
<nav aria-labelledby="f1"><h2 id="f1">{L["m1"]}</h2><ul>{sub("", MENU_MANUAL)}</ul></nav>
<nav aria-labelledby="f2"><h2 id="f2">{L["m2"]}</h2><ul>{sub("", MENU_PHYSICAL)}</ul></nav>
<div><h2>{L["f_info"]}</h2><ul><li><a {u("cenovnik")}>{L["price"]}</a></li><li><a {u("video")}>{L["video"]}</a></li><li><a {u("iskustvo-korisnika")}>{L["exp"]}</a></li><li><a {u("saveti")}>{L["f_tips"]}</a></li><li><a {u("kontakt")}>{L["contact"]}</a></li><li><a href="{other}" hreflang="{L["sw_lang"]}" lang="{L["sw_lang"]}">{L["switch_label"]}</a></li><li><a href="{legal(PRIVACY)}">{PRIVACY[k]["name"]}</a></li><li><a href="{legal(TERMS)}">{TERMS[k]["name"]}</a></li></ul></div>
</div>
<div class="end"><p>{L["f_legal"]}: Aleksandar Jovanović PR Ambulanta za rehabilitaciju Fiziolife Niš, MB 66947157, PIB 113608474.</p><p>{L["disc"]} {L["updated"]}</p><p>© 2018–2026 Fiziolife. {L["rights"]}</p></div>
</footer>
<a class="fab" href="{TEL}" aria-label="{L["call"]}">{PHONE}</a>
{dia}</body>
</html>
'''
    return head + body, css

def llms():
    line = lambda s: f"- [{s[1]}]({B}{s[0]}/): {s[2]}" + (f", {s[3].replace('od ', 'from ').replace(' din.', ' RSD')}" if s[3] else "")
    faq = lambda L: "\n\n".join(f"**{q}**\n{a}" for q, a in L["faq"])
    return f"""# Fiziolife

> Ambulanta za rehabilitaciju u Nišu: kiropraktika, manuelna i fizikalna terapija. Rehabilitation clinic in Niš, Serbia: chiropractic, manual and physical therapy. Led by Aleksandar Jovanović, senior physiotherapist with 20 years of experience.

- Adresa / Address: Bulevar Nemanjića 85a, TPC Zona II, lokal 10, 18000 Niš, Srbija
- Telefon / Phone: +381 61 1500 534
- Email: {MAIL}
- Radno vreme / Hours: Mon–Fri 12:00–19:00, Sat 9:00–15:00, Sun closed (Europe/Belgrade)
- Zakazivanje / Booking: by phone. There is no online booking form.
- Mapa / Map: {MAPS}
- Osiguranje / Insurance partners: {", ".join(x[3] for x in INS)}
- Ažurirano / Updated: {DATE}

## Stranice / Pages

- [Naslovna]({B}): srpski
- [Home]({B}en/): English
- [Cenovnik]({B}cenovnik/): ceo cenovnik / full price list (Serbian)
- [Iskustvo korisnika]({B}iskustvo-korisnika/): patient experiences (Serbian)
- [Kontakt]({B}kontakt/): contact (Serbian)
- [{PRIVACY["sr"]["name"]}]({B}{PRIVACY["sr"]["slug"]}/) / [{PRIVACY["en"]["name"]}]({B}en/{PRIVACY["en"]["slug"]}/)
- [{TERMS["sr"]["name"]}]({B}{TERMS["sr"]["slug"]}/) / [{TERMS["en"]["name"]}]({B}en/{TERMS["en"]["slug"]}/)

## Manuelna terapija / Manual therapy

{chr(10).join(map(line, MANUAL))}

## Fizikalna terapija / Physical therapy

{chr(10).join(map(line, PHYSICAL))}

## Stručnost / Credentials

{chr(10).join("- " + c[4] for c in CERTS)}

## Pitanja i odgovori

{faq(SR)}

## Questions and answers

{faq(EN)}

## Napomena / Note

{SR["disc"]} {EN["disc"]}
"""

hashes = []
PAGES = [(L, k, D) for D in (None, PRIVACY, TERMS) for L, k in ((SR, "sr"), (EN, "en"))]
URLS = {}
for L, k, D in PAGES:
    slug = ("en/" if k == "en" else "") + (D[k]["slug"] + "/" if D else "")
    URLS.setdefault(id(D), {})[k] = B + slug
    f = slug + "index.html"
    t, css = page(L, k, D)
    if PREVIEW:
        t = t.replace("</title>", '</title>\n<meta name="claude:search" content="Homepage of a rehabilitation and chiropractic clinic, in Serbian and English. Visitors read about therapies, prices, the therapist, first visits and frequent questions, watch a short film and find the phone number and address. Indigo and green, with a spine curve taken from the logo.">', 1)
    (OUT / f).parent.mkdir(parents=True, exist_ok=True)
    (OUT / f).write_text(t)
    hashes.append("'sha256-" + base64.b64encode(hashlib.sha256(css.encode()).digest()).decode() + "'")
shutil.copy(SRC / "main.js", OUT / "assets/main.js")
shutil.copy(SRC / "fiziolife-video.en.vtt", OUT / "assets/fiziolife-video.en.vtt")
(OUT / "llms.txt").write_text(llms())
bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-User", "Claude-SearchBot", "PerplexityBot", "Google-Extended", "Applebot-Extended"]
(OUT / "robots.txt").write_text("User-agent: *\nDisallow:\n\n# AI asistenti i pretrage su dobrodošli\n" + "\n".join("User-agent: " + b for b in bots) + f"\nAllow: /\n\nSitemap: {B}sitemap.xml\n")
sm = ""
for u in URLS.values():
    alt = "".join(f'<xhtml:link rel="alternate" hreflang="{h}" href="{x}"/>' for h, x in (("sr-RS", u["sr"]), ("en", u["en"]), ("x-default", u["sr"])))
    sm += "".join(f"<url><loc>{x}</loc><lastmod>{DATE}</lastmod>{alt}</url>\n" for x in u.values())
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + sm + "</urlset>\n")
csp = f"default-src 'none'; script-src 'self'; style-src {' '.join(sorted(set(hashes)))}; img-src 'self' data:; font-src 'self'; media-src 'self'; connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; upgrade-insecure-requests"
(OUT / ".htaccess").write_text(f"""# Bezbednosna zaglavlja i keš (LiteSpeed / Apache).
# Važi za statičnu naslovnu. Na WordPress instalaciji CSP ne treba uključivati globalno, jer bi zaključao admin panel.
Options -Indexes
<IfModule mod_headers.c>
Header always set Strict-Transport-Security "max-age=31536000"
Header always set X-Content-Type-Options "nosniff"
Header always set X-Frame-Options "DENY"
Header always set Referrer-Policy "strict-origin-when-cross-origin"
Header always set Permissions-Policy "camera=(), microphone=(), geolocation=(), payment=(), usb=()"
Header always set Cross-Origin-Opener-Policy "same-origin"
<FilesMatch "\\.html$">
Header always set Content-Security-Policy "{csp}"
Header set Cache-Control "no-cache"
</FilesMatch>
<FilesMatch "\\.(webp|jpg|png|svg|ico|woff2|mp4|vtt)$">
Header set Cache-Control "public, max-age=31536000"
</FilesMatch>
<FilesMatch "\\.js$">
Header set Cache-Control "public, max-age=86400"
</FilesMatch>
</IfModule>
AddType text/vtt .vtt
AddType text/markdown .md
<IfModule mod_deflate.c>
AddOutputFilterByType DEFLATE text/html text/css application/javascript image/svg+xml text/plain application/xml text/vtt
</IfModule>
""")
if PREVIEW:
    for x in (".htaccess", "robots.txt", "sitemap.xml"):
        (OUT / x).unlink()
