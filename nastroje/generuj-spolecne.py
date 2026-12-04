"""Dosadi spolecne menu a paticku do vsech stranek webu (jeden zdroj, zadna duplicita).

Zdroj:  sablony/spolecne/  (menu-*.html, paticka-*.html, navod v README.md)
Cil:    vsechny web/**/*.html a sablony/sablona-clanku.html

Spusteni z korene repa:  python nastroje/generuj-spolecne.py
(nebo vse najednou:      python nastroje/aktualizuj-web.py; na Cloudflare se spousti samo)

Skript prepisuje jen obsah mezi znackami:
    <!-- MENU:START --> ... <!-- MENU:END -->
    <!-- PATICKA:START --> ... <!-- PATICKA:END -->
Spoluautory v paticce lze nastavit primo ve znacce stranky:
    <!-- PATICKA:START autori="Mgr. Gabriel Kožík &amp; Natálie Bayerová" -->
Chybi-li ve strance znacky, skript skonci chybou (na Cloudflare se pak nic nenasadi).
"""
import datetime as dt
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WEB = REPO / "web"
ZDROJ = REPO / "sablony" / "spolecne"
SABLONA_CLANKU = REPO / "sablony" / "sablona-clanku.html"
AUTOR = "Mgr. Gabriel Kožík"


def nacti(nazev):
    return (ZDROJ / nazev).read_text(encoding="utf-8").replace("\r\n", "\n").rstrip("\n")


def url_stranky(soubor):
    """web/blog/2026/x/x.html -> /blog/2026/x/x ; index.html -> /"""
    rel = soubor.relative_to(WEB).as_posix()[:-len(".html")]
    return "/" if rel == "index" else "/" + rel


def protejsek(soubor):
    """Druha jazykova verze stranky, pokud existuje."""
    jmeno = soubor.name
    if jmeno.endswith("-en.html"):
        druhy = soubor.with_name(jmeno[:-len("-en.html")] + ".html")
    else:
        druhy = soubor.with_name(jmeno[:-len(".html")] + "-en.html")
    return druhy if druhy.exists() else None


def prepinac(lang, url_cs, url_en):
    akt = ' class="active"'
    return "\n".join([
        '<div class="lang-switcher">',
        f'    <button class="lang-button lang-switcher-button" aria-haspopup="true" aria-expanded="false">'
        f'{"EN" if lang == "en" else "CZ"} <span class="arrow"></span></button>',
        '    <div class="lang-dropdown lang-switcher-dropdown">',
        f'        <a href="{url_cs}"{akt if lang == "cs" else ""}>CZ</a>',
        f'        <a href="{url_en}"{akt if lang == "en" else ""}>EN</a>',
        '    </div>',
        '</div>',
    ])


def odsad(text, o):
    return "\n".join(o + r if r else "" for r in text.split("\n"))


def vloz(text, znacka, tvorba, nl):
    """Nahradi obsah mezi znackami; tvorba(atributy) vrati novy obsah bez odsazeni."""
    vzor = re.compile(rf"([ \t]*)<!-- {znacka}:START([^>]*?)-->.*?<!-- {znacka}:END -->", re.S)
    m = vzor.search(text)
    if not m:
        return None
    o, atributy = m.group(1), m.group(2)
    blok = odsad(tvorba(atributy), o)
    novy = f"{o}<!-- {znacka}:START{atributy}-->\n{blok}\n{o}<!-- {znacka}:END -->"
    return text[:m.start()] + novy + text[m.end():]


def zpracuj(soubor, rok, sablona_clanku=False):
    raw = soubor.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    text = raw.replace("\r\n", "\n")
    lang = "en" if soubor.name.endswith("-en.html") else "cs"

    if sablona_clanku:
        url = "/blog/{{ROK}}/{{SLUG}}/{{SLUG}}"
        url_cs, url_en = url, url + "-en"
        uvod, blog = False, True
    else:
        url = url_stranky(soubor)
        druhy = protejsek(soubor)
        if druhy:
            url_cs, url_en = (url, url_stranky(druhy)) if lang == "cs" else (url_stranky(druhy), url)
        else:
            url_cs = url_en = None
        rel = soubor.relative_to(WEB).as_posix()
        uvod = rel in ("index.html", "index-en.html")
        blog = rel.startswith("blog")

    def menu(_atributy):
        sablona = nacti(f"menu-uvod-{lang}.html" if uvod else f"menu-{lang}.html")
        prep = odsad(prepinac(lang, url_cs, url_en), " " * 8) if url_cs else ""
        out = sablona.replace("{{AKTIVNI_BLOG}}", ' class="active-link"' if blog else "")
        out = out.replace("{{PREPINAC}}\n" if not prep else "{{PREPINAC}}", prep)
        return out

    def paticka(atributy):
        m = re.search(r'autori="([^"]*)"', atributy)
        return nacti(f"paticka-{lang}.html").replace("{{ROK}}", str(rok)).replace(
            "{{AUTORI}}", m.group(1) if m else AUTOR)

    for znacka, tvorba in (("MENU", menu), ("PATICKA", paticka)):
        novy = vloz(text, znacka, tvorba, nl)
        if novy is None:
            raise SystemExit(f"{soubor.relative_to(REPO)}: chybi znacky <!-- {znacka}:START/END -->")
        text = novy

    if text.replace("\n", nl) != raw:
        soubor.write_bytes(text.replace("\n", nl).encode("utf-8"))
        return True
    return False


def main():
    rok = int(sys.argv[1]) if len(sys.argv) > 1 else dt.date.today().year
    stranky = sorted(WEB.rglob("*.html"))
    zmeneno = sum(zpracuj(s, rok) for s in stranky)
    zmeneno += zpracuj(SABLONA_CLANKU, rok, sablona_clanku=True)
    print(f"Menu a paticka: {len(stranky) + 1} stranek zkontrolovano, {zmeneno} upraveno.")


if __name__ == "__main__":
    main()
