# physics check before a long render: cd epN; python ../hareket/fizik.py scene.py SHOT
# reports: feet sliding, bodies in or above the ground, impossible limb speed, falls faster than gravity, ball changing its path with nobody near, men inside each other, frozen men
import sys,json,time;SRC,SH_=sys.argv[1:3];t0_=time.time();TS_J=json.load(open('hot/ts.json'))[SH_]
s=open(SRC).read();s=s[:s.index('# bake keys on every frame')];s=s.replace("exec(open('extras.py').read());EXL=extras_make","exec(open('extras.py').read());EXL=[] and extras_make")
sys.argv=['x','shot='+SH_,'key='+SH_,'ts=hot/ts.json','light=day',f'f=0-{len(TS_J)-1}','out=t/kay','res=90x160','spp=1','th=1','mb=0','dev=1'];GG={'__name__':'__main__'};exec(compile(s,SRC,'exec'),GG)
import numpy as np,bpy;from mathutils import Vector
apply=GG['apply'];sc=GG['sc'];B=GG['B'];CAM=GG['CAM'];SHT=GG['shot'];SETS_=GG.get('SETS',())
from bpy_extras.object_utils import world_to_camera_view as wcv
# scene time runs evenly at 1/48 s inside every unbroken piece of the edit
PC=[];a=0
for i in range(1,len(TS_J)+1):
    if i==len(TS_J) or TS_J[i]<=TS_J[i-1] or TS_J[i]-TS_J[i-1]>3.5: PC.append((TS_J[a],TS_J[i-1]));a=i
RD={'foot.L':.072,'foot.R':.072,'toe2-1.L':.02,'toe2-1.R':.02,'lowerleg01.L':.06,'lowerleg01.R':.06,'upperleg01.L':.11,'upperleg01.R':.11,'upperarm01.L':.075,'upperarm01.R':.075,'head':.09,'spine02':.12,'wrist.L':.025,'wrist.R':.025,'lowerarm01.L':.04,'lowerarm01.R':.04};NN=list(RD);RR=np.array([RD[n] for n in NN]);IX={n:i for i,n in enumerate(NN)}
F=[o for o in sc.objects if o.type=='ARMATURE' and 'upperleg01.L' in o.pose.bones];OUT=[]
def nm(o): return next((c.name for c in o.children if c.type=='MESH'),o.name)+'/'+o.name
def rep(kind,who,fr,val): OUT.append((kind,who,round(min(fr),1),round(max(fr),1),val))
def runs(m):
    r=[];a=None
    for i,x in enumerate(list(m)+[False]):
        if x and a is None: a=i
        if not x and a is not None: r.append((a,i-1));a=None
    return r
