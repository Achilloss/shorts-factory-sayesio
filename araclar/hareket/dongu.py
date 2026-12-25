# turn real run recordings into one clean, endlessly repeating stride: bone directions + trunk angles per phase
import numpy as np,glb,sys
def up(v): return v/np.linalg.norm(v,axis=-1,keepdims=True)
def frame(m):   # rotate so the runner always heads to -Y
    P=m['P'];h=P['root'][:,:2];d=h[-1]-h[0];d=d/np.linalg.norm(d);a=-np.pi/2-np.arctan2(d[1],d[0]);Z=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]);return {k:v@Z.T for k,v in P.items()},{k:Z@v@Z.T for k,v in m['R'].items()}
def cyc(c,N=48,pick=None):
    m=glb.load(f'glb/{c}.glb');P,R=frame(m);leg=np.linalg.norm(P['ltibia'][0]-P['lfoot'][0])+np.linalg.norm(P['lfemur'][0]-P['ltibia'][0])
    th=(P['ltibia']-P['lfemur']);tr=(P['rtibia']-P['rfemur']);s=-th[:,1]+tr[:,1]              # + when the left thigh is ahead
    s=np.convolve(s,np.ones(7)/7,'same');pk=[i for i in range(4,len(s)-4) if s[i-1]<0<=s[i]];
    if len(pk)<2: return None
    B={}
    for S,l in(('L','l'),('R','r')):
        for n,a,b in(('upperleg01','femur','tibia'),('lowerleg01','tibia','foot'),('foot','foot','toes'),('upperarm01','humerus','radius'),('lowerarm01','radius','wrist'),('wrist','wrist','fingers')): B[n+'.'+S]=up(P[l+b]-P[l+a])
    z=P['root'][:,2]*(.86/leg);T0=(P['lhumerus']+P['rhumerus'])/2-(P['lfemur']+P['rfemur'])/2;lean=np.degrees(np.arctan2(-T0[:,1],T0[:,2]));sh=P['lhumerus']-P['rhumerus'];hp=P['lfemur']-P['rfemur'];tw=np.degrees(np.arctan2(sh[:,1],sh[:,0]));tp=np.degrees(np.arctan2(hp[:,1],hp[:,0]))
    X={**B,'z':z[:,None],'lean':lean[:,None],'tw':tw[:,None],'tp':tp[:,None]};best=None
    for a,b in zip(pk,pk[1:]):
        gap=sum(np.linalg.norm(v[a]-v[b]) for v in B.values());best=min(best,(gap,a,b)) if best else (gap,a,b)
    gap,a,b=best;u=np.linspace(0,1,N,endpoint=False);O={}
    for k,v in X.items():
        f=a+u*(b-a);i=f.astype(int);w=(f-i)[:,None];q=v[i]*(1-w)+v[np.minimum(i+1,len(v)-1)]*w;q=q+(v[a]-v[b])*(u[:,None]-.5);O[k]=up(q) if k in B else q      # spread the seam over the whole stride
    v=abs(P['root'][b,1]-P['root'][a,1])*(.86/leg)/((b-a)/120);O['v']=v;O['T']=(b-a)/120
    # symmetric: average with the mirrored half-shifted stride
    M={};H=N//2
    for k in B: s_=k[:-1]+('R' if k[-1]=='L' else 'L');M[k]=up(O[k]+np.roll(O[s_],H,0)*np.array([-1,1,1]))
    for k,g in(('z',1),('lean',1),('tw',-1),('tp',-1)): M[k]=(O[k]+g*np.roll(O[k],H,0))/2
    kn=np.degrees(np.arccos(np.clip((M['upperleg01.L']*M['lowerleg01.L']).sum(1),-1,1)));print(c,'gap %.2f T %.2f v %.2f lean %.1f z %.2f-%.2f diz %.0f-%.0f'%(gap,O['T'],v,M['lean'].mean(),M['z'].min(),M['z'].max(),kn.min(),kn.max()))
    M['v']=v;M['T']=O['T'];return M
if __name__=='__main__':
    import pickle;D={}
    for c in ('09_01','09_05','143_01','127_07','102_05','102_10','16_35','128_02','127_03'):
        r=cyc(c)
        if r: D[c]=r
    pickle.dump(D,open('dongu.pkl','wb'))
