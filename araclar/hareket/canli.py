# standing men breathe, shift their weight a little and look around: nobody is a statue
_st0=stand
def stand(fig,t,loc,head,look_=(0,0,0),arms=0,ph=0,sad=0):
    q=grab(fig,lambda:_st0(fig,t,loc,head,look_,arms,ph,sad));R=dict(q['R']);p=ph*2.1+loc[0]*1.7;b=math.sin(t*1.9+p);a=lambda n,v:R.__setitem__(n,tuple(x+y for x,y in zip(R.get(n,(0,0,0)),v)))
    a('spine03',(.9*b,0,1.1*math.sin(t*.9+p)));a('spine01',(.6*b,0,.8*math.sin(t*.9+p)));a('neck01',(-.6*b,0,0));a('head',(1.1*math.sin(t*1.25+p),0,3.2*math.sin(t*.8+p*.7)))
    L=dict(q['L'])
    for d,x in(('L',1),('R',-1)): v=L['lowerarm01.'+d];L['lowerarm01.'+d]=(v[0]+.02*math.sin(t*1.4+p+x),v[1]-.03*b,v[2])
    fig.pose(L,R,q['loc'],q['head'],z=q['z'])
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
