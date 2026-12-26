"""Podstranice: čita src/usluge/*.md i pravi njihov sadržaj i schemu.

Fajl: <adresa>.sr.md i <adresa>.en.md .
Zaglavlje: title, desc, h1, lead, a po potrebi slug (engleska adresa), name, hero (ključ fotografije), facts.
Odeljak: "## Naslov | raspored | fotografija". Rasporedi su funkcije u LAYOUT na dnu."""
import html, json, pathlib, re
from content import B, MANUAL, PHYSICAL, MENU_MANUAL, MENU_PHYSICAL
from slike import ALT
DIR = pathlib.Path(__file__).resolve().parent / "usluge"
SL = json.loads((DIR / "slike.json").read_text())
SERV = {s[0]: s for s in MANUAL + PHYSICAL}
HUBS = {"manuelna-terapija": MENU_MANUAL, "fizikalna-terapija": MENU_PHYSICAL}
e = html.escape
t = lambda x: html.escape(x, quote=False)

UI = {
    "sr": dict(crumbs="Putanja", facts="Ukratko", who="Ko radi sa vama", who_p="Ambulantu vodi Aleksandar Jovanović, viši fizioterapeut sa 20 godina iskustva. Usavršavao se u spinalnoj manipulaciji, medicinskoj akupunkturi i visceralnoj osteopatiji.",
               who_a="Upoznajte Aleksandra", rel="Može i u kombinaciji", rel_p="Terapije koje se često uklapaju u isti plan. Šta je pravi izbor za vas, zna se posle procene.", cur="din.", read="Pročitajte tekst",
               yt="Pusti snimak", ytn="Snimak", map="Prikaži mapu", mapn="Mapa se učitava sa Google-a tek kada kliknete.", mapt="Google mapa: Fiziolife, Bulevar Nemanjića 85a, Niš", all="Ceo cenovnik"),
    "en": dict(crumbs="Breadcrumb", facts="In short", who="Who you will work with", who_p="The clinic is led by Aleksandar Jovanović, a senior physiotherapist with 20 years of experience and further training in spinal manipulation, medical acupuncture and visceral osteopathy.",
               who_a="Meet Aleksandar", rel="Often combined with", rel_p="Therapies that often fit into the same plan. We can tell what is right for you after an assessment.", cur="RSD", read="Read the article",
               yt="Play video", ytn="Video", map="Show map", mapn="The map loads from Google only when you click.", mapt="Google map: Fiziolife, Bulevar Nemanjića 85a, Niš", all="Full price list"),
}
REL = {
    "manuelna-tehnika": ["dekompresija-kicme", "masaza", "kinezi-terapija"], "kinesio-taping": ["kinezi-terapija", "manuelna-tehnika", "ultrazvucna-terapija"],
    "reiki-tretman-antistres": ["masaza", "limfna-drenaza", "halo-terapija-slana-soba"], "elektro-akupunktura": ["elektro-terapija", "manuelna-tehnika", "masaza"],
    "kinezi-terapija": ["manuelna-tehnika", "kinesio-taping", "elektro-terapija"], "masaza": ["limfna-drenaza", "manuelna-tehnika", "reiki-tretman-antistres"],
    "limfna-drenaza": ["masaza", "kinesio-taping", "tecar-terapija"], "namestanje-zeluca-hijatalna-hernija": ["manuelna-tehnika", "masaza", "reiki-tretman-antistres"],
    "shockwave-terapija": ["lasero-terapija", "magnetna-terapija", "kinezi-terapija"], "elektro-terapija": ["elektro-akupunktura", "ultrazvucna-terapija", "kinezi-terapija"],
    "ultrazvucna-terapija": ["lasero-terapija", "elektro-terapija", "kinezi-terapija"], "lasero-terapija": ["ultrazvucna-terapija", "shockwave-terapija", "magnetna-terapija"],
    "magnetna-terapija": ["lasero-terapija", "ultrazvucna-terapija", "kinezi-terapija"], "termo-terapija": ["masaza", "elektro-terapija", "kinezi-terapija"],
    "dekompresija-kicme": ["manuelna-tehnika", "kinezi-terapija", "elektro-terapija"], "tecar-terapija": ["shockwave-terapija", "lasero-terapija", "kinezi-terapija"],
    "halo-terapija-slana-soba": ["masaza", "reiki-tretman-antistres", "limfna-drenaza"],
}
# Prvo pominjanje terapije u tekstu postaje veza ka njenoj stranici
LINKS = {
    "sr": [("shockwave-terapija", r"[Ss]hockwave terapij\w+"), ("lasero-terapija", r"[Ll]asero ?terapij\w+"), ("magnetna-terapija", r"[Mm]agneto ?terapij\w+|[Mm]agnetn\w+ terapij\w+"),
           ("kinezi-terapija", r"[Kk]inezi ?terapij\w+"), ("ultrazvucna-terapija", r"[Uu]ltrazvučn\w+ terapij\w+"), ("elektro-akupunktura", r"[Ee]lektro ?akupunktur\w+"),
           ("elektro-terapija", r"[Ee]lektro ?terapij\w+"), ("termo-terapija", r"[Tt]ermo ?terapij\w+"), ("limfna-drenaza", r"[Ll]imfn\w+ drenaž\w+"), ("tecar-terapija", r"TECAR(?: terapij\w+)?"),
           ("kinesio-taping", r"[Kk]inesio taping\w*"), ("dekompresija-kicme", r"[Dd]ekompresij\w+ kičme"), ("manuelna-tehnika", r"[Kk]iropraktik\w+|[Mm]anueln\w+ tehni[kc]\w+"), ("masaza", r"\b[Mm]asaž\w+")],
    "en": [("shockwave-terapija", r"[Ss]hockwave therapy"), ("lasero-terapija", r"[Ll]aser therapy"), ("magnetna-terapija", r"[Mm]agnetic therapy"), ("kinezi-terapija", r"[Ee]xercise therapy"),
           ("ultrazvucna-terapija", r"[Uu]ltrasound therapy"), ("elektro-akupunktura", r"[Ee]lectroacupuncture"), ("elektro-terapija", r"[Ee]lectrotherapy"), ("termo-terapija", r"[Tt]hermotherapy"),
           ("limfna-drenaza", r"[Ll]ymphatic drainage"), ("tecar-terapija", r"TECAR(?: therapy)?"), ("kinesio-taping", r"[Kk]inesio taping"), ("dekompresija-kicme", r"[Ss]pinal decompression"),
           ("manuelna-tehnika", r"[Cc]hiropractic(?! care)"), ("masaza", r"\b[Mm]assage")],
}
MAPA = "https://www.google.com/maps?cid=11575489302139328769&output=embed"

