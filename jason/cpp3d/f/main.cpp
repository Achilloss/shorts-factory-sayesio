// F. Chiaroscuro look: one hard lamp in a dark room, film grain, realistic skin.
#include "portrait.hpp"
#include "../dof.hpp"
constexpr float U=199.f;
#include "../scene.hpp"
static Lens*G;static const Material MAT[]={SKIN,HAIR,CLOTH,CREAM,SILK,METAL,WALL,LAMP,WOOD};
template<class F>void mesh(int q,int nu,int nv,F f,bool wrap){G->grid(nu,nv,MAT[q],[&](float u,float v){MV m=f(u,v);return Point(m.p*U,m.c,m.u*30,m.v*30);},wrap);}
Palette pal[3]={
 {rgb(0xd9a07a),rgb(0xb8624a),rgb(0x2b1c15),rgb(0x5d4030),rgb(0x7a5230),rgb(0xa85a4c),rgb(0x565b66),rgb(0x666c78),rgb(0xf0e6d2),{}},
 {rgb(0xdca27e),rgb(0xc45a4c),rgb(0x1d110d),rgb(0x4d2c20),rgb(0x6e4a2a),rgb(0xa82f36),rgb(0xb5656a),rgb(0x6e2f38),{},{}},
 {rgb(0xdba47c),rgb(0xbf6248),rgb(0x8f6630),rgb(0xd9ab62),rgb(0x4d8cba),rgb(0xad6455),rgb(0x5a1622),rgb(0x6b1f2c),rgb(0xeeecea),rgb(0xdfc48c)}};
