# any recorded clip on our players: REC(fig,clip,frame,at,heading,ref) -> at frame `ref` the hips are over `at` and the man faces `heading`
exec(open('/tmp/claude-0/s/115379917798/scratchpad/hareket/mpose.py').read(),globals())
import glb as _glb,glob as _gl2
_RM={}
def _mo(c,flip=False):
    if (c,flip) not in _RM:
        g=f'/tmp/claude-0/s/115379917798/scratchpad/hareket/glb/{c}.glb';m=_glb.load(g);m['R']={k:v for k,v in m['R'].items()};_RM[c,flip]=Mo(m,flip)
    return _RM[c,flip]
def _hip(mo,f): P=mo.at(f)[0];return (P['lfemur']+P['rfemur'])/2,P
def _hd(mo,f):
    P=mo.at(f)[0];a=P['lfemur']-P['rfemur'];return math.atan2(a[1],a[0])
class _Arm:                            # same recording, but an arm is eased toward a given direction (x=his left, y=back, z=up)
    def __init__(s,mo,arms): s.mo=mo;s.leg=mo.leg;s.fl=mo.fl;s.arms=arms
    def at(s,f):
        P,R=s.mo.at(f);a=P['lhumerus']-P['rhumerus'];a=np.array([a[0],a[1],0]);a/=np.linalg.norm(a);bk=np.array([-a[1],a[0],0]);u_=lambda v:v/max(1e-9,np.linalg.norm(v))
        for d,(w,up,lo) in s.arms.items():
            if w<=0: continue
            h,e,wr,ha=(P[d+k] for k in('humerus','radius','wrist','hand'));l1=np.linalg.norm(e-h);l2=np.linalg.norm(wr-e);l3=np.linalg.norm(ha-wr);W_=lambda v:u_(a*v[0]+bk*v[1]+np.array([0,0,v[2]]))
            u=u_(u_(e-h)*(1-w)+W_(up)*w);v=u_(u_(wr-e)*(1-w)+W_(lo)*w);P[d+'radius']=h+u*l1;P[d+'wrist']=P[d+'radius']+v*l2;P[d+'hand']=P[d+'wrist']+v*l3
        return P,R
HANG={'l':((.30,.15,-.94),(.10,-.55,-.83)),'r':((-.30,.15,-.94),(-.10,-.55,-.83))};WIDE_={'l':((.80,.10,-.45),(.45,-.75,.10)),'r':((-.80,.10,-.45),(-.45,-.75,.10))}
def REC(fig,clip,f,at,hd,ref,flip=False,arms=None,finger=34,drop=0.,look_=(0,0,0),lk=None):
    mo=_mo(clip,flip);o=_hip(mo,ref)[0][:2] if lk is None else lk[0];yaw=hd-_hd(mo,ref) if lk is None else lk[1]
    k=setpose(fig,_Arm(mo,arms) if arms else mo,f,org=o,yaw=yaw,at0=at,finger=finger)
    if lk is not None:                 # two people of one recording keep the recorded distance
        c=np.cos(yaw);s=np.sin(yaw);d=_hip(mo,f)[0][:2]-o;d=d*(lk[2]-k);fig.a.location.x+=c*d[0]-s*d[1];fig.a.location.y+=s*d[0]+c*d[1]
    mw=fig.a.matrix_world;bpy.context.view_layer.update();lo=min((fig.a.matrix_world@fig.a.pose.bones[n].head).z-h for n,h in(('foot.L',.075),('foot.R',.075),('toe2-1.L',.022),('toe2-1.R',.022)))
    if lo<0: fig.a.location.z-=lo
    if any(look_):
        for n,w in(('neck01',.4),('head',.6)):
            pb=fig.a.pose.bones[n];e=Euler([math.radians(-look_[0]*w),math.radians(look_[1]*w),math.radians(look_[2]*w)]).to_matrix();pb.rotation_quaternion=pb.rotation_quaternion@(fig.rm[n].inverted()@e@fig.rm[n]).to_quaternion()
    bpy.context.view_layer.update()
def PAIR(c1,at,hd,ref):                # shared frame for clip pairs recorded together
    mo=_mo(c1);return (_hip(mo,ref)[0][:2],hd-_hd(mo,ref),.86/mo.leg)
def BP(fig,n,end='head'): bpy.context.view_layer.update();return np.array((fig.a.matrix_world@getattr(fig.a.pose.bones[n],end))[:])
