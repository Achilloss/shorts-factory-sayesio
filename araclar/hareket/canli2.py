# standing men breathe, shift their weight a little and look around: nobody is a statue
CAN_T=[0.,1.]                            # scene time, strength
def CANLI(fig,R):                        # breath, a slow lean from side to side, eyes that wander: on the trunk and head only
    t,k=CAN_T;h=sum(ord(c)*(i+3) for i,c in enumerate(str(getattr(fig,'name','') or fig.a.name)))%97;p=h*.71;w=.92+.16*((h*.37)%1);t=t*w;R=dict(R)
    a=lambda n,v:R.__setitem__(n,tuple(x+k*y for x,y in zip(R.get(n,(0,0,0)),v)))
    b=math.sin(t*2.05+p);s=math.sin(t*1.05+p*.6);g=math.sin(t*.83+p*1.3)+.45*math.sin(t*1.9+p*.4)
    a('spine03',(1.1*b,1.0*s,1.5*s));a('spine01',(.9*b,.8*s,1.2*g));a('neck01',(-.8*b,-.6*s,1.4*g));a('head',(1.4*math.sin(t*1.25+p),-1.0*s,3.6*g));return R
def CANLI_TAK(cls):
    o=cls.pose
    if getattr(o,'canli',0): return
    def pose(self,L,R,*a,**k): return o(self,L,CANLI(self,R),*a,**k)
    pose.canli=1;cls.pose=pose
# support foot stays where it was put down: PH=[(t0,'L'),(t1,'R'),...]; pz(t) poses the man at the origin
class BAS:
    def __init__(s,f,pz,PH,t0,at): s.f,s.pz,s.PH=f,pz,PH;s.S=[];o=np.zeros(2);[s._add(i) for i in range(len(PH))];r=s.off(t0);s.d=np.array(at[:2])-r
    def ft(s,t,d): s.pz(t);return BP(s.f,'toe2-1.'+d,'head')[:2]*.6+BP(s.f,'foot.'+d,'head')[:2]*.4
    def _add(s,i):
        t,d=s.PH[i];r=np.zeros(2) if i==0 else s.S[-1][2]+s.S[-1][3]-s.ft(t,s.S[-1][1]);s.S.append((t,d,r,s.ft(t,d)))
    def off(s,t):
        k=[q for q in s.S if q[0]<=t] or s.S[:1];_,d,r,p=k[-1];return r+p-s.ft(max(t,s.S[0][0]),d)
    def __call__(s,t): r=s.off(t)+s.d;return r      # leaves the man posed at the origin; add r to his location
def yer_el(f):                          # hands never go below the grass
    for sd in 'LR':
        w=BP(f,'wrist.'+sd,'head');h=BP(f,'finger3-1.'+sd,'head')
        if w[2]<.035 or h[2]<.018: v=h-w;v[2]=max(v[2],-.012);IK(f,sd,(w[0],w[1],max(w[2],.036)),v/np.linalg.norm(v),1.)
# eyelids: everybody blinks now and then, each in his own rhythm
KIRP_=[]
def KIRP_TAK(cls):
    o=cls.__init__
    if getattr(o,'canli',0): return
    d=tolist(target('expression/units/caucasian/eye-left-closure')+target('expression/units/caucasian/eye-right-closure'))
    def ini(self,ob,*a,**k):
        o(self,ob,*a,**k)
        try:
            for q in ('body','lash','lashes'):
                b=ob.get(q);b=b[0] if isinstance(b,tuple) else b
                if b is None or len(b.data.vertices)!=13380: continue
                if not b.data.shape_keys: b.shape_key_add(name='Basis')
                k_=b.shape_key_add(name='kirp');n=13380;c=np.empty(n*3,np.float32);b.data.vertices.foreach_get('co',c);k_.data.foreach_set('co',(c.reshape(-1,3)+d[:n]).astype(np.float32).ravel());h=sum(ord(x)*(i+3) for i,x in enumerate(ob['arm'].name))%89;KIRP_.append((k_,h))
        except Exception as e: print('KIRP YOK',ob['arm'].name,e)
    ini.canli=1;cls.__init__=ini
def KIRP(t):
    for k,h in KIRP_:
        P=2.7+(h%17)*.09;u=(t+h*.37)%P;v=ss(u,0,.075)*(1-ss(u,.115,.27));u2=(t+h*.37)%(P*3)-P*1.0-.36;v=max(v,ss(u2,0,.07)*(1-ss(u2,.10,.24))) if h%3==0 else v
        if A_.get('kirp'): v=float(A_['kirp'])
        if abs(k.value-v)>1e-4: k.value=v
