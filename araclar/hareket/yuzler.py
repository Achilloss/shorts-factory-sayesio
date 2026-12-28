# every player has his own face: skull, nose, jaw, brows, eyes, skin and haircut. Runs inside a scene file after C4/curls/ARGP are defined.
_X=lambda **k:k
_H=lambda s:{ {'r':'head/head-round','q':'head/head-square','o':'head/head-oval','R':'head/head-rectangular','d':'head/head-diamond','i':'head/head-invertedtriangular','t':'head/head-triangular',
 'age':'head/head-age-incr','fat':'head/head-fat-incr','thin':'head/head-fat-decr','tall':'head/head-scale-vert-incr','wide':'head/head-scale-horiz-incr','slim':'head/head-scale-horiz-decr',
 'nl':'nose/nose-scale-vert-incr','ns':'nose/nose-scale-vert-decr','nw':'nose/nose-width3-incr','nn':'nose/nose-width3-decr','nv':'nose/nose-volume-incr','np':'nose/nose-point-width-incr','nh':'nose/nose-hump-incr','nc':'nose/nose-curve-concave','nd':'nose/nose-point-down','nu':'nose/nose-point-up','nb':'nose/nose-width1-incr','nf':'nose/nose-scale-depth-incr',
 'cw':'chin/chin-width-incr','cn':'chin/chin-width-decr','cp':'chin/chin-prominent-incr','cb':'chin/chin-prominent-decr','ch':'chin/chin-height-incr','cs':'chin/chin-height-decr','cc':'chin/chin-cleft-incr','cj':'chin/chin-bones-incr',
 'kb':'cheek/*-cheek-bones-incr','kv':'cheek/*-cheek-volume-incr','kh':'cheek/*-cheek-volume-decr',
 'el':'eyes/*-eye-scale-incr','es':'eyes/*-eye-scale-decr','ei':'eyes/*-eye-trans-in','eo':'eyes/*-eye-trans-out','eb':'eyes/*-eye-bag-incr','en':'eyes/*-eye-height2-decr','ed':'eyes/*-eye-corner2-down','ep':'eyes/*-eye-push1-in',
 'bd':'eyebrows/eyebrows-trans-down','bu':'eyebrows/eyebrows-trans-up','ba':'eyebrows/eyebrows-angle-up','bz':'eyebrows/eyebrows-angle-down','bf':'eyebrows/eyebrows-trans-forward',
 'mw':'mouth/mouth-scale-horiz-incr','mn':'mouth/mouth-scale-horiz-decr','ml':'mouth/mouth-lowerlip-volume-incr','mu':'mouth/mouth-upperlip-volume-incr','mt':'mouth/mouth-upperlip-volume-decr','mb':'mouth/mouth-lowerlip-volume-decr','mg':'mouth/mouth-laugh-lines-in','md':'mouth/mouth-trans-down',
 'ew':'ears/*-ear-wing-incr','eL':'ears/*-ear-scale-incr','fh':'forehead/forehead-scale-vert-incr','fl':'forehead/forehead-scale-vert-decr','fb':'forehead/forehead-nubian-incr'}[k]:v for k,v in s.items()}
def curls2(ob,hm,q,sc,L_=.040,fall=.010,nape=0.,tight=1.):           # thick black curls: every strand is a little spring standing off the skull
    e=face_marks(ob)['eye'];c=ob['co'][:13380][ob['head']>.7];ce=np.array([0,(c[:,1].min()+c[:,1].max())/2+.010,c[:,2].max()-.10])
    n=int(26000*q);P,N,r=scatter(ob,sc,n,4);n=len(P);k=22;T=np.linspace(0,1,k);cell=np.round(P*[85,85,85]);h=np.abs(np.sin(cell@np.array([12.9,78.2,37.7]))*43758.5)%1;h2=np.abs(np.sin(cell@np.array([39.3,11.1,83.1]))*24634.6)%1
    top=np.clip((P[:,2]-e[2]-.02)/.07,0,1);bk=np.clip((P[:,1]-ce[1])/.06,0,1);ln=L_*(.62+.50*top+.55*bk+nape*bk*(1-top))*(.80+.40*h);D=(P-ce);D/=np.linalg.norm(D,axis=1)[:,None];D=D*[1.05,.85,1.]+np.stack([(h-.5)*.7,.18*np.ones(n),-.25*(1-top)-.55*bk+(h2-.5)*.5],1);D/=np.linalg.norm(D,axis=1)[:,None]
    a=np.cross(D,[.3,.2,.93]);a/=np.linalg.norm(a,axis=1)[:,None];b=np.cross(D,a);R_=(.0048+.0032*h2)*tight;ph=6.28*h+r.normal(0,.35,n);w=2*np.pi*(1.5+.9*h)*np.where(h2>.5,1,-1)
    g=np.array([0,0,-1.])*(fall+.5*nape*L_*bk*(1-top))[:,None,None]
    Q=P[:,None]+D[:,None]*(ln[:,None]*T[None])[...,None]+(a[:,None]*(np.cos(ph[:,None]+w[:,None]*T[None])-np.cos(ph)[:,None])[...,None]+b[:,None]*(np.sin(ph[:,None]+w[:,None]*T[None])-np.sin(ph)[:,None])[...,None])*(R_[:,None]*np.minimum(1,T*3)[None])[...,None]+g*(T**2)[None,:,None]+r.normal(0,.0010,(n,1,3))*T[None,:,None]
    o=strands('curl',Q,.000085/np.sqrt(max(q,.15)),hm);attach(o,ob);return o
