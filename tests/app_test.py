"""App completa em Chromium com o Whisper base REAL: ficheiro, vozes, histórico, gravação ao vivo.
Uso: python tests/app_test.py <pasta com rt.py, reuniao.mp3 e reuniao.wav> [URL]"""
import asyncio, sys, time, json
D = sys.argv[1]; sys.path.insert(0, D)
from rt import rotas
from playwright.async_api import async_playwright
URL = sys.argv[2] if len(sys.argv) > 2 else "http://localhost:8080/app.html"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream", f"--use-file-for-fake-audio-capture={D}/reuniao.wav%noloop"])
        c = await b.new_context(permissions=["microphone"], accept_downloads=True, viewport={"width": 1280, "height": 860}); await rotas(c)
        g = await c.new_page(); er = []; g.on("pageerror", lambda e: er.append(str(e))); g.on("console", lambda m: m.type == "error" and er.append(m.text))
        await g.goto(URL); await g.wait_for_timeout(2500); print("isolada (vários núcleos):", await g.evaluate("crossOriginIsolated"))
        txt = lambda: g.evaluate("__mt.segs.map(s=>s.st.toFixed(1)+' '+s.tx)")
        t = time.time(); await g.set_input_files("#file", D + "/reuniao.mp3")
        await g.wait_for_function("__mt.segs.length>0", timeout=240000); print("primeiro texto: %.0fs" % (time.time() - t)); await g.screenshot(path="/tmp/A_ficheiro.png")
        await g.wait_for_function("!__mt.ocupado", timeout=240000); print("ficheiro 35 s: %.0fs no total" % (time.time() - t)); print("\n".join(await txt()))
        t = time.time(); await g.click("#bDeNovo"); await g.wait_for_timeout(300); await g.wait_for_function("!__mt.ocupado", timeout=240000); print("de novo, modelo já carregado: %.0fs" % (time.time() - t))
        t = time.time(); await g.click("#bVoz"); await g.wait_for_timeout(300); await g.wait_for_function("!__mt.ocupado", timeout=120000); print("vozes: %.0fs" % (time.time() - t), await g.evaluate("__mt.segs.map(s=>s.v)"), await g.inner_text("#msg"))
        await g.click(".fala header button"); await g.keyboard.type("Ana"); await g.keyboard.press("Enter"); await g.wait_for_timeout(300)
        await g.screenshot(path="/tmp/A_vozes.png", full_page=True)
        await g.click("#bExp")
        async with g.expect_download() as d: await g.click("#bMd")
        md = open(await (await d.value).path()).read(); print("md com nome:", "Ana" in md, "| histórico:", await g.locator("#sess .card").count())
        await g.click("#newBtn"); await g.click("#go"); t = time.time()
        await g.wait_for_function("__mt.segs.length>0||__mt.parcial", timeout=120000); print("ao vivo, primeiro texto: %.1fs" % (time.time() - t))
        await g.wait_for_timeout(9000); await g.screenshot(path="/tmp/A_vivo.png"); print("estado:", (await g.inner_text(".rst")).replace("\n", " "))
        await g.wait_for_timeout(max(0, int((40 - (time.time() - t)) * 1000))); t = time.time(); await g.click("#go"); await g.wait_for_function("!__mt.ocupado&&!__mt.rec", timeout=240000)
        print("acabou %.1fs depois de parar" % (time.time() - t)); print("\n".join(await txt())); print("histórico:", await g.locator("#sess .card").count(), "erros:", er); await b.close()
asyncio.run(main())
