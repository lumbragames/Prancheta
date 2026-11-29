import asyncio, sys, json, os
from playwright.async_api import async_playwright
OUT=sys.argv[1] if len(sys.argv)>1 else "shots"; os.makedirs(OUT,exist_ok=True)
CLUB=sys.argv[2] if len(sys.argv)>2 else "Fluminense"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--use-gl=swiftshader","--enable-webgl","--ignore-gpu-blocklist"])
        ctx = await b.new_context(viewport={"width":960,"height":540}, device_scale_factor=2)
        pg = await ctx.new_page()
        async def shot(n): await pg.wait_for_timeout(1500); await pg.screenshot(path=f"{OUT}/{n}.png"); print("ok",n)
        async def click(t):
            try: await pg.get_by_text(t, exact=False).first.click(timeout=4000)
            except Exception as e: print("FAIL",t)
            await pg.wait_for_timeout(1200)
        await pg.goto("http://localhost:8765/index.html"); await pg.wait_for_timeout(4500)
        await shot("00_novidade")
        await click("Pular"); await click("Agora não"); await shot("01_titulo")
        await click("COMEÇAR"); await pg.fill("input","Mister Lumbra"); await shot("02_treinador")
        await click("Continuar ›"); await shot("03_modos")
        await click("MODO LIVRE"); await click("Próximo ›"); await shot("04_clubes_A")
        for s in ["Série D"]: await click(s); await shot("05_clubes_D")
        await click("Série A"); await click(CLUB); await click("Próximo ›"); await shot("06_ajustes")
        await click("Começar carreira"); await pg.wait_for_timeout(3000); await shot("07_inicio")
        for tab in ["ELENCO","TÁTICA","BASE","JOGOS","MERCADO","CLUBE","CARREIRA","NEGÓCIOS","MUNDO"]:
            r=await pg.evaluate("t=>{const b=[...document.querySelectorAll('button')].find(e=>e.offsetParent&&e.innerText.trim().split('\\n')[0]===t); if(b){b.click();return 1} return 0}", tab); print(tab,r)
            await shot("08_"+tab.lower())
            btns = await pg.evaluate("[...document.querySelectorAll('button')].filter(e=>e.offsetParent).map(e=>e.innerText.trim().replace(/\\s+/g,' ').slice(0,25)).filter(x=>x).slice(11,40).join(' | ')")
            print("   ",btns)
        await b.close()
asyncio.run(main())
