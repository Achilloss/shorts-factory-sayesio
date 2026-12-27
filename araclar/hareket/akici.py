# akici.py EPDIR : seg7.py -> seg48.py (48 pictures a second, in-between ones from rm/) and edit48.sh
import sys,re;D=sys.argv[1];s=open(D+'/seg7.py').read()
def r(a,b,n=1):
    global s;assert s.count(a)>=1,a;s=s.replace(a,b)
i=s.index('def src(n):');j=s.index('\n    return up(z)',i)+len('\n    return up(z)')
s=s[:j]+'''
def mid(n):                              # the moment between picture n and n+1; at a cut or a pause the picture stands
    k,q=MAP[n]
    if n+1<len(MAP):
        k2,q2=MAP[n+1];p=f'rm/{k}/{q:04d}.png'
        if k2==k and q2==q+1 and os.path.exists(p): return up(cv2.imread(p).astype(np.float32)/255)
    return src(n)'''+s[j:]
r("'-r','24'","'-r','48'");r("f'seg/{i:02d}.mp4'","f'seg48/{i:02d}.mp4'");r("os.makedirs('seg',","os.makedirs('seg48',");
i=s.index("for n in range(a,b):");L=s[i:].split('\n');e=next(k for k,l in enumerate(L) if k and l and not l.startswith(' '));body=L[1:e]
new=[L[0],'  for h_ in (0,1):']+[' '+l if l.strip() else l for l in body]
s=s[:i]+'\n'.join(new+L[e:]);r("t=n/FPS;x=src(n)","t=n/FPS+h_/48;x=mid(n) if h_ else src(n)")
s=s.replace("if PREV is not None and n-a<6: w=(n-a+1)/7","if PREV is not None and n-a<6: w=(n-a+1+h_/2)/7").replace("day(x,n)","day(x,2*n+h_)")
open(D+'/seg48.py','w').write(s);e=open(D+'/edit7.sh').read();e=e.replace('seg7.py','seg48.py').replace("file 'seg/","file 'seg48/").replace('-r 24','-r 48').replace('-maxrate 10M','-maxrate 14M').replace('-bufsize 20M','-bufsize 28M').replace('segs.txt','segs48.txt');open(D+'/edit48.sh','w').write(e);print('OK',D)
