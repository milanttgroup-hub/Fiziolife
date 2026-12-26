"""Blog (rubrika Saveti), samo na srpskom: čita src/blog/<adresa>.md i pravi članak, pitanja, izvore i schemu.

Zaglavlje: title, desc, name (putanja), h1, lead, cover (ključ fotografije iz slike.json), points (razdvojeno sa " ;; ").
Telo: ## i ### naslovi, liste, tabele, **podebljano**, [tekst](adresa-na-sajtu ili https://...).
"## Pitanja i odgovori" ide u poseban odeljak i FAQPage schemu, "## Izvori" u spisak izvora."""
import html, math, pathlib, re
from content import B
from slike import ALT
from stranice import SL
DIR = pathlib.Path(__file__).resolve().parent / "blog"
PUB = "2026-12-26"
# redosled na stranici Saveti
ORDER = ["prirodna-suplementacija-za-hrskavicu-i-kosti", "kolagen-za-zglobove", "glukozamin-i-hondroitin",
         "magnezijum-za-misice-i-grceve", "vitamin-d3-i-k2-za-kosti", "kako-izabrati-anatomski-jastuk"]
REL = {
    ORDER[0]: [ORDER[1], ORDER[2], ORDER[4]], ORDER[1]: [ORDER[2], ORDER[0], ORDER[4]], ORDER[2]: [ORDER[1], ORDER[0], ORDER[3]],
    ORDER[3]: [ORDER[4], ORDER[0], ORDER[5]], ORDER[4]: [ORDER[3], ORDER[0], ORDER[1]], ORDER[5]: [ORDER[3], ORDER[0], ORDER[1]],
}
LINK = r"\[([^\]]+)\]\(([^)]+)\)"
t = lambda x: html.escape(x, quote=False)
plain = lambda x: re.sub(r"\s+", " ", re.sub(LINK, r"\1", x).replace("**", "")).strip()

def parse(slug):
    head, *parts = re.split(r"^## ", (DIR / f"{slug}.md").read_text(), flags=re.M)
    d = dict(x.split(": ", 1) for x in head.strip().splitlines())
    d["slug"], d["hero"], d["points"] = slug, d["cover"], d["points"].split(" ;; ")
    secs = [(h.strip(), b.strip()) for h, _, b in (p.partition("\n") for p in parts)]
    *d["body"], (fh, fq), (sh, src) = secs
    assert (fh, sh) == ("Pitanja i odgovori", "Izvori"), slug
    d["faq"] = [(q.strip(), a.strip()) for q, _, a in (x.partition("\n") for x in re.split(r"^### ", fq, flags=re.M)[1:])]
    d["src"] = re.findall(LINK, src)
    text = " ".join([d["lead"], *d["points"]] + [h + " " + b for h, b in d["body"]] + [q + " " + a for q, a in d["faq"]])
    d["words"] = len(re.findall(r"\w+", plain(text)))
    d["min"] = math.ceil(d["words"] / 200)
    return d

def load():
    return {s: {"id": s, "blog": True, "sr": parse(s)} for s in ORDER}

