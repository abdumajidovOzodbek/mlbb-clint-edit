# truth from the .glb: world matrix of any node at any time of any animation
import json,struct,numpy as np
def q2m(q):
    x,y,z,w=q/np.linalg.norm(q); return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
class G:
    def __init__(s,p):
        f=open(p,'rb'); f.read(12); n,_=struct.unpack('<II',f.read(8)); s.J=json.loads(f.read(n)); n,_=struct.unpack('<II',f.read(8)); s.B=f.read(n); s.N=s.J['nodes']; s.name=[x.get('name','') for x in s.N]; s.par={c:i for i,x in enumerate(s.N) for c in x.get('children',[])}; s.an={}
        for a in s.J['animations']:
            s.an[a['name']]=[(c['target']['node'],c['target']['path'],s.acc(a['samplers'][c['sampler']]['input']).ravel(),s.acc(a['samplers'][c['sampler']]['output'])) for c in a['channels']]
    def acc(s,i):
        a=s.J['accessors'][i]; v=s.J['bufferViews'][a['bufferView']]; k={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]; T={5126:np.float32,5123:np.uint16,5122:np.int16,5121:np.uint8,5120:np.int8}[a['componentType']]; st=v.get('byteStride') or k*T().itemsize
        o=v.get('byteOffset',0)+a.get('byteOffset',0); assert st==k*T().itemsize; x=np.frombuffer(s.B,T,a['count']*k,o).reshape(-1,k).astype(float)
        if a.get('normalized'): x=np.maximum(x/{5122:32767,5123:65535,5120:127,5121:255}[a['componentType']],-1)
        return x
    def world(s,an,t):
        L=[[np.array(x.get('translation',[0,0,0]),float),np.array(x.get('rotation',[0,0,0,1]),float),np.array(x.get('scale',[1,1,1]),float)] for x in s.N]
        for n,p,ti,v in s.an[an]:
            k=int(np.clip(np.searchsorted(ti,t)-1,0,max(0,len(ti)-2))); 
            if len(ti)<2: val=v[0]
            else:
                a=float(np.clip((t-ti[k])/(ti[k+1]-ti[k]),0,1)); b=v[k+1]; 
                if p=='rotation' and v[k]@b<0: b=-b
                val=v[k]*(1-a)+b*a
            L[n][{'translation':0,'rotation':1,'scale':2}.get(p,2)]=val
        W={}
        def w(i):
            if i in W: return W[i]
            x=s.N[i]; M=np.eye(4)
            if 'matrix' in x: M=np.array(x['matrix']).reshape(4,4).T
            else: M[:3,:3]=q2m(L[i][1])*L[i][2]; M[:3,3]=L[i][0]
            W[i]=(w(s.par[i])@M if i in s.par else M); return W[i]
        return {s.name[i]:w(i) for i in range(len(s.N))}
