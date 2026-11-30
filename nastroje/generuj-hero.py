"""Sezonni stridani uvodni fotky (hero) na homepage CZ i EN.

Nastaveni je v nastroje/hero-rotace.json (ktera fotka patri ke kteremu obdobi).
Skript se spousti automaticky v ramci:  python nastroje/aktualizuj-web.py
Samostatne (napr. pro jiny den):        python nastroje/generuj-hero.py 2026-12-01

Prepisuje jen obsah mezi znackami:
- /* HERO-FOTKA:START */ ... /* HERO-FOTKA:END */   ve web/style.css
- <!-- HERO-PRELOAD:START --> ... <!-- HERO-PRELOAD:END -->  v index.html a index-en.html
- <!-- HERO-KREDIT:START --> ... <!-- HERO-KREDIT:END -->    v index.html a index-en.html
Fotka se meni jen pri spusteni skriptu (zadny JavaScript, preload zustava spravne).
"""
import datetime as dt
import html
import json
import re
import sys
from pathlib import Path

NASTROJE = Path(__file__).resolve().parent
ROOT = NASTROJE.parent / "web"
OBDOBI = {12: "zima", 1: "zima", 2: "zima", 3: "jaro", 4: "jaro", 5: "jaro",
          6: "leto", 7: "leto", 8: "leto", 9: "podzim", 10: "podzim", 11: "podzim"}
SCRIM = ("linear-gradient(95deg,\n"
         "            rgba(8, 26, 46, 0.95) 0%,\n"
         "            rgba(8, 26, 46, 0.78) 42%,\n"
         "            rgba(8, 26, 46, 0.32) 100%)")


def prepis(soubor, zacatek, konec, obsah):
    """Nahradi text mezi znackou zacatek (vcetne pripadneho komentare) a konec."""
    raw = soubor.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    vzor = re.compile(rf"({zacatek}).*?([ \t]*{konec})", re.S)
    if not vzor.search(raw):
        raise SystemExit(f"V {soubor.name} chybi znacky {zacatek} ... {konec}")
    blok = obsah.replace("\n", nl)
    raw = vzor.sub(lambda m: m.group(1) + nl + blok + (nl if blok else "") + m.group(2), raw, count=1)
    soubor.write_bytes(raw.encode("utf-8"))


def main():
    den = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 and __name__ == "__main__" else dt.date.today()
    cfg = json.loads((NASTROJE / "hero-rotace.json").read_text(encoding="utf-8"))
    obdobi = OBDOBI[den.month]
    klic = cfg["sezony"][obdobi]
    f = cfg["fotky"][klic]
    for soubor in (f["desktop"], f["mobil"]):
        if not (ROOT / "assets/images" / soubor).exists():
            raise SystemExit(f"Chybi soubor web/assets/images/{soubor}")

    css = (f".hero {{\n"
           f"    background-image: {SCRIM},\n"
           f"        url('assets/images/{f['desktop']}');\n"
           f"    background-position: {f['pozice']};\n"
           f"}}\n\n"
           f"@media (max-width: 768px) {{\n"
           f"    .hero {{\n"
           f"        background-image: {SCRIM.replace(chr(10) + '            ', chr(10) + '                ')},\n"
           f"            url('assets/images/{f['mobil']}');\n"
           f"        background-position: {f['pozice_mobil']};\n"
           f"    }}\n"
           f"}}")
    prepis(ROOT / "style.css", r"/\* HERO-FOTKA:START[^*]*\*/", r"/\* HERO-FOTKA:END \*/", css)

    preload = (f'    <link rel="preload" as="image" href="assets/images/{f["mobil"]}" media="(max-width: 768px)" fetchpriority="high">\n'
               f'    <link rel="preload" as="image" href="assets/images/{f["desktop"]}" media="(min-width: 769px)" fetchpriority="high">')
    for soubor, popisek in (("index.html", "Foto"), ("index-en.html", "Photo")):
        prepis(ROOT / soubor, r"<!-- HERO-PRELOAD:START[^>]*-->", r"<!-- HERO-PRELOAD:END -->", preload)
        kredit = ""
        if f.get("autor"):
            jmeno = html.escape(f["autor"])
            if f.get("autor_url"):
                jmeno = f'<a href="{html.escape(f["autor_url"])}" target="_blank" rel="noopener noreferrer">{jmeno}</a>'
            kredit = f'        <p class="hero-credit">{popisek}: {jmeno}</p>'
        prepis(ROOT / soubor, r"<!-- HERO-KREDIT:START[^>]*-->", r"<!-- HERO-KREDIT:END -->", kredit)

    print(f"hero: {obdobi} -> {klic} ({f['desktop']}) k {den}")


if __name__ == "__main__":
    main()
