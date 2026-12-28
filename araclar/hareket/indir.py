import json,urllib.request as u,re,time,sys,os
F=json.load(open('codepawl_cmu-mocap-glb.json'))
for c in sys.argv[1:]:
    f=[x for x in F if re.match(r'skeleton/'+c+'-',x)]
    if not f: print('yok',c);continue
    o=f'glb/{c}.glb'
    if os.path.exists(o): continue
    for k in range(3):
        try: open(o,'wb').write(u.urlopen('https://huggingface.co/datasets/codepawl/cmu-mocap-glb/resolve/main/'+f[0],timeout=40).read());break
        except Exception as e: print(c,e);time.sleep(8)
