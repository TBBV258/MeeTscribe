import os,mimetypes
W='/home/claude/w/'
async def rotas(ctx,log=None):
    async def h(r):
        u=r.request.url.split('?')[0];p=None
        if '@huggingface/transformers@' in u: p=W+'tj/package/'+u.split('4.3.2/')[1]
        elif 'onnxruntime-web@' in u: p=W+'ort/package/'+u.split('onnxruntime-web@')[1].split('/',1)[1]
        elif 'huggingface.co' in u:
            f=u.split('/resolve/main/')[1];p=W+'tempest-whisper-base-1.0.0/package/model/'+f
        if log is not None: log.append((u,bool(p and os.path.exists(p))))
        if p and os.path.exists(p):
            ct='text/javascript' if p.endswith('js') else 'application/wasm' if p.endswith('.wasm') else mimetypes.guess_type(p)[0] or 'application/octet-stream'
            await r.fulfill(path=p,headers={'content-type':ct,'access-control-allow-origin':'*','content-length':str(os.path.getsize(p))})
        else: await r.fulfill(status=404,headers={'access-control-allow-origin':'*'},body='')
    await ctx.route('**/cdn.jsdelivr.net/**',h);await ctx.route('**/huggingface.co/**',h)
