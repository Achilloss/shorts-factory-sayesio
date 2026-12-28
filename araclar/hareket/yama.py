import re,sys,math
p=sys.argv[1];s=open(p).read()
def one(a,b,n=1):
    global s;assert s.count(a)==n,(s.count(a),a);s=s.replace(a,b)
one("RUNP=lambda f,ph,**kw:","exec(open('../hareket/kosu.py').read())      # recorded human movement\nRUNP=_runp;RUNP_old=lambda f,ph,**kw:")
N=r'(-?[\d.]+)';n=0
def f(m):
    global n
    F,W,P,X,VX,Y,VY,rest=m.groups();x,vx,y,vy=float(X),float(VX),float(Y),float(VY);v=math.hypot(vx,vy);k=1 if v>=2.3 else min(2.2,2.3/v);tm=.55;n+=1
    return f"go({F},t,{P or 0},({x-(k-1)*vx*tm:.3f},{k*vx:.3f}),({y-(k-1)*vy*tm:.3f},{k*vy:.3f}),{rest}"
s=re.sub(r'(?<![_a-z:])run\((\w+),t\*([\d.]+)(?:\+([\d.]+))?,\('+N+r'([+-][\d.]+)\*t,'+N+r'([+-][\d.]+)\*t\),(.*?)(?=\))',lambda m:f(m),s)
print('kosu',n,[l[:60] for l in re.findall(r'(?<![_a-z:])run\(\w+,t\*.{50}',s)])
if '6' in p.split('/')[0]:
    a=s.index("    def rb(t,ph,loc,hd):");b=s.index("if shot=='SL':")
    s=s[:a]+"""    def fr(t):
        PG_=lambda q:(0.,30.-3.4*q);W_=2*pi/.72;box=[];c=grab(g,lambda:box.append(dribble(g,t,W_,.4,PG_,0,lean=9,amp=.86,look_=(-3,0,4),side=.0)));L,R=armR(c['L'],c['R']);g.pose(L,R,PG_(t),0,z=c['z']);wear(g);setball(*box[0]);y=PG_(t)[1]
        go(e,t,2.,(-1.95,.1),(31.7,-3.4),.1,lean=12);go(d,t,3.6,(2.75,-.1),(32.6,-3.4),-.1,lean=10);view((.55,y-4.3+.1*t,.92),(.05,y,1.02),34,2.6,(0,y,1.2),.012*math.sin(t*8))
"""+s[b:]
    one("bx=np.array([.12,41.4-3.2*t,.112]) if t<TB else np.array([.12-1.6*u,41.4-3.2*TB-3.4*u+1.2*u*u,.112]);setball(bx,qrot((1,0,0),-t*16))","PB_=lambda q:(0.,42.6-3.1*(q+.1));W_=2*pi/.72;bt,br=dribble(g,min(t,TB),W_,1.0+W_*.1,PB_,0,lean=15);bx=bt+np.array([-1.3*u,-3.2*u+1.2*u*u,0]);setball(bx,qrot((1,0,0),u*28)@br)")
    one("(-.1,RUNP(g,1.0,lean=14),(.0,42.6),0,0),(TB,RUNP(g,1.0+8.6*(TB+.1),lean=16),(.0,40.9),.0,0)","(TB,RUNP(g,1.0+W_*(TB+.1),lean=15),PB_(TB),.0,0)")
    one("        v=max(0,t-TB-.04)","        if t<TB: dribble(g,t,W_,1.0+W_*.1,PB_,0,lean=15)\n        v=max(0,t-TB-.04)")
    a=s.index("    def fr(t):",s.index("if shot=='LN':"));b=s.index("if shot=='BO':")
    s=s[:a]+"""    def fr(t):                             # both teams walk out behind the referee, who has the ball in his hand
        w=2*pi/1.09;v=1.42;y0=46.2-v*t;P_=((FAC_,-1.18,1.15,.3),(RVR_,-1.30,2.65,2.1),(RVA_,-1.12,4.15,4.0),(SEE_,1.12,1.05,1.6),(BEC_,1.28,2.55,3.3),(MUE_,1.10,4.10,5.2))
        for f,x,dy,ph in P_: stroll(f,w*t+ph,(x,y0+dy),.02*math.sin(ph),sad=0)
        c=grab(REFb,lambda:stroll(REFb,w*t,(0,y0),0,sad=0));bc=carry(REFb,c['L'],c['R'],(0,y0),0,z=c['z']);setball(bc,qrot((1,0,0),.10*math.sin(w*t)))
        u=ss(t,.35,2.2);view((lerp(-.75,.15,u),y0-lerp(2.35,5.0,u),lerp(1.05,1.42,u)),(lerp(-.17,.0,u),y0+.1,lerp(1.02,1.28,u)),lerp(37,33,u),lerp(2.4,5.6,u),(-.2,y0-.1,1.),.0)
"""+s[b:]
    one("X6=(-3.35","RVA_,RVR_,FAC_,SEE_,BEC_,MUE_=Fs;X6=(-3.35")
if '5' in p.split('/')[0]:
    one(";k.a.matrix_world=Matrix.Translation((0,0,-.30*ss(t,TS_+.25,TS_+.75)*(1-ss(t,TS_+.86,TS_+1.24))))@k.a.matrix_world","")
    one("bx=np.array([-.1,42.0-1.6*t,.112]) if t<TB else np.array([-.1+2.4*u,42-1.6*TB-1.5*u,.112]);setball(bx,qrot((1,0,0),-t*12))","PB_=lambda q:(-.12,41.7+3.0*(TB-q));W_=2*pi/.72;bt,br=dribble(e,min(t,TB-.02),W_,2.2,PB_,0,lean=13);bx=bt+np.array([2.4*u,-1.5*u,0]);setball(bx,qrot((1,0,0),u*20)@br)")
    one("if t<TB-.02: run(e,t*8.6+2.2,(-.12,42.9-1.6*t),0,lean=12)","if t<TB-.02: pass")
    one("RUNP(e,(TB-.02)*8.6+2.2,lean=12),(-.12,42.9-1.6*(TB-.02))","RUNP(e,(TB-.02)*W_+2.2,lean=13),PB_(TB-.02)")
    one("run(g,t*8.8+.5,(2.45,y),.06,lean=12,look_=(-4,0,0));run(d,t*8.4+2,(4.2-.3*t,y+2.6),-.05,lean=12)","go(g,t,.5,(2.45,0),(21.6,-3.6),.06,lean=14,look_=(-4,0,0));go(d,t,2,(4.2,-.3),(24.2,-3.6),-.05,lean=13)")
open(p,'w').write(s)
