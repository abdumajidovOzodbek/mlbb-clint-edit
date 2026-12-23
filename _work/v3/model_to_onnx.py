# restricted .pth reader -> ONNX (no torch)
import zipfile,pickle,sys,numpy as np,onnx
from onnx import helper as h,numpy_helper as nh,TensorProto as T
def load(p):
    z=zipfile.ZipFile(p); root=z.namelist()[0].split('/')[0]
    def rebuild(st,off,size,stride,*a):
        d=st; n=int(np.prod(size)); return d[off:off+n].reshape(size)
    class U(pickle.Unpickler):
        def find_class(s,m,n):
            if n=='_rebuild_tensor_v2': return rebuild
            if n=='OrderedDict': 
                from collections import OrderedDict; return OrderedDict
            if n in('FloatStorage','HalfStorage'): return n
            raise ValueError((m,n))
        def persistent_load(s,pid): 
            return np.frombuffer(z.read(f'{root}/data/{pid[2]}'),np.float32 if pid[1]=='FloatStorage' else np.float16)
    return U(z.open(f'{root}/data.pkl')).load()
sd=load(sys.argv[1]); sd=sd.get('params',sd.get('params_ema',sd))
ks=[k for k in sd]; idx=sorted({int(k.split('.')[1]) for k in ks})
init=[];nodes=[];x='in'
def c(n,a): init.append(nh.from_array(np.ascontiguousarray(a,np.float32),n)); return n
for i in idx:
    w=sd[f'body.{i}.weight']; o=f'o{i}'
    if w.ndim==4: nodes.append(h.make_node('Conv',[x,c(f'w{i}',w),c(f'b{i}',sd[f'body.{i}.bias'])],[o],pads=[1]*4))
    else: nodes.append(h.make_node('PRelu',[x,c(f'w{i}',w.reshape(-1,1,1))],[o]))
    x=o
print(len(idx),'layers',sd[f'body.{idx[-1]}.weight'].shape)
nodes+=[h.make_node('DepthToSpace',[x],['ps'],blocksize=4,mode='CRD'),
 h.make_node('Resize',['in','',c('sc',np.array([1,1,4,4]))],['up'],mode='nearest',coordinate_transformation_mode='asymmetric',nearest_mode='floor'),
 h.make_node('Add',['ps','up'],['x4']),h.make_node('AveragePool',['x4'],['out'],kernel_shape=[2,2],strides=[2,2])]
g=h.make_graph(nodes,'g',[h.make_tensor_value_info('in',T.FLOAT,[1,3,'h','w'])],[h.make_tensor_value_info('out',T.FLOAT,[1,3,'H','W'])],init)
m=h.make_model(g,opset_imports=[h.make_opsetid('',17)]);m.ir_version=8;onnx.checker.check_model(m);onnx.save(m,sys.argv[2])
