# gabrielkozik.cz – zdrojové soubory webu

Osobní web Mgr. Gabriela Kožíka. Ručně psané statické HTML bez frameworku. Společné menu a patičku a generované výpisy doplňuje při každém nasazení skript `nastroje/aktualizuj-web.py`. Hostuje Cloudflare Pages z větve `main`.

## Mapa repa

| Složka / soubor | Co v ní je | Jde na web? |
|---|---|---|
| `web/` | **Celý web.** Vše, co je tady, je veřejně na www.gabrielkozik.cz. | ✅ ano |
| `web/blog/RRRR/slug/` | Článek (`slug.html` + `slug-en.html`) a jeho obrázky | ✅ |
| `web/assets/` | Fonty, obrázky, JS a data (`articles.json`, `events.json`). Styly jsou ve `web/style.css`. | ✅ |
| `nastroje/` | Pomocné skripty: `aktualizuj-web.py` (spouští `generuj-spolecne.py`, `generuj-llms-txt.py`, `generuj-vypisy.py` a `generuj-hero.py`) | ❌ |
| `sablony/` | Šablona nového článku; ve `sablony/spolecne/` **jediný zdroj menu a patičky** pro celý web (viz README tamtéž) | ❌ |
| `zdroje/` | Zdroje, ze kterých se něco vyrábí: SVG grafiky, texty, skript kontaktního formuláře (Google Apps Script), archiv nepoužitých originálů obrázků | ❌ |
| `_privatni/` | Jen na disku, **mimo git**: originály fotek, audit webu (`AUDIT.md`), `CHANGELOG-optimalizace.md`, pravidla pro AI asistenta (`Claude.md.txt`), screenshoty, pracovní verze | ❌ |

Pravidlo: **na web patří jen to, co leží ve `web/`.** Pracovní a zdrojové soubory nikdy do `web/` nedávej, jinak budou veřejně dostupné.

## Nastavení Cloudflare Pages

- **Build command: `python3 nastroje/aktualizuj-web.py`** (dosadí menu a patičku, přegeneruje výpisy, `llms.txt` a sezónní fotku)
- **Build output directory: `web`**
- Root directory: *(prázdné)*
- Produkční větev: `main`

Když skript skončí chybou (např. stránka bez značek `<!-- MENU:START -->` / `<!-- PATICKA:START -->`), Cloudflare nic nenasadí a na webu zůstane poslední funkční verze. Chybu uvidíš v detailu nasazení.

## Menu a patička

Jsou na jednom místě ve `sablony/spolecne/` (CZ i EN). Změníš soubor tam, commit + push a Cloudflare je dosadí do všech stránek. V jednotlivých stránkách obsah mezi značkami `MENU:START/END` a `PATICKA:START/END` **neupravuj**, skript ho přepíše.

## Jak přidat článek

1. Zkopíruj `sablony/sablona-clanku.html` do `web/blog/RRRR/slug/slug.html` (a EN verzi jako `slug-en.html`). Nahraď všechny `{{PLACEHOLDERY}}`.
2. Obrázky článku dej do stejné složky (`header.jpg` = úvodní obrázek). Zdrojové soubory grafik (SVG apod.) patří do `zdroje/grafiky/slug/`, ne k článku.
3. Přidej záznam do `web/assets/data/articles.json` (výpis blogu se generuje z něj).
4. Přidej obě URL do `web/sitemap.xml`.
5. Nic nespouštěj – menu, patičku, výpis na `/blog` a `llms.txt` doplní Cloudflare při nasazení. (Chceš-li výsledek vidět lokálně předem: `python nastroje/aktualizuj-web.py` z kořene repa.)
6. Commit + push v GitHub Desktop → Cloudflare web nasadí do pár minut.

**Aktualizace článku:** při věcné změně obsahu přepiš v JSON-LD článku `dateModified` na datum úpravy (`datePublished` nech).

## Akce na homepage

Novou akci přidej do `web/assets/data/events.json`, commit + push. JavaScript na webu akce sám rozdělí na budoucí a proběhlé podle dnešního data; statický výpis v HTML (pro vyhledávače a prohlížeče bez JS) přegeneruje Cloudflare při nasazení.

## Úvodní fotka (sezónní střídání)

Fotka v úvodní sekci homepage se střídá podle ročního období: zima (XII–II), jaro (III–V), léto (VI–VIII), podzim (IX–XI). Které fotka patří ke kterému období, je v `nastroje/hero-rotace.json` (u každé i výřez a autor). Fotku přepne skript `generuj-hero.py` při nasazení, takže se změní při prvním nasazení v novém období (stačí jakýkoli push, případně „Retry deployment“ v Cloudflare). Ručně ji lze přepnout na konkrétní den: `python nastroje/generuj-hero.py 2027-03-01`.

Novou fotku do střídání přidáš takto: WebP verze 1920 px (desktop) a 900 px (mobil, na výšku) ulož do `web/assets/images/` jako `hero-NAZEV.webp` a `hero-NAZEV-900.webp`, doplň ji do `fotky` v JSON a přiřaď k období. U fotek s autorem vyplň `autor` a `autor_url`, web ho pak uvede v rohu fotky.

## Fotky z akcí (posuvný pás na homepage)

Fotky jsou ve `web/assets/images/akce/` (šířka 800 px, WebP, **v původním poměru stran – neořezávat**; Jirka Urban si výslovně nepřeje ořezy svých fotek). Přidání nebo výměna = nový `<figure>` v sekci `#z-akci` v `index.html` i `index-en.html`. U fotek Jirky Urbana vždy nech v popisku „Foto: Jirka Urban“ s odkazem.

## Fotky Jirky Urbana – neořezávat

Jirka Urban si nepřeje, aby se jeho fotky ořezávaly (12/2026). Platí pro export i pro CSS:
- exportuj v původním poměru stran (jen zmenšení),
- v CSS nepoužívej u jeho fotek `object-fit: cover` ani pevnou výšku; galerie, pás z akcí i karty blogu mají `contain`,
- karta na `/blog`: v `articles.json` u článku nastav `"imageFit": "contain"`,
- obrázek pro sdílení (`og:image`) dělej jako `og.jpg` 1200 × 630 s celou fotkou a jednobarevnými pruhy (bez loga a textu).

## Fotky

Originály dávej do `_privatni/fotky-original/` (mimo git). Do webu patří jen zmenšené webové verze (WebP/JPG) ve `web/assets/images/`.

## Lokální náhled

Z kořene repa: `npx wrangler pages dev web`. Emuluje Cloudflare Pages včetně čistých URL, `_redirects` a `404.html`.
