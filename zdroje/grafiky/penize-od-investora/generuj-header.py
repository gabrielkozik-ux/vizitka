import asyncio, sys
from playwright.async_api import async_playwright
L = {
 'cs': dict(kicker='Průvodce pro podnikatele', title='Peníze<br>od investora', sub='Proč nerozhoduje nadpis smlouvy<br>a na co si dát pozor', cap='Čtyři cesty pro malou firmu',
   cards=[('Úvěr','investor je věřitel'),('Podíl v s.r.o.','investor je společník'),('Tichá společnost','podíl na zisku i ztrátě'),('Konvertibilní zápůjčka','dluh, který se změní v podíl')], out='header.jpg'),
 'en': dict(kicker='A guide for business owners', title='Money<br>from an investor', sub='Why the contract’s title doesn’t decide<br>and what to watch out for', cap='Four routes for a small company',
   cards=[('Loan','the investor is a creditor'),('Equity stake','the investor is a shareholder'),('Silent partnership','share in profit and loss'),('Convertible loan','debt that turns into equity')], out='header-en.jpg'),
}
def html(d):
    cards=''.join(f'<div class="c"><div class="n">{i+1}</div><div><div class="t">{a}</div><div class="d">{b}</div></div></div>' for i,(a,b) in enumerate(d['cards']))
    return f'''<html><head><style>
body{{margin:0;width:1200px;height:630px;background:#081a2e;font-family:Inter;color:#dbe3ee;overflow:hidden}}
.wrap{{position:absolute;inset:0;padding:64px 72px;display:flex;justify-content:space-between;align-items:center}}
.l{{width:560px}}
.k{{font-weight:700;font-size:18px;letter-spacing:.14em;text-transform:uppercase;color:#e3c98a;margin-bottom:26px}}
h1{{font-family:Lora;font-weight:700;font-size:62px;line-height:1.12;color:#fff;margin:0 0 26px}}
.s{{font-size:25px;line-height:1.4;color:#aab8c9}}
.line{{width:72px;height:3px;background:#b8873b;margin:30px 0 0}}
.site{{position:absolute;left:72px;bottom:46px;font-size:18px;color:#aab8c9;letter-spacing:.04em}}
.r{{width:430px}}
.cap{{font-size:15px;letter-spacing:.12em;text-transform:uppercase;color:#e3c98a;margin-bottom:14px}}
.c{{display:flex;align-items:center;gap:18px;background:#0f2742;border-left:4px solid #c9964a;border-radius:6px;padding:16px 20px;margin-bottom:12px}}
.n{{width:38px;height:38px;border-radius:50%;background:#c9964a;color:#081a2e;font-weight:700;font-size:19px;display:flex;align-items:center;justify-content:center;flex:none}}
.t{{font-weight:700;font-size:22px;color:#fff}}
.d{{font-size:17px;color:#aab8c9;margin-top:3px}}
</style></head><body><div class="wrap"><div class="l"><div class="k">{d['kicker']}</div><h1>{d['title']}</h1><div class="s">{d['sub']}</div><div class="line"></div></div>
<div class="r"><div class="cap">{d['cap']}</div>{cards}</div></div><div class="site">gabrielkozik.cz</div></body></html>'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1200,'height':630})
        for k,d in L.items():
            await pg.set_content(html(d)); await pg.wait_for_timeout(400)
            await pg.screenshot(path=d['out'], type='jpeg', quality=88)
        await b.close()
asyncio.run(main())
