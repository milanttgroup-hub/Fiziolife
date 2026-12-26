"""Pravi docs/ (srpska i engleska naslovna, llms.txt, sitemap, bezbednosna zaglavlja).
Pokretanje: python3 src/build.py [--preview FOLDER]"""
import base64, hashlib, html, json, math, pathlib, re, shutil, sys
from content import *
from legal import PRIVACY, TERMS
import blog, stranice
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
PODSTR = stranice.load()  # sve stranice osim naslovne i pravnih
BLOG = blog.load()  # tekstovi u rubrici Saveti, samo srpski
e = html.escape

def scurve():
    """Tanka S-linija iz loga između dve liste."""
    c = "M50 0C10 330 90 670 50 1000"
    return (f'<svg class="s" viewBox="0 0 100 1000" preserveAspectRatio="none" aria-hidden="true"><path d="{c}" vector-effect="non-scaling-stroke"/></svg>')

CUR = ' aria-current="page"'

def legal_main(d, L, k, privacy, crumbs):
    fill = lambda t: e(t, quote=False).replace("{mail}", f'<a href="mailto:{MAIL}">{MAIL}</a>').replace("{tel}", f'<a href="{TEL}">{TELT[k]}</a>').replace("{privacy}", privacy)
    out = f'<article class="band legal">{crumbs}<h1>{d["name"]}</h1><p class="lead">{d["lead"]}</p><p class="date">{L["updated"]}</p>'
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

def video_ld(L, url):
    return {"@type": "VideoObject", "@id": url + "#video-snimak", "name": L["vid_h"], "description": L["vid_p"], "thumbnailUrl": B + "assets/img/video-cover-1100.webp",
         "uploadDate": DATE + "T12:00:00+01:00", "duration": "PT2M24S", "contentUrl": B + "assets/fiziolife-video.mp4", "transcript": L["vid_text"], "inLanguage": "sr-Latn-RS", "publisher": {"@id": B + "#ambulanta"}}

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
        video_ld(L, L["url"])]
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

G = {  # ikonice: siva linija, naglasak u boji loga
    "talk": ("M8 10h32v22H22l-8 7v-7H8z", "M15 18h18M15 24h11"),
    "look": ("M21 9a12 12 0 1 0 0 24 12 12 0 0 0 0-24zM30 30l10 10", "M21 15v.01M21 19v.01M21 23v.01M21 27v.01"),
    "plan": ("M11 6h26v36H11z", "M17 16l2 2 4-4M28 16h4M17 25l2 2 4-4M28 25h4M17 35h15"),
    "clock": ("M24 7a17 17 0 1 0 0 34 17 17 0 0 0 0-34z", "M24 14v10l7 4"),
    "disc": ("M10 7h26v10H10zM10 31h26v10H10z", "M12 24c4-5 21-5 29 0-8 5-25 5-29 0z"),
    "joint": ("M12 5h20v9H12zM12 34h20v9H12z", "M18 19.500h20v9H18z"),
    "atlas": ("M24 6a10 10 0 1 0 0 20 10 10 0 0 0 0-20zM24 40v4", "M14 33a10 4 0 1 0 20 0 10 4 0 1 0-20 0z"),
    "safe": ("M24 5l15 6v12c0 10-7 17-15 20C16 40 9 33 9 23V11z", "M17 23l5 5 9-10"),
    "pin": ("M24 43S10 29 10 19a14 14 0 0 1 28 0c0 10-14 24-14 24z", "M24 14a5 5 0 1 0 0 10 5 5 0 0 0 0-10z"),
    "tel": ("M13.500 8h7l3 9-4.500 3.500c2 4 4.500 6.500 8.500 8.500L31 24.500l9 3v7c0 3-2 5.500-5 5.500C21 39 9 27 8 13c0-3 2.500-5 5.500-5z", "M28 9c6 1 10 5 11 11"),
    "mail": ("M7 11h34v26H7z", "M8 13l16 13 16-13"),
}
def icon(n):
    return f'<svg class="ic" viewBox="0 0 48 48" width="48" height="48" aria-hidden="true"><path d="{G[n][0]}"/><path class="a" d="{G[n][1]}"/></svg>'

