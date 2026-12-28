# in-between frames, 24 -> 48 per second: ara.py EPDIR SHOT ... ; writes rm/SHOT/NNNN.png = the moment between NNNN and NNNN+1
import sys,os,json,cv2,time,numpy as np,onnxruntime as ort
D=sys.argv[1];os.chdir(D);o=ort.SessionOptions();o.intra_op_num_threads=int(os.environ.get('TH','2'));o.log_severity_level=3
S=ort.InferenceSession(os.path.join(os.path.dirname(os.path.abspath(__file__)) if os.path.isabs(__file__) else '/tmp/claude-0/s/115379917798/scratchpad/rife','r49.onnx'),o,providers=['CPUExecutionProvider']);I=[i.name for i in S.get_inputs()]
if len(sys.argv)<3: print([(i.name,i.shape,i.type) for i in S.get_inputs()]);sys.exit()
T=json.load(open('hot/ts.json'));rd=lambda p:cv2.imread(p)[...,::-1].astype(np.float32).transpose(2,0,1)[None]/255
for s in sys.argv[2:]:
    os.makedirs(f'rm/{s}',exist_ok=True);t0=time.time();k=0;ts=T[s]
    for i in range(len(ts)-1):
        a,b,c=(f'r/{s}/{i:04d}.png',f'r/{s}/{i+1:04d}.png',f'rm/{s}/{i:04d}.png')
        if not(-.01<ts[i+1]-ts[i]<3.5) or not(os.path.exists(a) and os.path.exists(b)): continue
        if os.path.exists(c) and os.path.getmtime(c)>max(os.path.getmtime(a),os.path.getmtime(b)): continue
        y=S.run(None,{I[0]:rd(a),I[1]:rd(b),I[2]:np.array([.5],np.float32)})[0][0];cv2.imwrite(c,(np.clip(y,0,1).transpose(1,2,0)[...,::-1]*255+.5).astype(np.uint8));k+=1
    print('ARA',s,k,round((time.time()-t0)/max(1,k),2),'s/kare',flush=True)
