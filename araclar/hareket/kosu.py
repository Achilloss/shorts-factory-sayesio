# natural movement for scene files: run() and strike() now come from recordings of real people (same arguments as before)
import sys as _s;_s.path.insert(0,'/tmp/claude-0/s/115379917798/scratchpad/hareket')
import pickle as _pk,bvh as _bvh,glob as _gl
_CY=_pk.load(open('/tmp/claude-0/s/115379917798/scratchpad/hareket/dongu.pkl','rb'));_CN=('127_07','102_05','09_01')
run_old=run;strike_old=strike;_ZC={}
def _hz(fig):
    J=fig.ob['J'];h=lambda b:np.array(J[b+'____head'][:]);a,b,c,d=(h(q+'.L') for q in('upperleg01','lowerleg01','foot','toe2-1'));return np.linalg.norm(a-b),np.linalg.norm(b-c),np.linalg.norm(c-d),a[2],c[2],d[2]
def _drop(L,H):                       # hip height that puts the lowest boot on the grass
    l1,l2,l3,_,az,tz=H;m=-9
    for d in 'LR':
        k=-(l1*L['upperleg01.'+d][2]+l2*L['lowerleg01.'+d][2]);m=max(m,k+az,k-l3*L['foot.'+d][2]+tz)
    return m
def _cyc(c,u):
    f=(u%1)*48;i=int(f)%48;w=f-int(f);j=(i+1)%48;C=_CY[c];g=lambda k:C[k][i]*(1-w)+C[k][j]*w
    return {k:unitv(g(k)) for k in C if '.' in k},{k:float(g(k)[0]) for k in('z','lean','tw')}
unitv=lambda v:v/np.linalg.norm(v)
def run(fig,ph,loc,head=0,lean=14,amp=1,look_=(0,0,0),bob=.05):
    who=sum(map(ord,str(getattr(fig,'ob',{}).get('name',fig.a.name)))) if hasattr(fig,'a') else 0;c=_CN[0] if lean>=15 else _CN[who%2];u=ph/(2*pi);L,Q=_cyc(c,u);C=_CY[c]
    if amp<.98:                       # an easier jog: the same stride, smaller
        for k in L:
            m=unitv(C[k].mean(0));L[k]=unitv(m+(L[k]-m)*amp)
    sw=.6+.08*(who%4)                 # nobody swings the arms alike
    H=_hz(fig);key=(c,round(amp,1),fig.a.name)
    if key not in _ZC:
        v=[]
        for i in range(48):
            l,q=_cyc(c,i/48);l={k:unitv(unitv(C[k].mean(0))*(1-amp)+l[k]*amp) for k in l} if amp<.98 else l;v.append(_drop(l,H)-q['z']*amp)
        _ZC[key]=max(v)
    ln=lean+(Q['lean']-C['lean'].mean())*.8;tw=Q['tw']*amp
    dg=4*math.sin(u*2*pi*2+1);R=fist({'spine05':(-ln*.3,0,0),'spine04':(0,0,tw*.5),'spine03':(-ln*.35,0,0),'spine01':(-ln*.35,0,tw*.5),'neck01':(ln*.4,0,-tw*.5),'head':(ln*.35+look_[0]+dg*.3,look_[1],look_[2]-tw*.4)},38+(who%3)*8)
    fig.pose({k:tuple(v) for k,v in L.items()},R,loc,head,z=Q['z']*amp+_ZC[key]-H[3])
# ---- the strike
def _clip(p,yaw=None):
    m=_bvh.load(_gl.glob('/tmp/claude-0/s/115379917798/scratchpad/hareket/bvh/'+p+'*')[0]);P=m['P'];leg=np.linalg.norm(P['ltibia'][0]-P['lfoot'][0])+np.linalg.norm(P['lfemur'][0]-P['ltibia'][0]);O={}
    for S,l in(('L','l'),('R','r')):
        for n,a,b in(('upperleg01','femur','tibia'),('lowerleg01','tibia','foot'),('foot','foot','toes'),('upperarm01','humerus','radius'),('lowerarm01','radius','wrist'),('wrist','wrist','fingers')): v=P[l+b]-P[l+a];O[n+'.'+S]=v/np.linalg.norm(v,axis=1,keepdims=True)
    hp=(P['lfemur']+P['rfemur'])/2;T0=(P['lhumerus']+P['rhumerus'])/2-hp;sh=P['lhumerus']-P['rhumerus']
    return dict(O=O,hp=hp/leg,toe=P['rtoes']/leg,lean=np.degrees(np.arctan2(-T0[:,1],T0[:,2])),side=np.degrees(np.arctan2(T0[:,0],T0[:,2])),tw=np.degrees(np.arctan2(sh[:,1],sh[:,0])),F=m['F'],leg=leg,hn=P['head'])
