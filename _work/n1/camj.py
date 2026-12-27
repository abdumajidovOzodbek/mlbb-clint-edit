import sys; sys.path.insert(0,'/tmp/claude-0/s/865274369941/scratchpad/n1/b')
from lib import *
for b in('fight','pose1','pose2'):
    bpy.ops.wm.open_mainfile(filepath=R0+f'bl/{b}.blend'); s=bpy.context.scene; c=s.camera; F={(q.data_path,q.array_index):q for q in fcs(c)}; ev=lambda p,n,f:np.array([F[p,i].evaluate(f) for i in range(n)])
    R=[]
    for f in range(0,s.frame_end):
        a,z=f-.3,f+.3; qa,qz=ev('rotation_quaternion',4,a),ev('rotation_quaternion',4,z); an=2*math.degrees(math.acos(min(1,abs(np.dot(qa,qz)/np.linalg.norm(qa)/np.linalg.norm(qz))))); R.append((round(an+np.linalg.norm(ev('location',3,z)-ev('location',3,a))*6,1),f))
    print('T',b,'camera move inside one frame, worst:',sorted(R)[-7:],'median',sorted(R)[len(R)//2][0])
