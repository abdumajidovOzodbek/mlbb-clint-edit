from el import call; from concurrent.futures import ThreadPoolExecutor; import os
V='Cb8NLd0sUB8jI4MW2f9M'; L={'v1':'[low, gravelly, menacing] Six bullets.','v2':'[low, gravelly, menacing] Fourteen kills.','v3':'[whispers, menacing] Too slow.','v4':"[low, cocky, gravelly] Who's next?"}
F={'load':('single revolver bullet cartridge sliding and clicking into a metal cylinder chamber, close-up, crisp metallic, dry',.6),'cock':('revolver hammer cocking, two sharp heavy metal clicks, extreme close-up, cinematic',.8),'spin':('revolver cylinder spinning fast ratchet clicking then snapping shut, close-up',1.2),
 'shot':('huge cinematic revolver gunshot, 44 magnum, deep punchy blast with short echo tail',2.0),'bullet':('slow motion bullet flying past, deep warping whoosh, air ripping, cinematic',1.6),'glass':('large glass window shattering explosively, sharp shards falling, cinematic close-up',1.8),
 'cases':('many brass bullet casings falling and bouncing on a hard concrete floor',2.2),'boom':('deep cinematic sub bass impact hit, trailer braam-free, tight and punchy',1.6)}
def tts(a):
    n,j=a; p=f'el/raw_{n}_{j}.mp3'
    if os.path.exists(p): return p
    d=call(f'/v1/text-to-speech/{V}?output_format=mp3_44100_128',{'text':L[n],'model_id':'eleven_v3','seed':100+j,'voice_settings':{'stability':.5 if j else 0.0,'similarity_boost':.8}},True)
    if isinstance(d,dict): return n,d
    open(p,'wb').write(d); return p
def sfx(a):
    n,j=a; p=f'el/raw_{n}_{j}.mp3'
    if os.path.exists(p): return p
    d=call('/v1/sound-generation',{'text':F[n][0],'duration_seconds':F[n][1],'prompt_influence':.55},True)
    if isinstance(d,dict): return n,d
    open(p,'wb').write(d); return p
with ThreadPoolExecutor(3) as ex: print(list(ex.map(tts,[(n,j) for n in L for j in(0,1,2)]))); print(list(ex.map(sfx,[(n,j) for n in F for j in(0,1)])))
