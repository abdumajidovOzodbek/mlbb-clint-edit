import re,json,urllib.request,sys,concurrent.futures as C
k=re.search(r'sk_[0-9a-zA-Z]+',open(sys.argv[1]).read()).group(0); o='/tmp/claude-0/s/865274369941/scratchpad/n1/sfx/'
S={'slam':('Massive cinematic ground slam impact, giant sword smashing stone, deep sub bass boom with debris, no music',2.5),
'hit':('Huge anime finishing blow impact, explosive metallic sword strike with deep punch and shockwave tail, no music',2.2),
'clash1':('Single sharp sword clash, heavy metal on metal, bright ring, close, dry',.9),'clash2':('Single heavy greatsword clang against blade, sparks, punchy, dry',.9),
'swing':('Fast heavy sword swing whoosh, single, airy and powerful',.7),'whoosh':('Fast cinematic camera whoosh transition, deep air rush, single pass by',.9),
'suck':('Short reverse suction riser building into a cut, cinematic, no music',1.0),'thunder':('Close thunder crack lightning strike with rumbling tail',3.0),
'zap':('Short electric lightning zap strike, sharp and bright',.8),'rumble':('Low storm wind with distant thunder rumble ambience',6.0),
'wall':('Body crashing hard into a stone wall, rubble cracking and falling, heavy',1.8),'slowmo':('Slow motion time slowing down effect, deep pitch down whoosh, no music',1.8),'glitch':('Tiny digital glitch tick, very short',.5)}
def g(x):
    n,(p,d)=x; r=urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128',json.dumps({'text':p,'duration_seconds':d,'prompt_influence':.45}).encode(),{'xi-api-key':k,'Content-Type':'application/json'})
    try: b=urllib.request.urlopen(r,timeout=90).read(); open(o+n+'.mp3','wb').write(b); return n,len(b)
    except urllib.error.HTTPError as e: return n,e.code,e.read()[:200]
with C.ThreadPoolExecutor(3) as ex: [print(r) for r in ex.map(g,S.items())]