struct Film{
 Lens&s;float t;Shot sh;V heads[3];V kA,kB;float mA=1,mB=0;
 Film(Lens&s):s(s),t(s.f/FPS),sh(shotAt(t)){}
 V lit(Surface a,int x,int y){
  V n=a.n,v=a.view;
  if(a.mat==LAMP)return albedo(a.c)*1.25f;
  V dir=unit(s.light.f.p-a.p);float nd=dot(n,dir),occ=s.obscurance(a.p,n,x,y),sh_=s.visible(a.p,n,nd),nv=sat(dot(n,v));
  // the pool of light: tight falloff, second pool only when Mark is found out
  float pool=max(mA*bell(len((a.p-kA)*V(1,.8f,1))/(U*1.75f)),mB*bell(len((a.p-kB)*V(1,.8f,1))/(U*1.35f)));
  V key=s.key*(sh_*(.05f+.95f*pool));
  if(a.mat==EYE){int w=0;for(int k=1;k<3;k++)if(len(a.p-heads[k])<len(a.p-heads[w]))w=k;
    return eyeLight(a,pal[w].iris,s.key*(.05f+.95f*pool),dir,s.sky*1.3f+.022f*K,.35f+.65f*sh_,w==ELENA?1.2f*pos(1-3*mB):1.2f);}
  float rough=.035f,wrap=.05f;V sheen;
  float f1=fnoise(a.u*2.1f,a.v*2.1f),f2=fnoise(a.u*1.24f+132,a.v*1.29f);
  if(a.mat==FACE||a.mat==SKIN||a.mat==SKIN2||a.mat==LIPS){
   float pore=fnoise(4.4f*a.u,4.4f*a.v);a.c*=1+.030f*f1+.030f*S(.49f,.92f,pore)-.050f*S(.39f,.89f,f2);
   n=unit(n+V(f1,f2,pore)*(a.mat==FACE?.055f:.035f));wrap=.18f;rough=a.mat==LIPS?.13f:.050f;}
  if(a.mat==HAIR){a.c*=.92f+.12f*f1;rough=.075f;}
  if(a.mat==SILK){rough=.13f;sheen=albedo(a.c)*(.10f*high(1-nv));}
  if(a.mat==CLOTH){a.c*=.97f+.05f*f1;rough=.010f;}
  if(a.mat==METAL)rough=.45f;
  if(a.mat==WOOD){rough=.06f;a.c*=.9f+.12f*fnoise(a.u*.25f,a.v*4);}
  float nl=sat((dot(n,dir)+wrap)/(1+wrap)),bl=sat(dot(n,unit(v+dir)));
  float spec=mix(p16(bl),p64(bl),.5f);V rim=s.rim*sq(sat(dot(n,s.rimDir)))*occ;
  V fill=mix(s.bounce,s.sky,sat(.5f+.5f*n.y))*sq(occ);
  V sub=(a.mat==FACE||a.mat==SKIN)?V(.030f,.007f,.003f)*(bell((nd-.05f)/.16f)*pool*1.6f):V();
  return albedo(a.c)*(fill+key*(nl*(.58f+.42f*occ))+rim)+key*(spec*rough)+rim*(.03f+.30f*high(1-nv))+sheen*pool+sub;
 }
 void run(){
  G=&s;
  for(Who w:{JASON,ELENA,MARK}){Perf p=perform(w,t);heads[w]=p.on?p.head.p*U:V(1e6f,0,0);if(!p.on)continue;
   const Palette&c=pal[w];Actor A{s};Fr h=p.head;Frame R{V(),h.x,h.y,h.z};
   A.skull={h.p*U-R.dir(V(0,5.5f,-8)),h.x,h.y,h.z};A.gaze=p.gaze*U;
   A.skin=c.skin;A.flush=c.flush;A.hair=w==MARK?c.hair*.75f:c.hair;A.lips=w==ELENA?c.lips:c.lips*.92f;A.iris=c.iris;
   A.female=w==ELENA;A.wide=w==MARK?.62f:w==JASON?.18f:-.12f;A.age=w==ELENA?0:w==JASON?.14f:.13f;A.stubble=w==JASON?.62f:w==MARK?.18f:0;A.browK=w==JASON?1.18f:1;
   A.open=p.open*.95f;A.pout=.55f*p.round*p.open;A.smile=.85f*p.smile;A.asym=2.6f*p.asym;A.blink=p.blink;A.squint=.55f*p.squint;
   A.alarm=1.25f*p.up;A.sad=.85f*p.worry;A.furrow=p.furrow;
   A.head();dressUp(p,{w==ELENA?.372f:w==MARK?.392f:.380f,.512f,.392f,w==ELENA?.72f:.70f},t,w==ELENA?26:36,w==ELENA?260:240);}
  SetLook L{rgb(0x20242e),rgb(0x3e2519),rgb(0x14120f),V{330,225,120},{V{300,190,95},V{240,70,50},V{95,140,205},V{240,215,180}},V{38,48,62},V{470,330,170},V{22,30,46},V{6,8,14},.5f};
  barSet(L,t,sh.id);
  s.cam=View(s.W,s.H,sh.eye*U,sh.aim*U,len(sh.eye-sh.aim)/sh.width);
  s.focus=dot(s.cam.f.p-sh.focus*U,s.cam.f.z);
  V src;if(sh.id==1){src=V(.25f,.85f,2.3f);kA=V(0,-.15f,.2f)*U;}
  else if(sh.id==2){src=V(2.2f,.55f,1.1f);kA=V(-1.05f,.0f,.1f)*U;}
  else{src=V(-1.9f,3.3f,2.3f);kA=V(1.0f,.0f,.1f)*U;kB=V(3.72f,-.15f,-2.4f)*U;mB=ss(5.15f,5.75f,t);mA=1-.62f*mB;}
  if(sh.id==1)mA=.94f+.06f*sinf(t*7)*sinf(t*4.3f);
  V tgt=(sh.id==3?V(2.2f,-.5f,-1.1f):sh.keyAt)*U;src=src*U;
  s.shadows(1700,src,tgt,len(src-tgt)/(U*(sh.id==2?4.6f:sh.id==1?6.2f:8.0f)));
  s.key=V(1.62f,1.06f,.66f)*(sh.id==1?.92f:1.f);s.sky=V(.012f,.017f,.030f);s.bounce=V(.016f,.009f,.006f);
  s.rim=V(.20f,.31f,.50f);s.rimDir=unit(V(sh.id==2?-.75f:.55f,.45f,-1));
  s.contrast=1.10f;s.bloom=.10f;s.grain=2.1f;s.falloff=1.0f;s.ao=.85f;s.bias=1.2f;s.penumbra=7;s.exposure=1.05f;
  s.shoot([&](Surface a,int x,int y){return lit(a,x,y);},[&](int,int){return V(.006f,.008f,.014f);});
  std::vector<float> d(s.w*s.h),c(s.w*s.h);
  for(size_t i=0;i<d.size();i++){d[i]=s.z[i]>0?1/s.z[i]:1e5f;c[i]=min(d[i]<s.focus?5.f:24.f,88*pos(abs(1-s.focus/d[i])-.62f*U/d[i]))*s.w/1024.f;}
  lensBlur(s.w,s.h,s.color,d,c,s.w*24/1024.f);s.print();
 }
};
int main(int argc,char**argv){
 if(argc!=5)return 64;
 int w=atoi(argv[1]),h=atoi(argv[2]),a=atoi(argv[3]),n=atoi(argv[4]);
 for(int i=a;i<a+n;++i){Lens s(w,h,2,i,'j');Film(s).run();s.emit();}
}
