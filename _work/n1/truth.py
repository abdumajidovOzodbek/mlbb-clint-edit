import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *; from gltf import G
Y=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1.]])
for n,ac in(('lapu','attack1_1'),('martis','attack1'),('sun','fight_idle')):
    g=G(R0+f'mdl/{n}.glb'); h=Hero(n); mv={g.name[c[0]] for c in g.an[ac] if np.ptp(c[3],axis=0).max()>1e-3}
    print('T',n,ac,'glb channels nodes',len({c[0] for c in g.an[ac]}),'moving',len(mv),'mine',len({k[0] for k in h.curves(ac)}),'keyframes glb',len(g.an[ac][0][2]),'dt',np.diff(g.an[ac][0][2])[:4].round(4),'dur glb',round(float(g.an[ac][0][2][-1]),3),'mine',round(h.dur(ac),3))
    for t in(0,.27):
        W=g.world(ac,t); M=h.fk(h.sample(ac,t)); A=np.array(h.arm.matrix_basis); e=[]
        for b in h.bn:
            if b in W: X=Y@W[b]; Z=A@np.array(M[b]); e.append((round(float(np.linalg.norm(X[:3,3]-Z[:3,3])),3),b,round(float(np.abs(X[:3,:3]/np.linalg.norm(X[:3,:3],axis=0)-Z[:3,:3]/np.linalg.norm(Z[:3,:3],axis=0)).max()),2)))
        e.sort(reverse=True); print('T   t',t,'bones wrong >0.03:',sum(x[0]>.03 for x in e),e[:8],'rot wrong',sum(x[2]>.05 for x in e),'parentless',[b.name for b in h.bones if b.parent is None])