_KC=_clip('10_03');_KH=136
def strike(fig,T,x,y,head,look_=(-8,0,0),left=False,runup=True,hold=.55):
    """recorded shot; the ball is struck at T=.33 exactly where the old pose struck it"""
    H=_hz(fig);lg=H[0]+H[1];t=T-.33;t=t if t<hold else hold+(1-math.exp(-(t-hold)*2.2))*.25        # settles instead of freezing
    f=min(max(_KH+t*120,0),_KC['F']-1.001);i=int(f);w=f-i;g=lambda a:a[i]*(1-w)+a[i+1]*w;L={k:tuple(unitv(g(v))) for k,v in _KC['O'].items()}
    tgt=np.array([-.16,-.42+.10]);o=_KC['toe'][_KH][:2]*lg;r=g(_KC['hp'])*lg;l=(r[:2]-o)+tgt
    if left: l=l*np.array([-1,1])
    ca,sa=math.cos(head),math.sin(head);loc=(x+ca*l[0]-sa*l[1],y+sa*l[0]+ca*l[1])
    zc=max(_drop({k:v[_KH-4] for k,v in _KC['O'].items()},H)-_KC['hp'][_KH-4][2]*lg,0) if 0 else _drop({k:v[_KH-6] for k,v in _KC['O'].items()},H)-_KC['hp'][_KH-6][2]*lg
    z=max(r[2]+zc,_drop(L,H)-.004);z=z if t<-.2 else _drop(L,H)
    ln=g(_KC['lean'][:,None])[0];sd=g(_KC['side'][:,None])[0];tw=g(_KC['tw'][:,None])[0]
    R=fist({'spine05':(-ln*.3,sd*.3,tw*.25),'spine03':(-ln*.35,sd*.35,tw*.4),'spine01':(-ln*.35,sd*.35,tw*.35),'neck01':(ln*.25,-sd*.4,-tw*.35),'head':(ln*.25+look_[0],-sd*.4+look_[1],-tw*.45+look_[2])},35)
    fn=lambda:fig.pose(L,R,loc,head,z=z-H[3])
    mir(fig,fn) if left else fn()
# ---- walking (recorded), same arguments as before
stroll_old=stroll;_WK=[c for c in('07_01','08_01','35_01','07_02') if c in _CY]
def stroll(fig,ph,loc,head,sad=1):
    who=sum(map(ord,fig.a.name));c=_WK[who%len(_WK)];L,Q=_cyc(c,ph/(2*pi));H=_hz(fig);tw=Q['tw']
    R=fist({'spine05':(-1,0,0),'spine03':(-3*sad-1,0,tw*.5),'spine01':(-5*sad,0,tw*.5),'neck01':(-10*sad,0,-tw*.5),'head':(-14*sad,0,-tw*.4)},32);fig.pose({k:tuple(v) for k,v in L.items()},R,loc,head,z=_drop(L,H)-H[3])
# ---- dribbling: the ball is nudged by the right boot once every stride, runs ahead, slows on the grass and is met again
def _touch(fig,lean,amp,foot='R'):
    H=_hz(fig);best=None
    for i in range(48):
        c=grab(fig,lambda:run(fig,i/48*2*pi,(0,0),0,lean=lean,amp=amp));L=c['L'];v=sum(np.array(unitv(np.array(L[n+'.'+foot])))*l for n,l in(('upperleg01',H[0]),('lowerleg01',H[1]),('foot',H[2])));z=H[3]+c['z']+v[2];s=-v[1]-2.2*max(0,z-.05)
        if best is None or s>best[0]: best=(s,i/48*2*pi,-v[1],v[0]+(-.10 if foot=='R' else .10))
    return best[1:]
_TC={}
def touch(fig,lean=15,amp=1,foot='R'):   # (stride phase of the touch, reach ahead, reach to the side)
    key=(fig.a.name,round(lean),round(amp,1),foot)
    if key not in _TC: _TC[key]=_touch(fig,lean,amp,foot)
    return _TC[key]
