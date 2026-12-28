# find frames that are much blurrier than both neighbours' median, or jump
import glob,sys,os,numpy as np
from PIL import Image
for d in sorted(glob.glob(sys.argv[1]+'/*')):
    fs=sorted(glob.glob(d+'/*.png'))
    if len(fs)<5: continue
    A=[np.asarray(Image.open(f).convert('L').resize((288,512)),float) for f in fs]
    S=np.array([np.abs(np.diff(a,axis=0)).mean()+np.abs(np.diff(a,axis=1)).mean() for a in A])
    for i in range(len(fs)):
        lo=max(0,i-3);m=np.median(np.r_[S[lo:i],S[i+1:i+4]])
        prev=S[i-1] if i else S[i+1]; nx=S[i+1] if i+1<len(S) else S[i-1]
        if S[i]<.82*m and S[i]<min(prev,nx)*1.0: print(os.path.basename(d),os.path.basename(fs[i]),round(S[i]/m,2))