def drape(ob,mask,n,ln,cb,mat,g=1.,lift=.6,wave=.0,jit=.10,vol=.010,rad=.00007,k=14,seed=3):
    """strands that start off the skull, bend toward the comb direction, fall under their own weight and lie on the head"""
    P,N,r=scatter(ob,mask,n,seed);n=len(P);L=ln(P)*r.uniform(.8,1.1,n);C=cb(P);cl_=np.round(P*[80,70,70]);h=np.abs(np.sin(cl_@np.array([12.9,78.2,37.7]))*43758.5)%1;h2=np.abs(np.sin(cl_@np.array([39.3,11.1,83.1]))*24634.6)%1
    C=C+r.normal(0,jit,(n,3))+np.stack([(h-.5)*.45,(h2-.5)*.25,(h-.5)*.15],1);un=lambda v:v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-9);C=un(C);d=un(N*lift+C*.5);x=P-N*.001;Q=[x.copy()];lay=r.random(n)**.8;b=ob['bvh'];NN=N.copy();DD=np.zeros(n)
    for i in range(1,k):
        T=i/(k-1);t=un(C+np.array([0,0,-1.])*(g*1.6*T*T));w=np.stack([np.sin(T*8+h*6.3),np.zeros(n),np.cos(T*7+h2*6.3)],1)*wave;t=t-NN*np.maximum(0,(t*NN).sum(1))[:,None]-NN*np.clip((DD-.004-vol*lay)*30,0,.9)[:,None];d=un(d*.50+(t+w)*.50);x=x+d*(L/(k-1))[:,None];of=.0015+vol*lay*min(1,T*2.5)
        for j in range(n):
            q=b.find_nearest(Vector(x[j]))
            if q[0] is not None:
                v=x[j]-np.array(q[0][:]);nn=np.array(q[1][:]);D_=v@nn;NN[j]=nn;DD[j]=D_
                if D_<of[j]: x[j]=x[j]+nn*(of[j]-D_)
        Q.append(x.copy())
    o=strands('hair',np.stack(Q,1),rad,mat);attach(o,ob);return o
def _hair(ob,hm,q,st,col):
    """haircuts made of single strands: fringe, side, long, crop"""
    e=face_marks(ob)['eye'];kind=st.get('k','crop');L=st.get('L',1.);fr=st.get('front',0.);s0=scalp(ob,front=fr,side=0)
    z=lambda P:P[:,2]-e[2]
    y=lambda P:P[:,1]-e[1]
    if kind=='fringe':                    # combed forward and down over the forehead, covers the top of the ears
        ln=lambda P:np.interp(z(P),[-.05,.0,.03,.06,.09,.115],[.018,.030,.040,.052,.070,.080])*L
        def cb(P): d=np.zeros_like(P);f=np.clip((.115-y(P))/.05,-1,1);t=np.clip((z(P)-.055)/.05,0,1);d[:,1]=-1.0*f*(.25+.75*t)+.06;d[:,2]=-1.1*(1-t);d[:,0]=np.clip(P[:,0]*7,-.45,.45)+.16*st.get('part',1);return d
        kw=dict(wave=st.get('w',.05),lift=.45,jit=.09,vol=.012)
    elif kind in('side','long'):          # parting on one side, swept across; 'long' reaches the collar
        S=st.get('part',1);bl=2.0 if kind=='long' else 1.
        ln=lambda P:np.interp(z(P),[-.05,.0,.03,.06,.09,.115],[.016,.026,.038,.055,.075,.085])*L*np.interp(y(P),[.10,.17],[1.,bl])
        def cb(P): d=np.zeros_like(P);t=np.clip((z(P)-.045)/.05,0,1);u=(P[:,0]*S-.034)/.006;b=np.clip((y(P)-.09)/.08,0,1);d[:,0]=np.clip(u,-1,1)*S*(.95*t+.05)*(1-.6*b);d[:,1]=.50*(1-b)*(1-.2*t);d[:,2]=-1.1*(1-t)-.5*b;return d
        kw=dict(wave=st.get('w',.12),lift=.85,jit=.09,vol=.015)
    else:                                 # short back and sides
        ln=lambda P:np.interp(z(P),[-.05,.0,.03,.06,.085,.11],[.006,.009,.016,.026,.034,.036])*L
        def cb(P): d=np.zeros_like(P);t=np.clip((z(P)-.05)/.05,0,1);d[:,1]=st.get('dir',.2)*2.2*t;d[:,2]=-1.0*(1-t);d[:,0]=np.clip(P[:,0]*5,-.3,.3)+.2*t;return d
        kw=dict(wave=st.get('w',.10),lift=.8,jit=.18,vol=.014)
    kw['vol']*=st.get('v',1.);drape(ob,s0,int(16000*q*st.get('d',2.)),ln,cb,hm,rad=.000085/np.sqrt(max(q,.1)),**kw);return s0
