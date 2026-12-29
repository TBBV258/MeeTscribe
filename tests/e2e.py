"""Navegador real (Chromium) + microfone falso + servidor WhisperLive real com modelo falso."""
import asyncio, sys
from playwright.async_api import async_playwright
WAV = sys.argv[1]; URL = sys.argv[2] if len(sys.argv) > 2 else "http://localhost:8080/"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-fake-ui-for-media-stream","--use-fake-device-for-media-stream",
                                          f"--use-file-for-fake-audio-capture={WAV}"])
        ctx = await b.new_context(permissions=["microphone"], accept_downloads=True)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
        await pg.goto(URL)
        assert await pg.is_disabled("#go")
        await pg.check("#consent"); assert not await pg.is_disabled("#go")
        await pg.click("#go")
        await pg.wait_for_function("document.querySelectorAll('#tr .ln').length>0", timeout=15000)
        first = await pg.evaluate("performance.now()")
        await pg.wait_for_timeout(9000)
        n_part = await pg.locator("#tr .ln.part").count(); n_done = await pg.locator("#tr .ln:not(.part)").count()
        lag = await pg.inner_text("#tLag"); st = await pg.inner_text("#state")
        print("durante: fixas=%d provisórias=%d atraso=%s estado=%s" % (n_done, n_part, lag, st))
        await pg.click("#stop"); await pg.wait_for_timeout(2200)
        n_part2 = await pg.locator("#tr .ln.part").count(); st2 = await pg.inner_text("#state")
        print("depois: provisórias=%d estado=%s" % (n_part2, st2))
        async with pg.expect_download() as d: await pg.click("#bSrt")
        srt = open(await (await d.value).path()).read(); print("srt começa:", srt[:90].replace("\n"," | "))
        async with pg.expect_download() as d: await pg.click("#bTxt")
        print("txt linhas:", len(open(await (await d.value).path()).read().splitlines()))
        print("histórico:", await pg.locator("#hist button").count())
        print("erros de página:", errs)
        await pg.screenshot(path="/tmp/v3_app.png", full_page=True)
        await b.close()
        assert n_done > 0 and n_part2 == 0 and not errs
asyncio.run(main())
