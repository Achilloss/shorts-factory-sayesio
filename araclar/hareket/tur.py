import sys
for f in sys.argv[1:]:
    s=open(f).read()
    if '_PE=' in s: print('var',f); continue
    a="    for o in objs:\n        o.keyframe_insert('location',frame=n)"
    assert s.count(a)==1,f
    s=s.replace(a,"""    for o in objs:
        if o is not B:
            e_=o.rotation_euler.copy()
            if o.name in _PE: e_.make_compatible(_PE[o.name]);o.rotation_euler=e_
            _PE[o.name]=e_.copy()
        o.keyframe_insert('location',frame=n)""",1)
    b="                if pb.rotation_mode=='QUATERNION': pb.keyframe_insert"
    assert s.count(b)==1,f
    s=s.replace(b,"""                if pb.rotation_mode=='QUATERNION':
                    k_=(o.name,pb.name);q_n=pb.rotation_quaternion.copy()
                    if k_ in _PE and q_n.dot(_PE[k_])<0: q_n.negate();pb.rotation_quaternion=q_n
                    _PE[k_]=q_n
                    pb.keyframe_insert""",1)
    s=s.replace("\nfor f in rng_:","\n_PE={}   # keep angles continuous: no 360 spin between two baked frames\nfor f in rng_:",1)
    open(f,'w').write(s);print('ok',f)