def load():
    """{srpska adresa: {"sr": {...}, "en": {...}}}, redom kao u meniju pa ostalo."""
    out = {}
    for f in DIR.glob("*.sr.md"):
        key = f.name[:-6]
        slug = key.replace("__", "/")
        out[slug] = {"id": slug, **{k: parse(DIR / f"{key}.{k}.md", slug, k) for k in ("sr", "en")}}
        a, b = ([(y, bool(i)) for _, y, i, _ in out[slug][k]["body"]] for k in ("sr", "en"))
        if ("faq", False) not in b:  # pitanja dodata samo na srpskom, engleski se prevodi na kraju
            a = [x for x in a if x != ("faq", False)]
        assert a == b, f"{slug}: srpska i engleska verzija nemaju isti raspored"
    order = ["manuelna-terapija", *MENU_MANUAL, "fizikalna-terapija", *MENU_PHYSICAL]
    return {s: out[s] for s in order + sorted(set(out) - set(order))}

def parse(path, slug, k):
    head, *parts = re.split(r"^## ", path.read_text(), flags=re.M)
    d = dict(x.split(": ", 1) for x in head.strip().splitlines())
    d.setdefault("slug", slug)
    if "name" not in d:
        d["name"] = SERV[slug][1 if k == "sr" else 2] if slug in SERV else {"manuelna-terapija": ("Manuelna terapija", "Manual therapy"), "fizikalna-terapija": ("Fizikalna terapija", "Physical therapy")}[slug][k == "en"]
    d["facts"] = [f.split(" | ") for f in d["facts"].split(" ;; ")] if "facts" in d else []
    d["body"] = []
    for p in parts:
        h, _, body = p.partition("\n")
        h, lay, arg = (h.split(" | ") + ["", ""])[:3]
        d["body"].append((h.strip(), lay.strip(), arg.strip(), body.strip()))
    return d