def figure():
    """Linijski crtež tela: tačke i linije vode do šest tegoba."""
    half = ("M212 98C212 113 217 121 233 127C256 136 273 142 281 167C290 200 292 240 300 280C306 312 314 340 318 372C323 390 324 404 317 414C310 420 304 412 303 400C300 372 288 340 281 306C274 270 268 236 262 206"
            "C258 250 246 280 248 312C250 344 262 366 264 396C267 450 256 500 249 548C255 590 247 630 236 676C236 690 250 696 250 706H214C211 690 214 676 212 660C207 620 212 590 210 552C208 500 206 450 200 414")
    dots = "".join(f'<circle cx="200" cy="{116+i*17}" r="{1.8+i*.13:.1f}"/>' for i in range(17))
    pts = [("L", 0, 200, 133), ("R", 0, 270, 160), ("L", 240, 200, 320), ("R", 240, 214, 292), ("L", 480, 158, 402), ("R", 480, 229, 548)]
    lead = "".join(f'<path d="M{0 if q=="L" else 400} {y+.5}H{60 if q=="L" else 340}L{px} {py}"/>' for q, y, px, py in pts)
    mark = "".join(f'<circle cx="{px}" cy="{py}" r="6"/>' for _, _, px, py in pts)
    return (f'<svg class="body" viewBox="0 0 400 720" width="400" height="720" aria-hidden="true"><g class="lead">{lead}</g><g class="fig"><ellipse cx="200" cy="61" rx="29" ry="37"/><path d="{half}"/><path transform="matrix(-1 0 0 1 400 0)" d="{half}"/></g>'
            f'<g class="dots">{dots}</g><g class="mark">{mark}</g></svg>')

STAR = "M12 1.8l3.1 6.6 7.2.9-5.3 5 1.4 7.1L12 17.9l-6.4 3.5L7 14.3l-5.3-5 7.2-.9z"
STARS = '<svg class="stars" viewBox="0 0 120 24" width="130" height="26" role="img" aria-label="TXT">' + "".join(f'<path transform="translate({i*24})" d="{STAR}"/>' for i in range(5)) + "</svg>"
IDX = "index.html" if PREVIEW else ""
PHONE = '<svg viewBox="0 0 24 24" width="30" height="30" aria-hidden="true"><path fill="currentColor" d="M6.62 10.79c1.44 2.83 3.76 5.14 6.59 6.59l2.2-2.2c.27-.27.67-.36 1.02-.24 1.12.37 2.33.57 3.57.57.55 0 1 .45 1 1V20c0 .55-.45 1-1 1-9.39 0-17-7.61-17-17 0-.55.45-1 1-1h3.5c.55 0 1 .45 1 1 0 1.25.2 2.45.57 3.57.11.35.03.74-.25 1.02z"/></svg>'

