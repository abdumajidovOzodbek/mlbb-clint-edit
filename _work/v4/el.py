import re,json,urllib.request,urllib.error
K=re.search(r'sk_[0-9A-Za-z]+',open('/root/.claude/uploads/b1761ae7-7b0c-5cb5-a053-96fb1134c605/20b01e30-Eleven_labs_secret.txt').read()).group()
def call(path,body=None,raw=False):
    r=urllib.request.Request('https://api.elevenlabs.io'+path,data=json.dumps(body).encode() if body else None,headers={'xi-api-key':K,'Content-Type':'application/json'})
    try: d=urllib.request.urlopen(r,timeout=90).read(); return d if raw else json.loads(d)
    except urllib.error.HTTPError as e: return {'error':e.code,'msg':e.read()[:300].decode(errors='replace')}