for f0_,f1_ in PC:
    fs=np.arange(f0_,f1_+.01,.5);dt=.5/24;n=len(fs)
    if n<8: continue
    D={o.name:[] for o in F};V={o.name:[] for o in F};BL=[]
    for f in fs:
        apply(float(f));bpy.context.view_layer.update()
        for o in F:
            m=o.matrix_world;D[o.name].append([(m@o.pose.bones[k].head)[:] for k in NN]);q=wcv(sc,CAM,Vector(D[o.name][-1][IX['spine02']]));V[o.name].append(-.25<q.x<1.25 and -.3<q.y<1.3 and q.z>0)
        BL.append(B.matrix_world.translation[:])
    BL=np.array(BL)
    for o in F:
        P=np.array(D[o.name]);vis=np.array(V[o.name]);w=o.name
        if np.abs(P).max()>400 or not vis.any(): continue
        if SHT in SETS_: continue
        z=P[...,2]-RR;low=z.min(1);hands=[IX[k] for k in('wrist.L','wrist.R')]
        for a,b in runs((low<-.035)&vis):
            if b-a>=2: k=z[a:b+1].min(0).argmin();rep('YERE GOMULU',w,fs[[a,b]],f'{NN[k]} {low[a:b+1].min()*100:.0f} cm')
        hl=np.minimum(P[:,IX['foot.L'],2],P[:,IX['foot.R'],2]);hs=np.r_[np.linalg.norm(np.diff((P[:,IX['upperleg01.L'],:2]+P[:,IX['upperleg01.R'],:2])/2,axis=0),axis=1)/dt,0]
        for a,b in runs((hl>.125)&(low<.05)&(hs<.5)&vis):
            if (b-a)*dt>.35: rep('PARMAK UCUNDA',w,fs[[a,b]],f'{(b-a)*dt:.1f} s, topuk {hl[a:b+1].max()*100:.0f} cm')
        for a,b in runs((low>.05)&vis):
            T_=(b-a+1)*dt;h=low[a:b+1].max()
            if T_>.12 and h<9.8*T_*T_/8*.45 or T_>.75: rep('HAVADA ASILI',w,fs[[a,b]],f'{h*100:.0f} cm, {T_:.2f} s')
        v=np.linalg.norm(np.diff(P[...,:2],axis=0),axis=2)/dt
        for d in 'LR':
            t_=IX['toe2-1.'+d];h_=IX['foot.'+d];sup=(z[:-1,t_]<.03)&(z[1:,t_]<.03)&(z[:-1,h_]<.05)&(z[1:,h_]<.05)&vis[:-1];sl=np.minimum(v[:,t_],v[:,h_])
            for a,b in runs(sup&(sl>.55)):
                dist=sl[a:b+1].sum()*dt
                if dist>.10: rep('AYAK KAYIYOR',w,fs[[a,b]],f'{d} {dist*100:.0f} cm')
        for a_,b_ in(('upperleg01','lowerleg01'),('lowerleg01','foot'),('upperarm01','lowerarm01'),('lowerarm01','wrist'),('spine02','head')):
            for d in(('.L','.R') if a_!='spine02' else ('',)):
                u=P[:,IX[b_+d]]-P[:,IX[a_+d]];u/=np.linalg.norm(u,axis=1)[:,None];an=np.degrees(np.arccos(np.clip((u[1:]*u[:-1]).sum(1),-1,1)))/dt
                for a,b in runs((an>(2300 if 'spine' not in a_ else 1300))&vis[1:]): rep('SICRAMA',w,fs[[a,b+1]],f'{a_}{d} {an[a:b+1].max():.0f} derece/s')
        hp=(P[:,IX['upperleg01.L']]+P[:,IX['upperleg01.R']])/2;k=4
        if n>2*k+2:
            ac=(hp[2*k:,2]-2*hp[k:-k,2]+hp[:-2*k,2])/(k*dt)**2;hv=np.linalg.norm(hp[k:]-hp[:-k],axis=1)/(k*dt)
            for a,b in runs((ac<-19)&vis[k:-k]): rep('COK HIZLI DUSUS',w,fs[[a+k,b+k]],f'{ac[a:b+1].min():.0f} m/s2')
            for a,b in runs(hv>10.5): rep('COK HIZLI',w,fs[[a,b+k]],f'{hv[a:b+1].max():.1f} m/s')
        mv=np.linalg.norm(np.diff(P-hp[:,None],axis=0),axis=2).sum(1)
        for a,b in runs((mv<.0015)&vis[:-1]):
            if (b-a)*dt>.6: rep('DONMUS',w,fs[[a,b]],f'{(b-a)*dt:.1f} s')
        for o2 in F:
            if o2.name<=o.name: continue
            Q=np.array(D[o2.name]);d=np.linalg.norm(P[:,IX['spine02']]-Q[:,IX['spine02']],axis=1)
            for a,b in runs((d<.24)&vis): rep('IC ICE',w+'+'+o2.name,fs[[a,b]],f'{d[a:b+1].min()*100:.0f} cm')
    if np.abs(BL).max()<200:
        vb=np.diff(BL,axis=0)/dt;dv=np.diff(vb,axis=0);dv[:,2]+=9.8*dt*(BL[1:-1,2]>.14);J_=np.linalg.norm(dv,axis=1)
        A_l=np.stack([np.array(D[o.name]) for o in F if np.abs(np.array(D[o.name])).max()<400] or [np.full((n,len(NN),3),99.)])
        for i in np.where(J_>2.6)[0]:
            p=BL[i+1];near=np.linalg.norm(A_l[:,max(0,i-1):i+4]-p,axis=3).min();net=abs(p[1])<3 and abs(p[0])<4.2
            if near>.50 and p[2]>.20 and not net: rep('TOP KENDI DONDU',f'z={p[2]:.1f} yakin={near:.2f}m',[fs[i+1]],f'{J_[i]:.1f} m/s')
        if BL[:,2].min()<.09: rep('TOP GOMULU','',[fs[BL[:,2].argmin()]],f'{BL[:,2].min():.2f}')
M={}
for k,w,a,b,v in OUT: M.setdefault((k,w),[]).append((a,b,v))
for (k,w),L in sorted(M.items()): print('FIZIK',SH_,k,w,' | '.join(f'{a}-{b} {v}' for a,b,v in L[:4]),f'(+{len(L)-4})' if len(L)>4 else '',flush=True)
print('BITTI',SH_,len(TS_J),'sorun',len(M),round(time.time()-t0_),'s',flush=True)