def page(L, k, D=None):
    """Naslovna (D=None), pravna stranica (D = PRIVACY / TERMS) ili podstranica (D iz PODSTR)."""
    post = D and "blog" in D
    pod = D and "id" in D
    lk = {x: ("en/" if x == "en" else "") + (D[x]["slug"] + "/" if D else "") for x in ("sr", "en") if not post or x in D}
    if post: lk["en"] = "en/" + PODSTR["saveti"]["en"]["slug"] + "/"  # tekst nema prevod, dugme vodi na engleske Savete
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
    ld = schema(L, k, B) if not D else "" if pod else json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title, "description": desc, "inLanguage": L["lang"], "dateModified": DATE, "isPartOf": {"@id": B + "#website"}, "publisher": {"@id": B + "#ambulanta"}, "breadcrumb": {"@id": url + "#putanja"}},
        stranice.crumb_ld(url, [(L["home"], B + ("en/" if k == "en" else "")), (D[k]["name"], url)])]}, ensure_ascii=False)
    u = lambda s, h="": f'href="{root}{"en/" if k == "en" else ""}{PODSTR[s][k]["slug"]}/{IDX}{h}"' + (CUR if pod and s == D["id"] else "")
    name = lambda s: SERV[s][i]
    css = re.sub(r"\bASSETS\b", a, (SRC / "style.css").read_text())
    tel = TELT[k]
    sub = lambda key, slugs: "".join(f'<li><a {u(s)}>{name(s)}</a></li>' for s in slugs)
    drop = lambda slug, t, slugs: (f'<li><a {u(slug)}>{t}</a><button type="button" aria-expanded="false" aria-label="{L["sub"]}: {t}"></button><ul>{sub(t, slugs)}</ul></li>')
    half = lambda t, p, im, g: (f'<div class="half">{im}<h3>{t}</h3><p>{p}</p><ul>' + "".join(
        f'<li><a {u(s[0])}>{s[i]}' + (f'<span>{s[3] if k=="sr" else ("from " if s[3].startswith("od") else "") + f"{s[4]:,} RSD"}</span>' if s[3] else "") + "</a></li>" for s in g) + "</ul></div>")
    hero = pod and D[k].get("hero")
    ogi, ogalt = (f"usluge/og-{hero}.jpg", stranice.ALT[hero][i - 1]) if hero else ("og.jpg", L["hero_alt"])
    alts = "" if post else f'''<link rel="alternate" hreflang="sr-RS" href="{B}{lk["sr"]}">
<link rel="alternate" hreflang="en" href="{B}{lk["en"]}">
<link rel="alternate" hreflang="x-default" href="{B}{lk["sr"]}">
'''
    head = f'''<!DOCTYPE html>
<html lang="{L["lang"]}">
<head>
<meta charset="utf-8">
<title>{title}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{e(desc)}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
<link rel="canonical" href="{url}">
{alts}<link rel="alternate" type="text/markdown" href="{B}llms.txt" title="llms.txt">
<meta name="theme-color" content="#2b3264">
<meta name="format-detection" content="telephone=no">
<meta name="google-site-verification" content="O4I8d0T19sATdaxuiCnF0kz3GAsDggsNEHRmAQmNbak">
<meta property="og:type" content="{"article" if post else "website"}">
<meta property="og:site_name" content="Fiziolife">
<meta property="og:locale" content="{L["og_locale"]}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{B}assets/img/{ogi}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(ogalt)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{a}/img/emblem.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{a}/img/apple-touch-icon.png">
<link rel="preload" href="{a}/fonts/sofia-sans.woff2" as="font" type="font/woff2" crossorigin>
<style>{css}</style>
<script type="application/ld+json">[LD]</script>
<script src="{a}/main.js" defer></script>
</head>'''
    film = f'''<section class="band vid" id="video" aria-labelledby="h-vid">
<div><h2 id="h-vid">{L["vid_h"]}</h2><p class="lead">{L["vid_p"]}</p>
<details><summary>{L["vid_tr"]}</summary><p>{L["vid_text"]}</p></details></div>
<div><button class="play" id="play" type="button" aria-label="{L["vid_play"]}" data-title="{e(L["vid_h"])}" data-src="{a}/fiziolife-video.mp4"{f' data-track="{a}/fiziolife-video.en.vtt"' if k == "en" else ""}>{img(a, "video-cover", 1100, 619, "", "(max-width:1240px) 92vw, 1240px", (640, 1100, 1800))}</button></div>
</section>
'''
    reviews = f'''<p class="lead">{L["rv_p"]} {L["rv_note"]}</p>
<ul class="rv">{"".join(f"<li>{STARS.replace('TXT', L['rv_star'])}<blockquote>{q}</blockquote><p><b>{n}</b>, {w}</p></li>" for q, n, w in L["rv"])}</ul>
<p class="links"><a href="{MAPS}" rel="noopener">{L["rv_g"]}</a>{"" if D else f'<a {u("iskustvo-korisnika")}>{L["rv_all"]}</a>'}</p>'''
    dia = ""
    posts = lambda D: blog.Post(L=L, a=a, D=D, P=BLOG, root=root, idx=IDX, u=u, icon=icon, home=homeurl, tel=TEL, call=L["call"], date=DATE, day=L["upd_day"])
    if post:
        P = posts(D)
        main = P.main()
        ld = json.dumps({"@context": "https://schema.org", "@graph": P.schema(url, DATE)}, ensure_ascii=False).replace("</", "<\\/")
    elif pod:
        P = stranice.Page(L=L, k=k, a=a, u=u, icon=icon, D=D, P=PODSTR, film=film, reviews=reviews, blog=posts(next(iter(BLOG.values()))).cards(BLOG) if k == "sr" else "")
        main = P.main(homeurl, TEL, L["call"], L["route"])
        g = P.schema(url, DATE)
        if D["id"] == "video": g.append(video_ld(L, url))
        if D["id"] == "saveti" and k == "sr": g[0]["hasPart"] = [{"@type": "BlogPosting", "@id": f"{B}{s}/#tekst", "headline": x["sr"]["h1"], "url": f"{B}{s}/"} for s, x in BLOG.items()]
        ld = json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False).replace("</", "<\\/")
    elif D:
        main = legal_main(D[k], L, k, f'<a href="{legal(PRIVACY)}">{PRIVACY[k]["name"]}</a>', stranice.crumb_nav(k, homeurl, L["home"], [(D[k]["name"], None)]))
    else:
        main = f'''<section class="hero" aria-labelledby="h1">
<div class="pic"><picture><source media="(max-width:600px)" srcset="{a}/img/hero-m-640.webp 640w, {a}/img/hero-m-900.webp 900w" sizes="440px" width="640" height="865">
<img src="{a}/img/hero-1920.webp" srcset="{a}/img/hero-1280.webp 1280w, {a}/img/hero-1920.webp 1920w, {a}/img/hero-2560.webp 2560w" sizes="(max-width:1400px) 130vw, 110vw" width="1920" height="725" alt="{e(L["hero_alt"])}" fetchpriority="high"></picture>
<h1 id="h1">{L["h1"]}</h1></div>
<div class="under"><p id="lead">{L["lead"]}</p><div class="cta"><a class="btn go" href="{TEL}">{icon("tel")}{L["call"]}</a><a class="btn" href="#kontakt">{icon("pin")}{L["route"]}</a></div></div>
</section>

<section class="band pain" id="tegobe" aria-labelledby="h-pain">
<div class="intro"><h2 id="h-pain">{L["pain_h"]}</h2><p class="lead">{L["pain_p"]}</p></div>
<div class="map">{figure()}<ul>{"".join(f'<li><h3>{t}</h3><p>{d}</p><div class="links">' + "".join(f'<a {u(s)}>{name(s)}</a>' for s in ss) + "</div></li>" for t, d, ss in L["pain"])}</ul></div>
</section>

<section class="band" id="terapije" aria-labelledby="h-th">
<div class="intro"><h2 id="h-th">{L["th_h"]}</h2><p class="lead">{L["th_p"]}</p></div>
<div class="halves">{half(L["m1"], L["man_p"], img(a, "masaza", 900, 782, L["man_alt"], "(max-width:900px) 92vw, 540px"), MANUAL)}{half(L["m2"], L["phy_p"], img(a, "tecar", 900, 406, L["phy_alt"], "(max-width:900px) 92vw, 540px"), PHYSICAL)}{scurve()}</div>
<p class="note">{L["price_note"]} <a {u("cenovnik")}>{L["price_link"]}</a>. {L["langnote"]}</p>
</section>

<section class="band about" id="o-nama" aria-labelledby="h-ab">
{img(a, "aleksandar", 900, 1125, L["ab_alt"], "(max-width:900px) 460px, 480px")}
<div><h2 id="h-ab">{L["ab_h"]}</h2><p class="role">{L["ab_role"]}</p>{"".join(f"<p>{p}</p>" for p in L["ab_p"])}<blockquote>{L["quote"]}</blockquote></div>
<div class="certw"><h3>{L["cert_h"]}</h3><ul class="certs">{"".join(f'<li><button type="button" data-full="{a}/img/{c[0]}-1100.webp" data-title="{e(c[2+i])}"><img src="{a}/img/{c[0]}-320.webp" width="{c[1]}" height="{c[2]}" alt="" loading="lazy" decoding="async">{c[2+i]}</button></li>' for c in CERTS)}</ul></div>
<div class="mate"><div><h2>{L["co_h"]}</h2><p class="role">{L["co_role"]}</p></div>{img(a, "kolega", 900, 600, L["co_alt"], "(max-width:900px) 92vw, 720px", (480, 900, 1400))}</div>
</section>

<section class="band kiro" id="kiropraktika" aria-labelledby="h-ki">
<div class="kgrid"><div><h2 id="h-ki">{L["ki_h"]}</h2><p class="lead">{L["ki_p"]}</p></div>{img(a, "manuelna", 800, 911, L["ki_alt"], "(max-width:900px) 92vw, 480px", (480, 800))}</div>
<ul class="cols">{"".join(f"<li>{icon(c)}<h3>{t}</h3><p>{d}</p></li>" for c, (t, d) in zip(("disc", "joint", "atlas"), L["ki"]))}</ul></section>

<section class="band" id="prvi-dolazak" aria-labelledby="h-st"><h2 id="h-st">{L["st_h"]}</h2>
<ol class="cols four">{"".join(f"<li>{icon(c)}<h3>{t}</h3><p>{d}</p></li>" for c, (t, d) in zip(("talk", "look", "plan", "clock"), L["st"]))}</ol>
<div class="safe">{icon("safe")}<h3>{L["safe_h"]}</h3><p>{L["safe_p"]}</p></div></section>

{film}
<section class="band" id="oprema" aria-labelledby="h-eq"><h2 id="h-eq">{L["eq_h"]}</h2><p class="lead">{L["eq_p"]}</p>
<ul class="eq">{"".join(f'<li><figure>{img(a, n, w, h, c, "(max-width:600px) 92vw, 1240px" if n == "prostor" else "(max-width:600px) 92vw, 620px")}<figcaption>{c}</figcaption></figure></li>' for n, w, h, c in L["eq"])}</ul></section>

<section class="band faq" id="faq" aria-labelledby="h-faq"><div><h2 id="h-faq">{L["faq_h"]}</h2><p class="lead">{L["faq_p"]}</p></div>
<div>{"".join(f"<details{' open' if n == 0 else ''}><summary><h3>{q}</h3></summary><p>{x}</p></details>" for n, (q, x) in enumerate(L["faq"]))}</div></section>

<section class="band rev" id="iskustva" aria-labelledby="h-rv"><h2 id="h-rv">{L["rv_h"]}</h2>{reviews}</section>

<section class="band" id="ugao" aria-labelledby="h-ug"><div class="intro"><h2 id="h-ug">{L["ug_h"]}</h2><p class="lead">{L["ug_p"]}</p></div>
<ul class="ugao">{"".join(f'<li>{img(a, "ugao-" + n, 640, 640, t, "(max-width:900px) 46vw, 296px", (320, 640))}</li>' for n, t in L["ug"])}</ul></section>
'''
        dia = f'''<dialog id="cert" aria-label="{L["cert_h"]}"><img alt=""><button class="btn go" type="button">{L["close"]}</button></dialog>
'''
    loc = ""
    if pod or not D:
        loc = f'''

<section class="band loc" id="kontakt" aria-labelledby="h-loc">
<div><h2 id="h-loc">{L["loc_h"]}</h2><p class="lead">{L["loc_p"]}</p>
<dl class="info"><div>{icon("pin")}<dt>{L["addr"]}</dt><dd><address>Bulevar Nemanjića 85a<br>TPC Zona II, lokal 10<br>18000 Niš</address></dd></div>
<div>{icon("clock")}<dt>{L["hours"]}</dt><dd><table>{"".join(f'<tr><th scope="row">{d}</th><td>{h}</td></tr>' for d, h in L["hrs"])}</table></dd></div>
<div>{icon("tel")}<dt>{L["tel"]}</dt><dd><a href="{TEL}">{tel}</a></dd></div><div>{icon("mail")}<dt>{L["mail"]}</dt><dd><a href="mailto:{MAIL}">{MAIL}</a></dd></div></dl>
<div class="cta"><a class="btn go" href="{TEL}">{icon("tel")}{L["call"]}</a><a class="btn" href="{MAPS}" rel="noopener">{icon("pin")}{L["map"]}</a></div></div>
<div class="photos">{img(a, "izlog", 900, 500, L["izlog_alt"], "(max-width:900px) 92vw, 590px")}{img(a, "ulaz", 900, 678, L["ulaz_alt"], "(max-width:900px) 92vw, 590px")}</div>
<div class="ins"><div><h3>{L["ins_h"]}</h3><p>{L["ins_p"]}</p></div><ul>{"".join(f'<li><img src="{a}/img/{f}" width="{w}" height="{h}" alt="{n}" loading="lazy" decoding="async"></li>' for f, w, h, n in INS)}</ul></div>
</section>
'''
    body = f'''
<body>
<div class="prog" aria-hidden="true"></div>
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
{loc}<footer><img class="brand" src="{a}/img/logo-light.svg" width="236" height="70" alt="Fiziolife, život, alternativa uvek i zauvek" loading="lazy"><div class="fg">
<div><p>{L["f_about"]}</p><p><a href="{TEL}">{tel}</a><br><a href="mailto:{MAIL}">{MAIL}</a></p><p class="links"><a href="{FB}" rel="noopener">Facebook</a><a href="{IG}" rel="noopener">Instagram</a><a href="{MAPS}" rel="noopener">Google</a></p></div>
<nav aria-labelledby="f1"><h2 id="f1">{L["m1"]}</h2><ul>{sub("", MENU_MANUAL)}</ul></nav>
<nav aria-labelledby="f2"><h2 id="f2">{L["m2"]}</h2><ul>{sub("", MENU_PHYSICAL)}</ul></nav>
<div><h2>{L["f_info"]}</h2><ul><li><a {u("cenovnik")}>{L["price"]}</a></li><li><a {u("video")}>{L["video"]}</a></li><li><a {u("iskustvo-korisnika")}>{L["exp"]}</a></li><li><a {u("saveti")}>{L["f_tips"]}</a></li><li><a {u("kontakt")}>{L["contact"]}</a></li><li><a href="{other}" hreflang="{L["sw_lang"]}" lang="{L["sw_lang"]}">{L["switch_label"]}</a></li><li><a href="{legal(PRIVACY)}">{PRIVACY[k]["name"]}</a></li><li><a href="{legal(TERMS)}">{TERMS[k]["name"]}</a></li></ul></div>
</div>
<div class="end"><p class="upd">{L["upd_by"]}, <time datetime="{DATE}">{L["upd_day"]}</time></p><p>{L["f_legal"]}: Aleksandar Jovanović PR Ambulanta za rehabilitaciju Fiziolife Niš, MB 66947157, PIB 113608474.</p><p>{L["disc"]}</p><p>© 2018–2026 Fiziolife. {L["rights"]}</p></div>
</footer>
<a class="fab" href="{TEL}" aria-label="{L["call"]}">{PHONE}</a>
{dia}</body>
</html>
'''
    return head.replace("[LD]", ld, 1) + body, css

