import asyncio, sys, json
from playwright.async_api import async_playwright
steps = json.loads(sys.argv[1])
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--use-gl=swiftshader","--enable-webgl","--ignore-gpu-blocklist"])
        ctx = await b.new_context(viewport={"width":960,"height":540}, device_scale_factor=2)
        pg = await ctx.new_page()
        await pg.goto("http://localhost:8765/index.html"); await pg.wait_for_timeout(5000)
        for i,s in enumerate(steps):
            try:
                if s.startswith("js:"): await pg.evaluate(s[3:])
                elif s.startswith("fill:"):
                    sel,val=s[5:].split("=",1); await pg.fill(sel,val)
                else: await pg.get_by_text(s, exact=False).first.click(timeout=4000)
            except Exception as e: print("FAIL",s,str(e)[:120])
            await pg.wait_for_timeout(1800)
        await pg.screenshot(path="/home/claude/vid/shots/x.png")
        print(await pg.evaluate("document.body.innerText.slice(0,1200)"))
        print(await pg.evaluate("[...document.querySelectorAll('button,[onclick],input,select')].filter(e=>e.offsetParent).map(e=>(e.tagName+':'+(e.innerText||e.placeholder||e.name||'').trim().slice(0,30))).slice(0,60).join(' | ')"))
        await b.close()
asyncio.run(main())