def dribble(fig,t,w,p0,pos,hd,lean=15,amp=1,look_=(-12,0,0),brake=3.2,every=1,side=0,foot='R',tt=None):
    """foot: the boot that plays the ball; tt: a moment at which it is touched (replaces p0)
    w,p0: stride phase = w*t+p0 ; pos(t): runner on the grass ; hd: heading (number or function)"""
    h=hd if callable(hd) else (lambda q:hd);p_,fw,sd=touch(fig,lean,amp,foot);p0=p0 if tt is None else p_-w*tt;per=2*pi*every/w;k=math.floor((t-(p_-p0)/w)/per);ta=(p_-p0)/w+k*per
    def at(q): a=h(q);x,y=pos(q);return np.array([x+math.sin(a)*(fw+.09)+math.cos(a)*(sd+side),y-math.cos(a)*(fw+.09)+math.sin(a)*(sd+side)])
    A,B_=at(ta),at(ta+per);D_=np.linalg.norm(B_-A);u=(t-ta)/per;v0=D_/per+brake*per/2;s=(v0*(u*per)-brake*(u*per)**2/2)/max(D_,1e-6);p=A+(B_-A)*s;d=(B_-A)/max(D_,1e-6)
    run(fig,w*t+p0,tuple(pos(t)),h(t),lean=lean,amp=amp,look_=look_);roll=(k*D_+s*D_)/.112
    return np.array([p[0],p[1],.112]),qrot((-d[1],d[0],0),roll)
# ---- goalkeeper: step, drive off one leg, flight under gravity, landing on the side, up on the elbow
import kaleci as _ka,mpose as _mp
goalkeep_old=goalkeep
class _GK(_ka.Dive):
    def __init__(s,sc,two,mirror,h): s.sc,s.two,s.mi,s.h=sc,two,mirror,h;s.add=np.zeros(3);s.el=0
    def at(s,t):
        P,R_=super().at(t);hp=(P['lfemur']+P['rfemur'])/2
        if s.two>0:                       # near balls: the second hand comes over as well
            w=s.two*float(np.clip((t-.30)/.25,0,1)*np.clip((1.05-t)/.2,0,1))
            for a,b,l in(('humerus','radius',.3),('radius','hand',.27)):
                v=unitv((1-w)*unitv(P['r'+b]-P['r'+a])+w*(unitv(P['l'+b]-P['l'+a])+np.array([0,.12,.20])));P['_'+b]=v*l
            P['rradius']=P['rhumerus']+P.pop('_radius');P['rhand']=P['rradius']+P.pop('_hand')
        if s.el:                          # high ball: the arms point up at it
            w=s.el*float(np.clip((t-.36)/.25,0,1)*np.clip((1.02-t)/.22,0,1))
            for q in 'lr':
                e1=P[q+'radius']-P[q+'humerus'];e2=P[q+'hand']-P[q+'radius'];n1,n2=np.linalg.norm(e1),np.linalg.norm(e2);U=np.array([0,0,w]);P[q+'radius']=P[q+'humerus']+unitv(e1/n1+U)*n1;P[q+'hand']=P[q+'radius']+unitv(e2/n2+U)*n2
        f1=float(np.clip(t/.76,0,1));f1=f1*f1*(3-2*f1);b_=math.sin(pi*(t-.42)/.62)/math.sin(pi*.34/.62) if .42<t<1.04 else 0
        d=np.array([hp[0]*(s.sc-1)+s.add[0]*f1,s.add[1]*f1,s.add[2]*b_]);P={k:v+d for k,v in P.items()}
        if s.mi:
            X=np.diag([-1,1,1.]);sw=lambda n:('r'+n[1:] if n[0]=='l' else 'l'+n[1:]) if n[:2] in('lf','rf','lt','rt','lh','rh','lr','rr') else n;P={sw(k):v@X for k,v in P.items()};R_={k:X@v@X for k,v in R_.items()}
        return P,R_
def goalkeep(k,t,x,y,dx,t0=.40,t1=1.0,amp=1,two=None,ts=None,aim=None):
    """dx: metres and side of the dive, t0..t1 as before; he pushes off after t0, never before the ball is struck; ts/aim: the hand is at the point aim at time ts"""
    ts=ts or t0+.58;D_=_GK(min(1.15,abs(dx)/2.0),(.9 if abs(dx)<1.8 else 0) if two is None else two,dx>0,0);tau=.76+(t-ts)
    if aim is not None:                   # local target: he faces +y, so local = -(world - feet)
        A_=np.array([-(aim[0]-x),-(aim[1]-y),aim[2]])*np.array([-1 if D_.mi else 1,1,1]);mi=D_.mi;D_.mi=False;hz=lambda:D_.at(.76)[0]['lhand']+np.array([.10,-.06,.02])
        D_.el=float(np.clip((A_[2]-.75)*1.1,0,1.1));D_.add=A_-hz();D_.add[2]=float(np.clip(D_.add[2],-.3,.75));D_.mi=mi
    _mp.setpose(k,D_,tau,(0,0),pi,(x,y),finger=8 if tau<1.1 else 24);bpy.context.view_layer.update()
    lo=k.low
    if tau<.45 or tau>1.0:                # boots and body rest on the grass, never under it
        mw=k.a.matrix_world;m=min((mw@k.a.pose.bones[n].head).z-r for n,r in(('foot.L',.075),('foot.R',.075),('toe2-1.L',.02),('toe2-1.R',.02),('upperleg01.L',.12),('upperleg01.R',.12),('spine01',.12),('lowerarm01.L',.05),('lowerarm01.R',.05),('wrist.L',.035),('wrist.R',.035)));k.a.location.z-=min(0,m) if tau>1.0 else m;bpy.context.view_layer.update()