def beard(ob,col,q=1.,L=.016,full=True):  # short strands all over jaw, chin and upper lip
    c=ob['co'][:13380];e=face_marks(ob)['eye'];m=face_marks(ob)['mouth'];zl=m[2]
    def mk(P):
        x,yy,zz=np.abs(P[:,0]),P[:,1]-e[1],P[:,2];up=np.interp(x,[0,.022,.030,.045,.058,.075],[zl+.021,zl+.018,zl+.004,zl+.010,zl+.030,zl+.055]);lip=(np.abs(zz-zl)<.0085)&(x<.025);return (zz<up)&(zz>zl-.062)&(yy<.085)&~lip&(yy>-.05)
    ln=lambda P:np.interp(P[:,2],[zl-.055,zl-.03,zl+.01,zl+.05],[1.25,1.1,.7,.45])*L
    def cb(P): d=np.zeros_like(P);d[:,2]=-1;d[:,1]=-.18;d[:,0]=np.sign(P[:,0])*.12;return d
    gelled(ob,mk,int(16000*max(q,.2)),ln,cb,hairmat(col,.5),wave=.25,lift=.55,rad=.00009/np.sqrt(max(q,.15)),k=8,jit=.25,name='beard')
YB=(.0055,.0038,.003);DKB=(.017,.0095,.005);MDB=(.034,.019,.009);LTB=(.075,.043,.018)
SK_=dict(y1='skin_young_caucasian_male.jpg',y2='skin_young_caucasian_male2.jpg',m='skin_middleage_caucasian_male.jpg',a='skin_young_african_male.jpg')
YUZ={}
def yuz(who,f,hair=None,hc=None,brow='eyebrow009',eyes='brown',skin=None,tint=(1,.86,.76),gain=.8,bc=None,beard_=None,tash_=None): YUZ[who]=dict(f=_H(f),hair=hair,hc=hc,brow=brow,eyes=eyes,skin=skin,tint=tint,gain=gain,bc=bc,beard=beard_,tash=tash_)
_C4_old=C4
def C4(who,num,kit,skin='fair',q=.35,h=.5,mus=.62,hc=DARKB,expr={},numc=None,eyes='brown',bdg=True,sweat=.18,wt=.42,front=0.,side=0.,tashc=None,hk=2.0,nohair=False):
    if who not in YUZ: return _C4_old(who,num,kit,skin,q,h,mus,hc,expr,numc,eyes,bdg,sweat,wt,front,side,tashc,hk,nohair)
    Y=YUZ[who];q=q*float(A_.get('hq',.25)) if A_.get('dev') else q;hc=Y['hc'] or hc
    fc=dict(Y['f']);[fc.__setitem__(k,fc.get(k,0)+v) for k,v in expr.items()]
    p=dict(name=who,shoe='shoes01',eth=ETH[skin],muscle=mus,weight=wt,height=h,face=fc,skin=skinmat(SK_[Y['skin'] or 'y1'],Y['tint'],Y['gain'],.42,sweat=sweat),boots=M['boot'],haircol=Y['bc'] or tuple(x*.7 for x in hc),brow=Y['brow'],eyes=Y['eyes']);p.update(kit);ob=build(p);st=Y['hair'] or {'k':'crop'};hm=hairmat(hc,.42)
    if st['k']=='curl': s0=scalp(ob,front=st.get('front',-.010),side=0);curls2(ob,hm,q,s0,st['L'],st.get('fall',.010),st.get('nape',0.),st.get('tight',1.))
    else: s0=_hair(ob,hm,q,st,hc)
    sc_=lambda P:s0(P-np.array([0,0,.007]));under(ob,sc_,plain('und'+who,tuple(x*.8 for x in hc),.85),mesh,skinit,W);fade(ob,sc_,tuple(x*1.6 for x in hc))
    num and numb(ob,num,numc or M['wht'])
    KITBADGE(ob,kit) if bdg else None
    if Y['beard']: beard(ob,hc,q,Y['beard'])
    if Y['tash'] or tashc: tash(ob,Y['tash'] or tashc,q)
    return Fig(ob)
