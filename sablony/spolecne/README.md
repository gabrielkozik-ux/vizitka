# Společné části webu (menu a patička)

Menu a patička jsou na všech stránkách z těchto souborů. **Měň je jen tady**, ne v jednotlivých stránkách.

| Soubor | Kde se použije |
|---|---|
| `paticka-cs.html` / `paticka-en.html` | patička všech CZ / EN stránek |
| `menu-cs.html` / `menu-en.html` | horní menu podstránek (blog, články, zásady, 404) |
| `menu-uvod-cs.html` / `menu-uvod-en.html` | horní menu úvodní stránky (odkazy na sekce) |

Do stránek je dosadí `python nastroje/aktualizuj-web.py` (skript `generuj-spolecne.py`). Na Cloudflare se to děje samo při každém nasazení.

Zástupné značky doplní skript:
- `{{ROK}}` aktuální rok, `{{AUTORI}}` autor (výchozí „Mgr. Gabriel Kožík“; u článku se spoluautorkou se nastaví ve značce `<!-- PATICKA:START autori="…" -->` přímo ve stránce),
- `{{AKTIVNI_BLOG}}` zvýrazní položku Blog na blogu a v článcích,
- `{{PREPINAC}}` přepínač CZ/EN; objeví se jen tam, kde existuje druhá jazyková verze stránky.

Odkazy piš vždy od kořene webu (`/blog`, `/ochrana-osobnich-udaju`), protože články jsou ve vnořených složkách.
