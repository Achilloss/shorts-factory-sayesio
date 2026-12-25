import json,struct,numpy as np
CT={5126:'<f4',5123:'<u2',5121:'u1',5122:'<i2',5120:'i1',5125:'<u4'};NC=dict(SCALAR=1,VEC3=3,VEC4=4,MAT4=16)
def qm(q): x,y,z,w=np.moveaxis(q/np.linalg.norm(q,axis=-1,keepdims=True),-1,0);return np.stack([np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],-1),np.stack([2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],-1),np.stack([2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1)],-2)
def load(p,fps=120):
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+n]);B=b[28+n:]
    def ac(i): a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);c=NC[a['type']];d=np.frombuffer(B,CT[a['componentType']],a['count']*c,o).reshape(-1,c).astype(float);return d/32767 if a.get('normalized') and a['componentType']==5122 else d
    A=g['animations'][0];T=0;ch={}
    for c in A['channels']:
        s=A['samplers'][c['sampler']];t=ac(s['input'])[:,0];ch[c['target']['node'],c['target']['path']]=(t,ac(s['output']));T=max(T,t[-1])
    tt=np.arange(0,T,1/fps);N=g['nodes'];par={k:i for i,q in enumerate(N) for k in q.get('children',[])};W={};P={};R={}
    def rs(t,v,q=False):
        if q: v=v.copy();[v.__setitem__(i,-v[i]) for i in range(1,len(v)) if v[i]@v[i-1]<0]
        return np.stack([np.interp(tt,t,v[:,k]) for k in range(v.shape[1])],1)
    def world(i):
        if i in W: return W[i]
        q=N[i];t=rs(*ch[i,'translation']) if (i,'translation') in ch else np.tile(q.get('translation',[0,0,0]),(len(tt),1)).astype(float)
        r=qm(rs(*ch[i,'rotation'],True) if (i,'rotation') in ch else np.tile(q.get('rotation',[0,0,0,1]),(len(tt),1)).astype(float));s=np.array(q.get('scale',[1,1,1]),float)
        if i in par: a,b_,c=world(par[i]);W[i]=(a@r,b_+np.einsum('fij,fj->fi',a,t*c),c*s)
        else: W[i]=(r,t,s)
        return W[i]
    C=np.array([[1,0,0],[0,0,-1],[0,1,0.]])
    for i,q in enumerate(N): r,t,_=world(i);P[q.get('name',str(i))]=t@C.T;R[q.get('name',str(i))]=C@r@C.T
    return dict(dt=1/fps,P=P,R=R,F=len(tt),par=par)
if __name__=='__main__':
    import glob
    for f in sorted(glob.glob('glb/*.glb')):
        m=load(f);r=m['P'].get('Hips',m['P'].get('hip',m['P'].get('root',list(m['P'].values())[0])));v=np.linalg.norm(np.gradient(r[:,:2],m['dt'],axis=0),axis=1);print(f,m['F'],'v med %.2f max %.2f'%(np.median(v),v.max()),r[[0,-1]].round(2).tolist())
    print(list(m['P']))
