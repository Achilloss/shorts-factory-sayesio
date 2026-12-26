# real recorded movement on our players: every bone follows the recorded person, feet keep to the grass
import numpy as np,math
from mathutils import Vector,Matrix
LB={'upperleg01':('femur','tibia'),'lowerleg01':('tibia','foot'),'upperarm01':('humerus','radius'),'lowerarm01':('radius','hand')}
def unit(v): return v/max(1e-9,np.linalg.norm(v))
class Mo:
    def __init__(s,m,flip=False,sm=1):
        s.m=m;s.P={k:v.copy() for k,v in m['P'].items()};s.R={k:v.copy() for k,v in m['R'].items()};s.dt=m['dt'];s.F=m['F']
        if flip:            # mirror left/right
            X=np.diag([-1,1,1.]);sw=lambda n:('r'+n[1:] if n[0]=='l' else 'l'+n[1:]) if n[0] in'lr' and n not in('lowerback','lowerneck','root','lowerneck_end') else n
            s.P={sw(k):v@X for k,v in s.P.items()};s.R={sw(k):X@v@X for k,v in s.R.items()}
        s.leg=np.linalg.norm(s.P['ltibia'][0]-s.P['lfoot'][0])+np.linalg.norm(s.P['lfemur'][0]-s.P['ltibia'][0]);s.fl=np.percentile(np.minimum(s.P['ltoes'][:,2],s.P['rtoes'][:,2]),3)
    def at(s,f):
        f=min(max(f,0),s.F-1.001);i=int(f);u=f-i;P={k:v[i]*(1-u)+v[i+1]*u for k,v in s.P.items()}
        def rm(k): a=s.R[k][i]*(1-u)+s.R[k][i+1]*u;U,_,V=np.linalg.svd(a);return U@V
        return P,{k:rm(k) for k in('root' if 'root' in s.R else 'hip','lowerback','thorax','lowerneck','head','lhand','rhand','lfoot','rfoot')}
def setpose(fig,mo,f,org=(0,0),yaw=0.,at0=(0,0),finger=30,face=None):
    """org: recording xy that lands on at0; yaw turns the whole recording"""
    P,R=mo.at(f);J=fig.ob['J'];hd=lambda b:np.array(J[b+'____head'][:]);Z=np.array(Matrix.Rotation(yaw,3,'Z'));k=(np.linalg.norm(hd('upperleg01.L')-hd('lowerleg01.L'))+np.linalg.norm(hd('lowerleg01.L')-hd('foot.L')))/mo.leg
    root=R.get('root',R.get('hip'));M3=lambda a:Matrix((Z@a).tolist());G={}
    lb={};tor={'spine05':(root,R['lowerback'],.5),'spine04':(R['lowerback'],)*2+(0,),'spine03':(R['lowerback'],R['thorax'],.5),'spine02':(R['thorax'],)*2+(0,),'spine01':(R['thorax'],)*2+(0,),'neck01':(R['thorax'],R['head'],.4),'neck02':(R['thorax'],R['head'],.6),'neck03':(R['thorax'],R['head'],.8),'head':(R['head'],)*2+(0,)}
    for n in fig.order:
        p=fig.par[n];gp=G.get(p,M3(root) if p is None else Matrix.Identity(3));b=n.split('.')[0];d=n.split('.')[-1].lower()
        if n in('root',) or p is None: g=M3(root)
        elif b.startswith('pelvis'): g=M3(root)
        elif b in tor: a,c,u=tor[b];q=M3(a).to_quaternion().slerp(M3(c).to_quaternion(),u);g=q.to_matrix()
        elif b in LB:
            a,c=LB[b];t=Vector((Z@unit(P[d+c]-P[d+a])).tolist());r=gp@fig.dir[n];g=r.rotation_difference(t).to_matrix()@gp
        elif b=='foot': t=Vector((Z@unit(P[d+'toes']-P[d+'foot'])).tolist());r=gp@fig.dir[n];g=r.rotation_difference(t).to_matrix()@gp
        elif b=='wrist': g=gp
        elif b.startswith('finger') and b[6] in '2345' : s=1 if d=='l' else -1;g=gp@Matrix.Rotation(math.radians(s*finger*(.6 if b.endswith('-1') else 1)),3,'Y')
        else: g=gp
        G[n]=g;pb=fig.a.pose.bones[n];pb.rotation_mode='QUATERNION';dl=gp.inverted()@g if p else g;pb.rotation_quaternion=(fig.rm[n].inverted()@dl@fig.rm[n]).to_quaternion()
    a=fig.a;a.rotation_mode='XYZ';a.rotation_euler=(0,0,0);a.location=(0,0,0);import bpy;bpy.context.view_layer.update()
    H=lambda n:np.array((a.matrix_world@a.pose.bones[n].head)[:]);hip=(H('upperleg01.L')+H('upperleg01.R'))/2;rec=(P['lfemur']+P['rfemur'])/2;w=Z@((rec-np.array([org[0],org[1],mo.fl]))*k);a.location=Vector((w[0]+at0[0]-hip[0],w[1]+at0[1]-hip[1],w[2]-hip[2]));bpy.context.view_layer.update()
    lo=min((a.matrix_world@a.pose.bones[n].tail)[2] for n in('toe2-1.L','toe2-1.R','toe1-1.L','toe1-1.R') if n in a.pose.bones);fig.low=lo
    return k
