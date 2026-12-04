"""Aktualizace generovanych casti webu. Na Cloudflare Pages se spousti samo pri kazdem
nasazeni (Build command). Lokalne z korene repa:

    python nastroje/aktualizuj-web.py

Dosadi spolecne menu a paticku (sablony/spolecne/), prepise web/llms.txt,
staticke vypisy clanku a akci v HTML a podle rocniho obdobi vybere uvodni
fotku (nastroje/hero-rotace.json).
"""
import runpy
from pathlib import Path

NASTROJE = Path(__file__).resolve().parent
for skript in ("generuj-spolecne.py", "generuj-llms-txt.py", "generuj-vypisy.py", "generuj-hero.py"):
    runpy.run_path(str(NASTROJE / skript), run_name="__main__")