class Post:
    """L, a (put do assets), D, P (svi tekstovi), root, idx, u(slug) → href podstranice, icon, home, tel, call, day"""
    def __init__(self, **c):
        self.__dict__.update(c)
        self.d = self.D["sr"]

    def href(self, s):
        if s.startswith("https://"): return f'href="{html.escape(s)}" rel="noopener"'
        return f'href="{self.root}{s}/{self.idx}"' if s in self.P else self.u(s)

    def inl(self, x):
        x = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t(x))
        return re.sub(LINK, lambda m: f"<a {self.href(m[2])}>{m[1]}</a>", x)

    def md(self, body):
        out = ""
        for b in re.split(r"\n\s*\n", body):
            b = b.strip()
            if b.startswith("### "):
                h, _, b = b.partition("\n")
                out += f"<h3>{t(h[4:])}</h3>"
                if not b.strip(): continue
            if b.startswith("|"):
                hd, _, *rows = [[self.inl(c.strip()) for c in r.strip().strip("|").split("|")] if i != 1 else None for i, r in enumerate(b.splitlines())]
                out += '<div class="tb" tabindex="0" role="region" aria-label="Tabela"><table><thead><tr>' + "".join(f'<th scope="col">{c}</th>' if c else "<td></td>" for c in hd) + "</tr></thead><tbody>"
                out += "".join(f'<tr><th scope="row">{r[0]}</th>' + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>" for r in rows) + "</tbody></table></div>"
            elif b.startswith("- "):
                out += '<ul class="dots-l">' + "".join(f"<li>{self.inl(x[2:])}</li>" for x in b.splitlines()) + "</ul>"
            else:
                out += f"<p>{self.inl(b)}</p>"
        return out

    def pic(self, key, sizes, lazy=True):
        ws, w, h = SL[key]
        s = f"{self.a}/img/usluge/{key}"
        ex = 'loading="lazy" decoding="async"' if lazy else 'fetchpriority="high"'
        return f'<img src="{s}-{ws[1]}.webp" srcset="{", ".join(f"{s}-{x}.webp {x}w" for x in ws)}" sizes="{sizes}" width="{w}" height="{h}" alt="{html.escape(ALT[key][0])}" {ex}>'

    def cards(self, slugs):
        return "<ul>" + "".join(f'<li><a {self.href(s)}>{self.pic(self.P[s]["sr"]["hero"], "(max-width:600px) 92vw, 400px")}<h3>{t(self.P[s]["sr"]["h1"])}</h3></a></li>' for s in slugs) + "</ul>"

    def main(self):
        d = self.d
        toc = "".join(f'<li><a href="#d{i}">{t(h)}</a></li>' for i, (h, _) in enumerate(d["body"], 1)) + '<li><a href="#pitanja">Pitanja i odgovori</a></li>'
        return f'''<article>
<header class="sh bl"><div><nav class="cr" aria-label="Putanja"><ol><li><a href="{self.home}">{self.L["home"]}</a></li><li><a {self.u("saveti")}>Saveti</a></li><li aria-current="page">{t(d["name"])}</li></ol></nav>
<h1>{t(d["h1"])}</h1><p class="lead" id="lead">{t(d["lead"])}</p><p class="meta"><time datetime="{self.date}">{self.day}</time><span>{d["min"]} min čitanja</span></p></div>{self.pic(d["hero"], "(max-width:900px) 100vw, 50vw", False)}</header>
<div class="art band"><nav class="toc" aria-labelledby="toc"><h2 id="toc">U ovom tekstu</h2><ol>{toc}</ol></nav>
<div class="prose"><aside class="kp" aria-labelledby="kp"><h2 id="kp">Ukratko</h2><ul class="dots-l">{"".join(f"<li>{t(x)}</li>" for x in d["points"])}</ul></aside>
{"".join(f'<h2 id="d{i}">{t(h)}</h2>{self.md(b)}' for i, (h, b) in enumerate(d["body"], 1))}</div></div>
<section class="band faq" aria-labelledby="pitanja"><div><h2 id="pitanja">Pitanja i odgovori</h2></div><div>{"".join(f"<details{' open' if i == 0 else ''}><summary><h3>{t(q)}</h3></summary>{self.md(x)}</details>" for i, (q, x) in enumerate(d["faq"]))}</div></section>
<section class="band src" aria-labelledby="izvori"><h2 id="izvori">Izvori</h2><div><ol>{"".join(f"<li><a {self.href(u)}>{t(n)}</a></li>" for n, u in d["src"])}</ol><p>Ambulanta ne prodaje suplemente ni pomagala, pa ovde nema preporučenih brendova. Tekst je informativan i ne zamenjuje pregled, ni savet lekara ili farmaceuta.</p></div></section>
</article>
<section class="band ask" aria-labelledby="ask"><div><h2 id="ask">Niste sigurni odakle bol dolazi?</h2><p class="lead">Na pregledu procenjujemo pokretljivost, snagu i pokrete koji vas bole, pa pravimo plan. Termin se zakazuje telefonom.</p></div><div class="cta"><a class="btn go" href="{self.tel}">{self.icon("tel")}{self.call}</a></div></section>
<section class="band rl" aria-labelledby="jos"><div class="intro"><h2 id="jos">Pročitajte i ovo</h2></div>{self.cards(REL[self.D["id"]])}</section>
'''

    def schema(self, url, date):
        d, org, person = self.d, {"@id": B + "#ambulanta"}, {"@id": B + "#aleksandar-jovanovic"}
        ws, w, h = SL[d["hero"]]
        im = {"@type": "ImageObject", "url": f"{B}assets/img/usluge/{d['hero']}-{w}.webp", "width": w, "height": h}
        return [
            {"@type": "BlogPosting", "@id": url + "#tekst", "headline": d["h1"], "description": d["desc"], "image": im, "datePublished": PUB, "dateModified": date, "inLanguage": self.L["lang"],
             "author": person, "publisher": org, "mainEntityOfPage": {"@id": url + "#webpage"}, "isPartOf": {"@id": B + "saveti/#webpage"}, "articleSection": "Saveti", "wordCount": d["words"], "timeRequired": f"PT{d['min']}M",
             "citation": [{"@type": "CreativeWork", "name": n, "url": u} for n, u in d["src"]]},
            {"@type": ["WebPage", "FAQPage"], "@id": url + "#webpage", "url": url, "name": d["title"], "description": d["desc"], "inLanguage": self.L["lang"], "datePublished": PUB, "dateModified": date,
             "isPartOf": {"@id": B + "#website"}, "publisher": org, "author": person, "breadcrumb": {"@id": url + "#putanja"}, "primaryImageOfPage": im, "speakable": {"@type": "SpeakableSpecification", "cssSelector": ["h1", "#lead"]},
             "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(x)}} for q, x in d["faq"]]},
            {"@type": "BreadcrumbList", "@id": url + "#putanja", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": x} for i, (n, x) in enumerate([(self.L["home"], B), ("Saveti", B + "saveti/"), (d["name"], url)], 1)]},
            {"@type": ["MedicalBusiness", "Physiotherapy"], "@id": B + "#ambulanta", "name": "Fiziolife", "url": B, "telephone": "+381611500534", "image": B + "assets/img/og.jpg", "logo": B + "assets/img/icon-512.png",
             "address": {"@type": "PostalAddress", "streetAddress": "Bulevar Nemanjića 85a, TPC Zona II, lokal 10", "addressLocality": "Niš", "postalCode": "18000", "addressCountry": "RS"}},
            {"@type": "Person", "@id": B + "#aleksandar-jovanovic", "name": "Aleksandar Jovanović", "jobTitle": self.L["ab_role"].split(",")[0], "url": B + "#o-nama", "worksFor": org},
        ]
