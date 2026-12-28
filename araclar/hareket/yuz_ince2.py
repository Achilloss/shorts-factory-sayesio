# clipped sides and trimmed beards are painted into the skin as stubble, longer beards get short strands that stay close to the jaw
import inspect as _in
exec(_in.getsource(gelled).replace('def gelled','def gelled2').replace('r.uniform(.002,.010,len(q))','r.uniform(.0006,.0030,len(q))'),globals())
from mathutils import Vector;_CUR=[None]
def _jaw(ob,P,s=0.):
    e=face_marks(ob)['eye'];zl=face_marks(ob)['mouth'][2];x,yy,zz=np.abs(P[:,0]),P[:,1]-e[1],P[:,2];up=np.interp(x,[0,.022,.030,.045,.058,.075],[zl+.019,zl+.016,zl+.002,zl+.002,zl+.014,zl+.046])
    return np.clip((up-zz)/.007+.5,0,1)*np.clip((zz-zl+.060)/.014,0,1)*np.clip((.072-yy)/.012,0,1)*np.clip((np.abs(zz-zl)-.0068)/.002+(x>.026)*9,0,1)*(yy>-.05)
_fadeI=fade
def fade(ob,sc,col,reach=.011):
    _fadeI(ob,sc,col,reach);Y=_CUR[0]
    if not Y: return
    st=Y['hair'] or {};a=ob['body'].data.attributes['hf'];n=len(a.data);f=np.zeros(n);a.data.foreach_get('value',f);c=np.array([v.co[:] for v in ob['body'].data.vertices]);e=face_marks(ob)['eye']
    if st.get('k')=='fade':
        s0=scalp(ob,front=st.get('front',0.),side=0);g=np.zeros(n);hd=c[:,2]>e[2]-.10
        for d in np.linspace(-.004,.010,12): g[hd]+=s0(c[hd]+np.array([0,0,d]))/12
        ear=np.zeros(n);b=ob['bvh']
        for i in np.nonzero((g>0)&(np.abs(c[:,0])>.045))[0]:
            s=1. if c[i,0]>0 else -1.;h=b.ray_cast(Vector((s*.02,c[i,1],c[i,2])),Vector((s,0,0)))
            if h[0] is not None and abs(c[i,0])>abs(h[0][0])+.003: g[i]=0
        f=np.maximum(f,g*np.interp(c[:,2]-e[2],[-.06,.0,.03,.055],[.20,.30,.42,.75])*st.get('sp',1.))
    if st.get('k')=='bald':
        s0=scalp(ob,front=st.get('front',0.),side=0);g=np.zeros(n);hd=c[:,2]>e[2]-.10
        for d in np.linspace(-.004,.010,12): g[hd]+=s0(c[hd]+np.array([0,0,d]))/12
        g[(np.abs(c[:,0])>.066)&(c[:,2]<e[2]+.03)]=0;f=g*st.get('sp',.22)
    if Y['beard']: f=np.maximum(f,_jaw(ob,c)*(c[:,2]>e[2]-.17)*float(np.interp(Y['beard'],[.002,.005,.009,.014],[.20,.27,.34,.46])))
    a.data.foreach_set('value',f.astype(np.float32))
def beard(ob,col,q=1.,L=.016,full=True):
    if L<.005: return
    zl=face_marks(ob)['mouth'][2];ln=lambda P:np.interp(P[:,2],[zl-.055,zl-.03,zl+.01,zl+.05],[1.1,1.,.65,.35])*L*.75
    def cb(P): d=np.zeros_like(P);d[:,2]=-1;d[:,1]=-.10;d[:,0]=np.sign(P[:,0])*.05;return d
    gelled2(ob,lambda P:_jaw(ob,P)>.55,int(9000*max(q,.2)*(.5+L*70)),ln,cb,hairmat(col,.5),wave=.12,lift=.35,rad=.00006/np.sqrt(max(q,.15)),k=6,jit=.18,name='beard')
_C4I=C4
def C4(who,*a,**k): _CUR[0]=YUZ.get(who);r=_C4I(who,*a,**k);_CUR[0]=None;return r
_hairI=_hair
def _hair(ob,hm,q,st,col):               # short faded sides with a longer top, brushed up, forward or aside
    if st.get('k')=='bald': return lambda P:np.zeros(len(P),bool)
    if st.get('k')!='fade': return _hairI(ob,hm,q,st,col)
    e=face_marks(ob)['eye'];L=st.get('L',1.);fr=st.get('front',0.);s0=scalp(ob,front=fr,side=0);lo=st.get('lo',.052);z=lambda P:P[:,2]-e[2];y=lambda P:P[:,1]-e[1];S=st.get('part',0)
    # sides and nape: a dark shadow of stubble
    dn=lambda P:np.stack([0*z(P),.25+0*z(P),-1+0*z(P)],1)
    drape(ob,lambda P:s0(P)&(z(P)<lo+.018),int(12000*q*st.get('sd',1.)),lambda P:np.interp(z(P),[-.05,.0,lo-.02,lo+.02],[.0010,.0014,.0024,.0075])*st.get('sl',1.),dn,hm,rad=.00006/np.sqrt(max(q,.1)),k=5,lift=.7,vol=.0008,jit=.2,seed=9)
    top=lambda P:s0(P)&(z(P)>lo-.010+.020*np.clip((y(P)-.12)/.06,0,1))
    ln=lambda P:np.interp(z(P),[lo-.01,lo+.012,lo+.035,.115],[.006,.015,.028,.034])*L*(1+st.get('q',.0)*np.clip(1-y(P)/.06,0,1))
    def cb(P): d=np.zeros_like(P);t=np.clip((z(P)-lo)/.04,0,1);d[:,1]=st.get('dir',.3)*t;d[:,2]=-.55*(1-t)+st.get('up',.35)*t;d[:,0]=np.clip(P[:,0]*4,-.3,.3)*(1-abs(S))+S*.8*t;return d
    drape(ob,top,int(17000*q*st.get('d',2.)),ln,cb,hm,g=.45,lift=st.get('lift',1.1),wave=st.get('w',.08),jit=.16,vol=.007*st.get('v',1.),rad=.000085/np.sqrt(max(q,.1)))
    return top
_yz=yuz
def yuzk(w,f,*a,**k): _yz(w,{n:min(.95,v*1.75) for n,v in f.items()},*a,**k)     # stronger differences, so that the men can be told apart from the stands
_underI=under
def under(ob,sc,*a,**k):                 # nothing under a shaved head
    return _underI(ob,sc,*a,**k) if np.any(sc(ob['co'][:13380])) else None
