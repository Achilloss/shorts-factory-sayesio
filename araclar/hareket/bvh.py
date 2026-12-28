import numpy as np,re
def Rx(a):c,s=np.cos(a),np.sin(a);o=np.zeros_like(a);i=o+1;return np.stack([np.stack([i,o,o],-1),np.stack([o,c,-s],-1),np.stack([o,s,c],-1)],-2)
def Ry(a):c,s=np.cos(a),np.sin(a);o=np.zeros_like(a);i=o+1;return np.stack([np.stack([c,o,s],-1),np.stack([o,i,o],-1),np.stack([-s,o,c],-1)],-2)
def Rz(a):c,s=np.cos(a),np.sin(a);o=np.zeros_like(a);i=o+1;return np.stack([np.stack([c,-s,o],-1),np.stack([s,c,o],-1),np.stack([o,o,i],-1)],-2)
RR=dict(X=Rx,Y=Ry,Z=Rz)
def load(p):
    s=open(p).read();h,m=s.split('MOTION');N=[];st=[];cur=None
    for l in h.splitlines():
        w=l.split()
        if not w: continue
        if w[0] in('ROOT','JOINT'): N.append(dict(n=w[1],p=st[-1] if st else -1,ch=[]));cur=len(N)-1
        elif w[0]=='End': N.append(dict(n=N[st[-1]]['n']+'_end',p=st[-1],ch=[]));cur=len(N)-1
        elif w[0]=='{': st.append(cur)
        elif w[0]=='}': st.pop()
        elif w[0]=='OFFSET': N[st[-1]]['o']=np.array(list(map(float,w[1:4])))
        elif w[0]=='CHANNELS': N[st[-1]]['ch']=w[2:]
    L=m.strip().splitlines();dt=float(L[1].split()[-1]);D=np.array([list(map(float,l.split())) for l in L[2:] if l.strip()]);F=len(D);k=0;P={};R={}
    for i,j in enumerate(N):
        o=np.tile(j['o'],(F,1)).astype(float);r=np.tile(np.eye(3),(F,1,1))
        for c in j['ch']:
            if c.endswith('position'):
                a='XYZ'.index(c[0]);o[:,a]=D[:,k]+(0 if j['p']<0 else 0)
            else: r=r@RR[c[0]](np.radians(D[:,k]))
            k+=1
        if j['p']<0: R[i],P[i]=r,o
        else: q=j['p'];R[i]=R[q]@r;P[i]=P[q]+np.einsum('fij,fj->fi',R[q],o)
    C=np.array([[1,0,0],[0,0,-1],[0,1,0.]]);n={j['n']:i for i,j in enumerate(N)}      # Y up, facing +Z -> Z up, facing -Y
    return dict(dt=dt,P={a:P[i]@C.T for a,i in n.items()},R={a:C@R[i]@C.T for a,i in n.items()},F=F)
if __name__=='__main__':
    import glob
    for f in sorted(glob.glob('bvh/*.bvh')):
        m=load(f);P=m['P'];leg=np.linalg.norm(P['ltibia'][0]-P['lfoot'][0])+np.linalg.norm(P['lfemur'][0]-P['ltibia'][0]);v=lambda a:np.linalg.norm(np.gradient(P[a],m['dt'],axis=0),axis=1)/leg*.86
        r=v('rfoot');l=v('lfoot');print(f[4:30],m['F'],'leg',round(leg,2),'R peak',r.argmax(),round(r.max(),1),'L peak',l.argmax(),round(l.max(),1),'root',P['hip'][[0,-1]].round(1).tolist() if 'hip' in P else P[list(P)[0]][[0,-1]].round(1).tolist())
