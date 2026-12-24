p='b/edit.py'; t=open(p).read()
def r(a,b):
    global t
    if t.count(a)!=1: print('MISS',t.count(a),a[:90]); return
    t=t.replace(a,b)
r("GB=pch([15.20,15.24,15.50,15.76,16.24,16.72,17.02],[8.97,8.99,9.30,10.16,10.66,11.64,12.02])","GB=pch([15.20,15.24,15.50,15.76,16.23],[8.97,8.99,9.55,10.13,10.64]); GD=pch([16.20,16.217,16.36,16.68,17.02],[11.49,11.51,11.64,11.92,12.20])")
r("GC=pch([16.98,17.33,17.65,18.10],[16.40,16.93,17.22,17.60])","GC=pch([16.98,17.14,17.33,17.65,18.10],[16.33,16.60,16.94,17.22,17.50])")
r("GA,GB,GC=F_(GA),F_(GB),F_(GC)","GA,GB,GC,GD=F_(GA),F_(GB),F_(GC),F_(GD)")
a=t.index("    if t<17.0:                                    # 3 kills"); b=t.index("        if t>17.86: a=sm(")
t=t[:a]+'''    if t<16.995:                                  # 3 kills: explosion + GODLIKE | DOUBLE | TRIPLE, one clean cut between each
        two=t>=16.212; im=gradeg(game(GD if two else GB,t)); p=0
        z=1.06+.05*sm((t-16.2)/.8) if two else 1+1.9*(1-oe((t-15.24)/.32,3.2))
        for b,a in((15.76,.09),(16.217,.10)): p=max(p,a*dec(t,b,.10))
        sh=20*dec(t,15.24,.08)+8*dec(t,15.76,.06)+8*dec(t,16.217,.06)
        im=warp(im,z*(1+p),sh*math.sin(f*2.7),sh*math.cos(f*3.3),c=HB if z<1.2 else (.57,.52))
        if not two: im=radial(im,.40*(1-oe((t-15.24)/.30)),HB,18)
        im=radial(im,.10*dec(t,15.76,.045),HB)
        return np.clip(im*(1+.5*dec(t,15.24,.05)),0,255)
    if t<18.05:   # Gord dies at the top right: start close on him, then open up to the banner and the hero
        im=gradeg(game(GC,t)); u=sm((t-17.36)/.55); im=warp(im,1.40-.30*u+.05*dec(t,17.33,.10),c=(.86-.30*u,.02+.38*u))
        im=radial(im,.10*dec(t,17.33,.05),(.85,.25))
'''+t[b:]
r("three('fight',T,653)","three('fight',T,651)")
open(p,'w').write(t)
p='b/mix.py'; t=open(p).read()
r("put('wall',T3+5.53,-8,pan=.3); put('slowmo',T3+5.75,-12,'start')","put('wall',T3+5.53,-8,pan=.3); put('slowmo',T3+5.70,-13,'start')")
a=t.index("put('thunder',T3+6.38"); b=t.index("# duck the song")
t=t[:a]+'''put('thunder',T3+inv(6.38),-13,rate=.9); put('thunder',T3+inv(7.53),-14); put('whoosh',T3+7.20,-12,rate=.95); put('slam',T3+7.55,-12,rate=1.1)
put('swing',T3+8.62,-13,rate=.8); put('slam',T3+9.02,-10,rate=1.25); put('whoosh',T3+9.10,-9,rate=.9); put('swing',T3+10.68,-8,rate=.95); put('suck',15.22,-8,'end',rate=.8)
put('slam',15.24,-3); put('hit',15.27,-9); put('clash2',15.76,-9); put('clash1',16.22,-8); put('slam',16.22,-13,rate=1.2); put('swing',17.05,-13); put('hit',17.33,-9)
put('swing',18.45,-16,rate=.9); put('swing',19.6,-16,rate=.85); put('swing',20.75,-17,rate=.9); put('clash1',21.5,-20)
put('whoosh',20.285,-9)
put('slam',23.0,-12,rate=.95); put('clash2',23.0,-17); put('whoosh',22.50,-15,rate=.9); put('thunder',22.6,-14,rate=.85)
'''+t[b:]
t=t.replace("import subprocess,numpy as np,wave\n","import subprocess,numpy as np,wave,sys\nsys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b'); from warp import inv\n")
open(p,'w').write(t)