def subs(body):
    """[(naslov ###, tekst)]"""
    return [(x.partition("\n")[0].strip(), x.partition("\n")[2].strip()) for x in re.split(r"^### ", body, flags=re.M)[1:]]

def faq(d):
    return [q for _, lay, _, b in d["body"] if lay == "faq" for q in subs(b)]

def crumb_nav(k, home, home_name, items):
    """Putanja iznad naslova; items = [(naziv, href atribut ili None za trenutnu stranicu)]"""
    li = "".join(f"<li><a {h}>{n}</a></li>" if h else f'<li aria-current="page">{n}</li>' for n, h in items)
    return f'<nav class="cr" aria-label="{UI[k]["crumbs"]}"><ol><li><a href="{home}">{home_name}</a></li>{li}</ol></nav>'

def crumb_ld(url, items):
    """BreadcrumbList; items = [(naziv, puna adresa)] od naslovne do trenutne stranice"""
    return {"@type": "BreadcrumbList", "@id": url + "#putanja", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": x} for i, (n, x) in enumerate(items, 1)]}

class Page:
    """c: L, k, a (put do assets), u(slug) → href, name(slug), idx, film, reviews, icon, D, P (sve stranice)"""
    def __init__(self, **c):
        self.__dict__.update(c)
        self.d, self.T, self.n, self.linked = self.D[self.k], UI[self.k], 0, {self.D["id"]}

    def pic(self, key, sizes, lazy=True):
        ws, w, h = SL[key]
        s = f"{self.a}/img/usluge/{key}"
        ss = ", ".join(f"{s}-{x}.webp {x}w" for x in ws)
        ex = 'loading="lazy" decoding="async"' if lazy else 'fetchpriority="high"'
        return f'<img src="{s}-{ws[min(1, len(ws) - 1)]}.webp" srcset="{ss}" sizes="{sizes}" width="{w}" height="{h}" alt="{e(ALT[key][self.k == "en"])}" {ex}>'

    def link(self, x):
        for slug, rx in LINKS[self.k]:
            if slug in self.linked: continue
            # ne dirati tekst koji je već u vezi
            bits = re.split(r"(<a .*?</a>)", x)
            for i in range(0, len(bits), 2):
                bits[i], n = re.subn(rx, lambda m: f"<a {self.u(slug)}>{m[0]}</a>", bits[i], count=1)
                if n:
                    self.linked.add(slug)
                    break
            x = "".join(bits)
        return x

    def text(self, body, link=True):
        out, items = "", []
        def flush():
            nonlocal out, items
            if items: out += '<ul class="dots-l">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"
            items = []
        for b in filter(None, (x.strip() for x in body.split("\n"))):
            x = t(b[2:] if b.startswith("- ") else b)
            if link: x = self.link(x)
            if b.startswith("- "): items.append(x)
            else:
                flush()
                out += f"<p>{x}</p>"
        flush()
        return out

    def sec(self, cls, h, inner, before=""):
        self.n += 1
        return f'<section class="band {cls}" aria-labelledby="s{self.n}">{before}{inner.replace("[H]", f"""<h2 id="s{self.n}">{t(h)}</h2>""")}</section>\n'

    # --- rasporedi ---
    def split(self, h, arg, b):
        self.flip = not getattr(self, "flip", False)
        return self.sec("sp" + ("" if self.flip else " flip"), h, f'<div>[H]{self.text(b)}</div>{self.pic(arg, "(max-width:900px) 92vw, 600px")}')
    def txt(self, h, arg, b):
        return self.sec("tx", h, f"[H]<div>{self.text(b)}</div>")
    def list(self, h, arg, b):
        li = [x[2:] for x in b.splitlines() if x.startswith("- ")]
        pre, _, rest = ("\n" + b).partition("\n- ")
        rest = "\n".join(x for x in rest.splitlines()[1:] if not x.startswith("- "))
        im = self.pic(arg, "(max-width:900px) 92vw, 400px") if arg else ""
        return self.sec("ls" + (" im" if arg else ""), h, f'<div>[H]{self.text(pre)}{im}</div><div><ul>{"".join(f"<li>{t(x)}</li>" for x in li)}</ul>{self.text(rest)}</div>')
    def cards(self, h, arg, b):
        s = subs(b)
        intro = self.text(b.partition("### ")[0])
        return self.sec("cd", h, f'[H]{intro}<ul class="cols n{len(s)}">{"".join(f"<li><h3>{t(q)}</h3>{self.text(x)}</li>" for q, x in s)}</ul>')
    def steps(self, h, arg, b):
        im = self.pic(arg, "(max-width:900px) 92vw, 600px") if arg else ""
        return self.sec("stp" + (" im" if arg else ""), h, f'<div>[H]{im}</div><ol>{"".join(f"<li><h3>{t(q)}</h3>{self.text(x)}</li>" for q, x in subs(b))}</ol>')
    def warn(self, h, arg, b):
        return self.sec("wr", h, f'<div class="box">{self.icon("safe")}[H]<div>{self.text(b, False)}</div></div>')
    def wide(self, h, arg, b):
        return self.sec("wd", h, f"[H]<div>{self.text(b)}</div>", self.pic(arg, "100vw"))
    def price(self, h, arg, b):
        rows = "".join("<tr><th scope=\"row\">{}</th><td>{}</td></tr>".format(*map(t, x[2:].split(" | "))) for x in b.splitlines() if x.startswith("- "))
        rest = "\n".join(x for x in b.splitlines() if not x.startswith("- "))
        im = self.pic(arg, "(max-width:900px) 92vw, 600px") if arg else ""
        return self.sec("pr" + (" im" if arg else ""), h, f'<div>[H]{im}</div><div><table>{rows}</table>{self.text(rest)}<p class="links"><a {self.u("cenovnik")}>{self.T["all"]}</a></p></div>')
    def faq(self, h, arg, b):
        return self.sec("faq", h, f'<div id="pitanja">[H]</div><div>{"".join(f"<details{' open' if i == 0 else ''}><summary><h3>{t(q)}</h3></summary>{self.text(x, False)}</details>" for i, (q, x) in enumerate(subs(b)))}</div>')
    def services(self, h, arg, b):
        i = 1 if self.k == "sr" else 2
        out = ""
        for s in HUBS[arg or self.D["id"]]:
            p, v = SERV[s][3], SERV[s][4]
            pr = (p if self.k == "sr" else ("from " if p.startswith("od") else "") + f"{v:,} RSD") if p else ""
            out += f'<li><a {self.u(s)}>{self.pic(self.P[s][self.k]["hero"], "(max-width:600px) 34vw, 190px")}<div><h3>{SERV[s][i]}</h3><p>{t(self.P[s][self.k]["lead"])}</p>{f"<b>{pr}</b>" if pr else ""}</div></a></li>'
        return self.sec("sv", h, f"[H]<ul>{out}</ul>")
    def pricelist(self, h, arg, b):
        out = ""
        for q, x in subs(b):
            n, _, slug = q.partition(" | ")
            rows = ""
            for r in x.splitlines():
                if not r.startswith("- "): continue
                nm, pr, *s = r[2:].split(" | ")
                nm = f"<a {self.u(s[0])}>{t(nm)}</a>" if s else t(nm)
                rows += f'<div><dt>{nm}</dt><dd>{pr}<span> {self.T["cur"]}</span></dd></div>'
            n = f"<a {self.u(slug)}>{t(n)}</a>" if slug else t(n)
            out += f"<div><h3>{n}</h3><dl>{rows}</dl></div>"
        return self.sec("pl", h, f'[H]<div class="grp">{out}</div>')
    def stories(self, h, arg, b):
        out = ""
        for q, x in subs(b):
            q, who = q.split(" | ")
            out += f"<li><h3>{t(q)}</h3><blockquote>{self.text(x, False)}</blockquote><p><b>{t(who)}</b></p></li>"
        return self.sec("st", h, f"[H]<ul>{out}</ul>")
    def reviews_(self, h, arg, b):
        return self.sec("rev", h, "[H]" + self.reviews)
    def film_(self, h, arg, b):
        return self.film
    def videos(self, h, arg, b):
        ids = [x[2:] for x in b.splitlines() if x.startswith("- ")]
        p = self.text("\n".join(x for x in b.splitlines() if not x.startswith("- ")), False)
        li = "".join(f'<li><button type="button" class="frame" data-frame="https://www.youtube-nocookie.com/embed/{v}?autoplay=1" data-title="Fiziolife, {self.T["ytn"].lower()} {i}" aria-label="{self.T["yt"]} {i}"><span>{i}</span></button></li>' for i, v in enumerate(ids, 1))
        return self.sec("yt", h, f"[H]{p}<ul>{li}</ul>")
    def mapa(self, h, arg, b):
        return self.sec("mp", h, f'[H]<button type="button" class="frame" data-frame="{e(MAPA)}" data-title="{self.T["mapt"]}">{self.icon("pin")}<b>{self.T["map"]}</b><small>{self.T["mapn"]}</small></button>')
    def posts(self, h, arg, b):
        s = "namestanje-zeluca-hijatalna-hernija"
        d = self.P[s][self.k]
        return self.sec("sp po", h, f'<div>[H]<h3><a {self.u(s)}>{t(d["h1"])}</a></h3><p>{t(d["lead"])}</p><p class="links"><a {self.u(s)}>{self.T["read"]}<span class="vh">: {t(d["h1"])}</span></a></p></div>{self.pic(d["hero"], "(max-width:900px) 92vw, 600px")}') + (self.sec("rl bg", "Vodiči za kupovinu", f'<div class="intro">[H]<p class="lead">Suplementi i pomagala: šta je ispitano, kako se bira i kada novac vredi sačuvati.</p></div>{self.blog}') if self.blog else "")
    def questions(self, h, arg, b):
        li = "".join(f'<li><a {self.u(s, "#pitanja")}>{t(faq(self.P[s][self.k])[0][0])}</a></li>' for s in MENU_MANUAL + MENU_PHYSICAL if faq(self.P[s][self.k]))
        return self.sec("ls qs", h, f"<div>[H]</div><div><ul>{li}</ul></div>")

    def crumbs(self):
        """[(naziv, adresa)] od naslovne do ove stranice"""
        s = self.D["id"]
        up = next((h for h, g in HUBS.items() if s in g), None)
        return [(x, self.P[x][self.k]["name"]) for x in ([up] if up else []) + [s]]

    def main(self, home, tel, call, route):
        d, T = self.d, self.T
        cr = crumb_nav(self.k, home, self.L["home"], [(t(n), self.u(s) if s != self.D["id"] else None) for s, n in self.crumbs()])
        im = self.pic(d["hero"], "(max-width:900px) 100vw, 50vw", False) if "hero" in d else ""
        out = (f'<section class="sh{"" if im else " no"}"><div>{cr}<h1>{t(d["h1"])}</h1><p class="lead" id="lead">{t(d["lead"])}</p>'
               f'<div class="cta"><a class="btn go" href="{tel}">{self.icon("tel")}{call}</a><a class="btn" href="#kontakt">{self.icon("pin")}{route}</a></div></div>{im}</section>\n')
        if d["facts"]:
            out += f'<dl class="fx" aria-label="{T["facts"]}">' + "".join(f"<div><dt>{t(x)}</dt><dd>{t(y)}</dd></div>" for x, y in d["facts"]) + "</dl>\n"
        for h, lay, arg, b in d["body"]:
            out += LAYOUT[lay](self, h, arg, b)
        s = self.D["id"]
        if s in REL:
            i = 1 if self.k == "sr" else 2
            out += self.sec("rl", T["rel"], f'<div class="intro">[H]<p class="lead">{T["rel_p"]}</p></div><ul>' + "".join(
                f'<li><a {self.u(r)}>{self.pic(self.P[r][self.k]["hero"], "(max-width:600px) 92vw, 400px")}<h3>{SERV[r][i] if r in SERV else t(self.P[r][self.k]["name"])}</h3></a></li>' for r in REL[s]) + "</ul>")
        if s in REL or s in HUBS or s == "tehnike-lecenja":
            out += self.sec("wh", T["who"], f'{self.pic("aleksandar-kicma", "(max-width:900px) 92vw, 380px")}<div>[H]<p class="lead">{T["who_p"]}</p><p class="links"><a href="{home}#o-nama">{T["who_a"]}</a></p></div>')
        return out

    def schema(self, url, date):
        d, s, org = self.d, self.D["id"], {"@id": B + "#ambulanta"}
        full = lambda x: B + (self.P[x][self.k]["slug"] if self.k == "sr" else "en/" + self.P[x]["en"]["slug"]) + "/"
        qa = faq(d)
        plain = lambda x: re.sub(r"\s*\n+\s*", " ", re.sub(r"^- (.*?)[.;,]?$", r"\1;", x, flags=re.M)).strip().rstrip(";")
        kind = {"kontakt": "ContactPage", "iskustvo-korisnika": "CollectionPage", "saveti": "CollectionPage", "video": "CollectionPage"}.get(s, "WebPage")
        page = {"@type": [kind, "FAQPage"] if qa else kind, "@id": url + "#webpage", "url": url, "name": d["title"], "description": d["desc"], "inLanguage": self.L["lang"], "dateModified": date,
                "isPartOf": {"@id": B + "#website"}, "publisher": org, "author": {"@id": B + "#aleksandar-jovanovic"}, "breadcrumb": {"@id": url + "#putanja"}, "speakable": {"@type": "SpeakableSpecification", "cssSelector": ["h1", "#lead"]}}
        if qa: page["mainEntity"] = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in qa]
        g = [page,
             crumb_ld(url, [(self.L["home"], B + ("en/" if self.k == "en" else ""))] + [(n, full(x)) for x, n in self.crumbs()]),
             {"@type": ["MedicalBusiness", "Physiotherapy"], "@id": B + "#ambulanta", "name": "Fiziolife", "url": B, "telephone": "+381611500534", "image": B + "assets/img/og.jpg",
              "address": {"@type": "PostalAddress", "streetAddress": "Bulevar Nemanjića 85a, TPC Zona II, lokal 10", "addressLocality": "Niš", "postalCode": "18000", "addressCountry": "RS"}}]
        g.append({"@type": "Person", "@id": B + "#aleksandar-jovanovic", "name": "Aleksandar Jovanović", "jobTitle": self.L["ab_role"].split(",")[0], "url": B + ("en/" if self.k == "en" else "") + "#o-nama", "worksFor": org})
        if "hero" in d:
            ws, w, h = SL[d["hero"]]
            page["primaryImageOfPage"] = {"@type": "ImageObject", "url": f"{B}assets/img/usluge/{d['hero']}-{w}.webp", "width": w, "height": h}
        if s in REL:
            sv = {"@type": ["Service", "MedicalTherapy"], "@id": url + "#usluga", "name": d["name"], "description": d["lead"], "url": url, "provider": org, "areaServed": {"@type": "City", "name": "Niš"}, "image": page["primaryImageOfPage"]["url"]}
            if s in SERV and SERV[s][4]:
                frm = SERV[s][3].startswith("od")
                sv["offers"] = {"@type": "Offer", "url": url, "priceSpecification": {"@type": "UnitPriceSpecification", "priceCurrency": "RSD", ("minPrice" if frm else "price"): SERV[s][4]}}
            page["about"] = {"@id": sv["@id"]}
            g.append(sv)
        if s == "namestanje-zeluca-hijatalna-hernija":
            g.append({"@type": "Article", "@id": url + "#tekst", "headline": d["h1"], "description": d["desc"], "datePublished": "2019-03-05", "dateModified": date, "inLanguage": self.L["lang"],
                      "image": page["primaryImageOfPage"]["url"], "author": {"@id": B + "#aleksandar-jovanovic"}, "publisher": org, "mainEntityOfPage": {"@id": url + "#webpage"}})
        if s in HUBS or s == "tehnike-lecenja":
            page["hasPart"] = [{"@type": "WebPage", "name": self.P[x][self.k]["name"], "url": full(x)} for x in (HUBS[s] if s in HUBS else MENU_MANUAL + MENU_PHYSICAL)]
        for _, lay, _, b in d["body"]:
            if lay == "pricelist":
                g.append({"@type": "OfferCatalog", "@id": url + "#cene", "name": d["name"], "provider": org, "itemListElement": [
                    {"@type": "OfferCatalog", "name": q.split(" | ")[0], "itemListElement": [
                        {"@type": "Offer", "itemOffered": {"@type": "Service", "name": r[2:].split(" | ")[0]}, "priceCurrency": "RSD", "price": int(re.sub(r"\D", "", r.split(" | ")[1]))} for r in x.splitlines() if r.startswith("- ")]} for q, x in subs(b)]})
        return g

LAYOUT = {"split": Page.split, "text": Page.txt, "list": Page.list, "cards": Page.cards, "steps": Page.steps, "warn": Page.warn, "wide": Page.wide, "price": Page.price, "faq": Page.faq,
          "services": Page.services, "pricelist": Page.pricelist, "stories": Page.stories, "reviews": Page.reviews_, "film": Page.film_, "videos": Page.videos, "map": Page.mapa, "posts": Page.posts, "questions": Page.questions}