def llms():
    line = lambda s: f"- [{s[1]}]({B}{s[0]}/) / [{s[2]}]({B}en/{PODSTR[s[0]]['en']['slug']}/): {PODSTR[s[0]]['en']['lead']}" + (f" Cena / Price: {s[3].replace('od ', 'from ').replace(' din.', ' RSD')}" if s[3] else "")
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
{chr(10).join(f"- [{d['sr']['name']}]({B}{d['sr']['slug']}/) / [{d['en']['name']}]({B}en/{d['en']['slug']}/)" for x, d in PODSTR.items() if x not in SERV)}
- [{PRIVACY["sr"]["name"]}]({B}{PRIVACY["sr"]["slug"]}/) / [{PRIVACY["en"]["name"]}]({B}en/{PRIVACY["en"]["slug"]}/)
- [{TERMS["sr"]["name"]}]({B}{TERMS["sr"]["slug"]}/) / [{TERMS["en"]["name"]}]({B}en/{TERMS["en"]["slug"]}/)

## Saveti (srpski) / Articles (Serbian only)

{chr(10).join(f"- [{x['sr']['h1']}]({B}{s}/): {x['sr']['desc']}" for s, x in BLOG.items())}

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
PAGES = [(L, k, D) for D in (None, *PODSTR.values(), *BLOG.values(), PRIVACY, TERMS) for L, k in ((SR, "sr"), (EN, "en")) if not D or k in D]
URLS = {}
for L, k, D in PAGES:
    slug = ("en/" if k == "en" else "") + (D[k]["slug"] + "/" if D else "")
    URLS.setdefault(id(D), {})[k] = B + slug
    f = slug + "index.html"
    t, css = page(L, k, D)
    if PREVIEW:
        t = t.replace("</title>", '</title>\n<meta name="claude:search" content="Homepage of a rehabilitation and chiropractic clinic, in Serbian and English. Visitors read about therapies, prices, the therapist, first visits and frequent questions, watch a short film and find the phone number and address. White and minimal, with thin grey lines a navy footer and indigo and green accents.">', 1)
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
    alt = "" if "en" not in u else "".join(f'<xhtml:link rel="alternate" hreflang="{h}" href="{x}"/>' for h, x in (("sr-RS", u["sr"]), ("en", u["en"]), ("x-default", u["sr"])))
    sm += "".join(f"<url><loc>{x}</loc><lastmod>{DATE}</lastmod>{alt}</url>\n" for x in u.values())
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + sm + "</urlset>\n")
csp = f"default-src 'none'; script-src 'self'; style-src {' '.join(sorted(set(hashes)))}; img-src 'self' data:; font-src 'self'; media-src 'self'; frame-src https://www.youtube-nocookie.com https://www.google.com; connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; upgrade-insecure-requests"
(OUT / ".htaccess").write_text(f"""# Fiziolife, statičan sajt (LiteSpeed / Apache). Zamenjuje WordPress .htaccess, ne ide uz njega.
Options -Indexes
DirectoryIndex index.html
# Jedna adresa: https i bez www
<IfModule mod_rewrite.c>
RewriteEngine On
RewriteCond %{{HTTPS}} !=on
RewriteCond %{{HTTP:X-Forwarded-Proto}} !=https
RewriteCond %{{REQUEST_URI}} !^/\\.well-known/
RewriteRule ^ https://fiziolife.com%{{REQUEST_URI}} [R=301,L]
RewriteCond %{{HTTP_HOST}} ^www\\. [NC]
RewriteRule ^ https://fiziolife.com%{{REQUEST_URI}} [R=301,L]
</IfModule>
# Stare adrese vode na najbližu stranicu
RedirectMatch 301 "^/index\\.php$" "/"
RedirectMatch 301 "^/sitemap_index\\.xml$" "/sitemap.xml"
RedirectMatch 301 "^/elektro-akupuntura(/.*)?$" "/elektro-akupunktura/"
RedirectMatch 301 "^/laserska-terapija(/.*)?$" "/lasero-terapija/"
RedirectMatch 301 "^/category/zeludac(/.*)?$" "/namestanje-zeluca-hijatalna-hernija/"
RedirectMatch 301 "^/category(/.*)?$" "/saveti/"
RedirectMatch 301 "^/author(/.*)?$" "/"
RedirectMatch 301 "^/tehnike-lecenja(/.*)?$" "/"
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