# ---- pace, stride length and leg speed belong together, so feet never skate
def go(fig,t,ph,px,py,head=0,lean=14,look_=(0,0,0),amp=None):
    """px=(x0,vx) py=(y0,vy); ph = stride phase at t=0"""
    v=math.hypot(px[1],py[1]);T_=float(np.interp(v,[1.5,3.5,6.,8.],[.80,.70,.58,.50]));run(fig,ph+2*pi*t/T_,(px[0]+px[1]*t,py[0]+py[1]*t),head,lean=lean,look_=look_,amp=amp or min(1.12,max(.38,v*T_/3.0)))
class _RN(tuple): pass
_RUNP0=lambda f,ph,**kw:(lambda c:(c['L'],c['R'],c['z']))(grab(f,lambda:run(f,ph,(0,0),0,**kw)))
def _runp(f,ph,**kw): L,R,z=_RUNP0(f,ph,**kw);o=_RN((L,R));o.src=(f,ph,kw);o.z=z;return o
def _live(K,t):                       # running keys keep striding between the keys instead of morphing
    i=max([j for j in range(len(K)-1) if K[j][0]<=t],default=0);a,b=K[i],K[i+1];u=min(1,max(0,(t-a[0])/(b[0]-a[0])));p=[a[2][q]*(1-u)+b[2][q]*u for q in(0,1)];K=list(K);d=lambda k:math.hypot(p[0]-k[2][0],p[1]-k[2][1])*2*pi/2.9
    if isinstance(a[1],_RN): f,ph,kw=a[1].src;q=_runp(f,ph+d(a),**kw);K[i]=(a[0],q,a[2],a[3],q.z);K[i+1]=(b[0],q,b[2],b[3],q.z) if isinstance(b[1],_RN) else b
    elif isinstance(b[1],_RN): f,ph,kw=b[1].src;q=_runp(f,ph-d(b),**kw);K[i+1]=(b[0],q,b[2],b[3],q.z)
    return K
_sq2=seqp
def seqp(fig,t,K): return _sq2(fig,t,_live(K,t))
# ---- a ball carried against the right hip while walking
def carry(fig,L,R,loc,head,z=0):
    L=dict(L);R=dict(R);fig.pose(L,R,loc,head,z=z);bpy.context.view_layer.update();mw=fig.a.matrix_world;B_=fig.a.pose.bones;I=mw.inverted();h=lambda n:np.array((I@(mw@B_[n].head))[:]);S=h('upperarm01.R');E0=h('lowerarm01.R');W0=h('wrist.R');hip=h('upperleg01.R')
    c=hip+np.array([-.135,-.03,.20]);w=c+np.array([-.105,-.075,.005]);l1=np.linalg.norm(E0-S);l2=np.linalg.norm(W0-E0);d=w-S;D_=min(np.linalg.norm(d),(l1+l2)*.998);d=d/np.linalg.norm(d);a=(l1*l1-l2*l2+D_*D_)/(2*D_);hh=math.sqrt(max(0,l1*l1-a*a));pole=np.array([-.55,.85,0]);pole=unitv(pole-d*(pole@d));el=S+d*a+pole*hh
    L['upperarm01.R']=tuple(unitv(el-S));L['lowerarm01.R']=tuple(unitv(w-el));L['wrist.R']=tuple(unitv(c+np.array([-.045,-.085,-.10])-w))
    for i in range(2,6):
        for j in(1,2,3): R[f'finger{i}-{j}.R']=(0,-(14 if j==1 else 24),0)
    fig.pose(L,R,loc,head,z=z);bpy.context.view_layer.update();return np.array((fig.a.matrix_world@Vector(c))[:])
