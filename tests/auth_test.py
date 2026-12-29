import asyncio, json, websockets
OPT = json.dumps({"uid":"a","language":"pt","task":"transcribe","model":"small","audio_format":"int16"})
async def tryit(sub):
    try:
        async with websockets.connect("ws://127.0.0.1:9091", subprotocols=sub) as ws:
            await ws.send(OPT); m = await asyncio.wait_for(ws.recv(), 5); return "ligou: "+m[:60]
    except Exception as e: return "recusado: "+type(e).__name__
async def main():
    print("sem chave   :", await tryit(None))
    print("chave errada:", await tryit(["bearer","errada"]))
    print("chave certa :", await tryit(["bearer","segredo"]))
asyncio.run(main())
