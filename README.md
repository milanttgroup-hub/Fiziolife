# Fiziolife.com

Redizajn sajta ambulante Fiziolife (Niš), srpski i engleski. Statične stranice, bez spoljnih skripti i kolačića.

- `docs/`: gotov sajt, spreman za server ili GitHub Pages (grana `main`, folder `/docs`)
- `src/content.py`: tekstovi naslovne, cene, usluge
- `src/legal.py`: Politika privatnosti i Uslovi korišćenja
- `src/style.css`, `src/main.js`: izgled i ponašanje
- `src/build.py`: pravi HTML, schema podatke, `llms.txt`, `sitemap.xml`, `robots.txt` i `.htaccess`

Posle izmene pokrenuti `python3 src/build.py` (dovoljan je Python 3.12+, bez dodatnih paketa).

Napomene:
- `.htaccess` sadrži bezbednosna zaglavlja za LiteSpeed/Apache. Ne kopirati ga preko WordPress `.htaccess` fajla. GitHub Pages ga ne koristi.
- Linkovi usluga za sada vode na postojeće stranice na fiziolife.com.
