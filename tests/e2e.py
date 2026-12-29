"""Chromium real + microfone falso + servidor WhisperLive real com modelo falso (valida protocolo e interface)."""
import asyncio, sys
from playwright.async_api import async_playwright
WAV = sys.argv[1]; URL = sys.argv[2] if len(sys.argv) > 2 else "http://localhost:8080/app.html"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-fake-ui-for-media-stream","--use-fake-device-for-media-stream",
                                          f"--use-file-for-fake-audio-capture={WAV}"])
        ctx = await b.new_context(permissions=["microphone"], accept_downloads=True, viewport={"width":1280,"height":800})
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: m.type == "error" and "fonts.g" not in m.text and "ERR_" not in m.text and errs.append(m.text))
        pg.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
        await pg.goto(URL)
        await pg.fill("#pin","Ivan Cossa"); await pg.press("#pin","Enter")
        await pg.click("#go")
        await pg.wait_for_function("document.querySelectorAll('#tr .ln').length>0", timeout=15000)
        await pg.wait_for_timeout(8000)
        part = await pg.locator("#tr .ln.part").count(); done = await pg.locator("#tr .ln.done").count()
        print("durante: fixas=%d provisórias=%d atraso=%s estado=%s chip=%s relógio=%s" % (done, part, await pg.inner_text("#lag"),
              await pg.inner_text("#rstate"), await pg.inner_text("#chip"), await pg.inner_text("#clock")))
        await pg.screenshot(path="/tmp/v3_live.png")
        await pg.click("#go"); await pg.wait_for_timeout(2300)
        print("depois: provisórias=%d estado=%s botão=%s" % (await pg.locator("#tr .ln.part").count(), await pg.inner_text("#rstate"), await pg.inner_text("#goT")))
        # corrigir frase
        await pg.click("#tr .ln.done .tx"); await pg.keyboard.press("Control+A"); await pg.keyboard.type("Texto corrigido pelo utilizador"); await pg.click("#title")
        await pg.fill("#title","Reunião de Direção — Dezembro"); await pg.press("#title","Tab")
        await pg.click("#bExp"); 
        async with pg.expect_download() as d: await pg.click("#bMd")
        md = open(await (await d.value).path()).read(); print("md:", md[:150].replace("\n"," | "))
        assert "Texto corrigido pelo utilizador" in md and "Ivan Cossa" in md
        await pg.click("#bExp")
        async with pg.expect_download() as d: await pg.click("#bSrt")
        print("srt ok:", "-->" in open(await (await d.value).path()).read())
        print("histórico:", await pg.locator("#sess .card").count())
        await pg.fill("#q","corrigido"); print("pesquisa 'corrigido':", await pg.locator("#sess .card").count())
        await pg.fill("#q","zzzz"); print("pesquisa 'zzzz':", await pg.locator("#sess .card").count()); await pg.fill("#q","")
        await pg.click("#newBtn"); print("nova reunião -> linhas:", await pg.locator("#tr .ln").count())
        await pg.click("#sess .card"); print("reabrir -> linhas:", await pg.locator("#tr .ln").count(), "título:", await pg.input_value("#title"))
        await pg.screenshot(path="/tmp/v3_light.png")
        await pg.click("#thD"); await pg.wait_for_timeout(500); await pg.screenshot(path="/tmp/v3_dark.png")
        m = await ctx.new_page(); await m.set_viewport_size({"width":390,"height":844}); await m.goto(URL)
        await m.evaluate("localStorage.setItem('mt.theme','light')"); await m.reload()
        ov = await m.evaluate("document.documentElement.scrollWidth>innerWidth"); print("overflow horizontal móvel:", ov)
        await m.screenshot(path="/tmp/v3_mobile.png"); await m.click("#mNav"); await m.wait_for_timeout(400); await m.screenshot(path="/tmp/v3_mobile_nav.png")
        print("erros:", errs); await b.close(); assert not errs and not ov
asyncio.run(main())
