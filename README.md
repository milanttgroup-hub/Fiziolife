# Fiziolife.com

Redizajn sajta ambulante Fiziolife (Niš), srpski i engleski. Statične stranice, bez spoljnih skripti i kolačića.

- `docs/`: gotov sajt, spreman za server ili GitHub Pages (grana `main`, folder `/docs`)
- `src/content.py`: tekstovi naslovne, cene, usluge
- `src/usluge/`: tekstovi svih podstranica, po jedan `.sr.md` i `.en.md` za svaku adresu; `slike.json` ima mere fotografija
- `src/blog/` i `src/blog.py`: tekstovi u rubrici Saveti (samo srpski), po jedan `.md` za svaku adresu; pitanja i izvori se sami upisuju u schemu
- `src/stranice.py`: rasporedi i schema podstranica
- `src/slike.py`: alternativni tekst fotografija
- `src/legal.py`: Politika privatnosti i Uslovi korišćenja
- `src/style.css`, `src/main.js`: izgled i ponašanje
- `src/build.py`: pravi HTML, schema podatke, `llms.txt`, `sitemap.xml`, `robots.txt` i `.htaccess`

Posle izmene pokrenuti `python3 src/build.py` (dovoljan je Python 3.12+, bez dodatnih paketa).

Napomene:
- `.htaccess` (LiteSpeed/Apache) sadrži bezbednosna zaglavlja i preusmerenja. Važi za statičan sajt i zamenjuje WordPress `.htaccess`, pa ga ne postavljati dok WordPress radi u istom folderu. GitHub Pages ga ne koristi.
- Srpske adrese su iste kao na fiziolife.com. Arhive `/category/` i `/author/` preusmerava `.htaccess`.
- Tekstove podstranica pre objave na fiziolife.com proverava Aleksandar Jovanović.
