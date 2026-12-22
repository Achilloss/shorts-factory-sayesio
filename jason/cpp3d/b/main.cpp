// B. Moonlit fairy-tale look: jewel colours, candle glow on skin, gold motes in the air.
#include "atelier.hpp"
constexpr float U=.676f;
#include "../scene.hpp"
const V umber=rgb(0x451a26),dark=rgb(0x2e152c),gold=rgb(0xfac05d),ivory=rgb(0xffeed5);
static Stage*G;static const int MAT[]={SKIN,HAIR,CLOTH,MATTE,SILK,GOLD,SET,BRIGHT,SET};
template<class F>void mesh(int q,int nu,int nv,F f,bool wrap){G->grid(MAT[q],nu,nv,[&](float u,float v){MV m=f(u,v);return Vertex{m.p*U,m.c,V{m.u*.12f,m.v*.12f,m.u*.1f}};},wrap);}
Palette pal[3]={
 {rgb(0xf0b48c),rgb(0xe8806a),rgb(0x4a2a26),rgb(0x8a5240),rgb(0x8a5a30),rgb(0xc4685c),rgb(0x6f7aa6),rgb(0x8590ba),rgb(0xfff0da),{}},
 {rgb(0xf3ad81),rgb(0xed6b67),rgb(0x3a1424),rgb(0x7d3340),rgb(0x7c5230),rgb(0xc23f4e),rgb(0xd86f8c),rgb(0x87346a),{},{}},
 {rgb(0xf4b088),rgb(0xe97b66),rgb(0xb07a34),rgb(0xf6cc74),rgb(0x3f9ad0),rgb(0xc4685c),rgb(0x7c1d3c),rgb(0x98294c),rgb(0xfbf4ff),rgb(0xf4d58c)}};
V moon=norm(V{-.51f,.77f,-.65f});
V beacon;
float lampStrength;
float power(float a,float k){return powf(sat(a),k);}
V Stage::background(float x,float y){
 V r=norm(cam.axes*V{x-rw*.5f,rh*.5f-y,-cam.focal});
 V sky=mix(rgb(0x2d4284),rgb(0x071238),s(-.157f,.195f,r.y));
 float l=noise(r*V{6,28,7})+.41f*noise(r*V{17,61,17});
 return sky+V{11,15,37}*l;
}
V Stage::material(int m,V p,V n,V v,V c,V uv,int x,int y,float z){
 if(m==BRIGHT||m==SPECK||m==INK)return c;
 if(m==PITCH){float teeth=s(.60f,.72f,uv.y)*s(.97f,.7f,abs(uv.x))*s(.22f,.5f,uv.z);return mix(mix(c,rgb(0xc45563),s(.45f,.1f,uv.y)*.7f),ivory,teeth);}
 if(dot(n,v)<0)n=-n;
 float e=dot(n,v),h=dot(n,lamp),cold=dot(n,moon);
 if(m==PANE||m==SET||m==DECOR){
    float f=.64f+.26f*h+.24f*cold+.036f*noise(p*5);
    return mix(c*f,rgb(0x53639f),.32f*s(0,12,z-focus));
 }
 V to=beacon-p;
 float dist=len(to);
 V a=to/max(.00001f,dist);
 float g=dot(a,n),shine=lampStrength/(1+6.7f*dist*dist);
 float sh=shade(p,n);
 float aoAmount=ao(x,y,n,z);
 float ref=dot(norm(a+v),n);
 float gloss=dot(norm(lamp+v),n);
 float rim=power(1-e,2.62f);
 V light={1,.72f,.416f};
 V cool={.41f,.611f,1};
 if(m==IRIS){
    float rr=len(V{uv.x,uv.y,0}),r=atan2f(uv.y,uv.x);
    V iris=mix(c*.55f,c*1.45f,s(.133f,-.817f,uv.y));
    iris=iris*(.94f+.044f*sinf(42*r)+.067f*cosf(23*r+rr*7));
    iris=mix(iris,dark,s(.82f,.987f,rr));
    iris=mix(iris,rgb(0x170e23),s(.673f,.617f,rr));
    V eye=mix(iris,ivory,s(.953f,1.031f,rr));
    eye=eye*(.541f+.48f*s(.13f,.74f,uv.z))*(.81f+.173f*h);
    eye+=V{343,297,197}*power(gloss,325);
    eye+=V{381,287,149}*(shine*power(ref,302));
    eye+=V{183,231,283}*power(dot(norm(moon+v),n),192);
    eye+=V{331,376,556}*s(.219f,.128f,len(V{uv.x+.291f,uv.y-.359f,0}));
    eye+=V{183,153,141}*s(.143f,.081f,len(V{uv.x-.429f,uv.y-.137f,0}));
    return eye;
 }
 float wrap=s(-.51f,.93f,h);
 float key=(.22f+.78f*sh)*wrap;
 float secondary=(.73f+.27f*n.y);
 V ambient=V{.232f,.193f,.327f}*secondary;
 V lit=ambient+V{.776f,.668f,.518f}*key+cool*(.83f*sat(cold)+.187f*rim)+light*(shine*(.06f+sat(g))*1.76f);
 V glowBlue=V{67,122,215}*(power(sat(cold),2)*(.41f+rim)+.15f*rim);
 if(m==SKIN||m==CHIN){
    float scatter=s(-.664f,.88f,h)*(.48f+.52f*sh);
    V bounce=V{.334f,.234f,.342f}+V{.659f,.637f,.552f}*scatter+cool*(.541f*sat(cold));
    bounce+=V{1,.691f,.42f}*(shine*(.15f+s(-.64f,.91f,g))*1.267f);
    V flesh=c*bounce;
    flesh+=V{48,7,2}*(.79f*bell((h+.081f)*1.96f)+shine*bell((g+.13f)*2.2f));
    flesh+=V{59,42,33}*(power(gloss,36)*sh+shine*power(ref,34));
    if(m==CHIN)flesh+=V{178,103,81}*(power(gloss,164)*sh+shine*power(ref,146));
    return (flesh+glowBlue*.73f)*(.391f+.609f*aoAmount);
 }
 if(m==HAIR){
    float line=noise(uv*V{116,7,96});
    V res=c*lit*(.914f+.19f*line);
    res+=V{158,84,69}*(power(gloss,18)*sh+shine*power(ref,17))*(.76f+.52f*line);
    res+=V{145,111,181}*power(dot(norm(moon+v),n),31);
    return (res+glowBlue*.751f)*(.19f+.81f*aoAmount);
 }
 if(m==GOLD||m==METAL){
    float r=reflect(-v,n).y;
    V tint=m==GOLD?V{1,.736f,.411f}:V{.54f,.852f,1};
    V res=c*(lit*.72f+gray(.053f+s(.092f,.12f,r)*.296f));
    res+=tint*(154*power(gloss,19)+366*power(gloss,144)+131*bell((r-.58f)*14)+shine*375*power(ref,25));
    res+=V{96,157,219}*(bell((r+.31f)*13)+rim*.5f);
    return res*aoAmount;
 }
 float weave=.96f+.029f*noise(uv*118);
 V res=c*lit*weave+glowBlue;
 if(m==SILK){
    res+=V{128,139,237}*(.76f*rim+.357f*power(gloss,16)*sh);
    res+=V{101,57,32}*shine*power(ref,26);
 }
 if(m==LEAF)res+=V{61,18,47}*rim;
 return res*aoAmount;
}
#include "face.hpp"
void Stage::run(int fi){
 frame=fi;float t=fi/FPS;verts.clear();faces.clear();G=this;Shot sh=shotAt(t);
 for(Who w:{JASON,ELENA,MARK}){Perf p=perform(w,t);if(!p.on)continue;
   Portrait(p).face(*this);dressUp(p,{w==ELENA?.405f:.388f,.510f,.435f,w==ELENA?.70f:.68f},t,w==ELENA?13:18,0);}
 SetLook L{rgb(0x2a2f66),rgb(0x5b3350),rgb(0x241d4a),V{520,330,130},{V{470,270,90},V{420,120,150},V{150,220,420},V{500,380,190}},V{150,185,290},V{560,390,150},V{52,74,150},V{12,22,66}};
 barSet(L,t,sh.id);
 for(int i=0;i<120;i++){ // gold dust drifting through the lamplight
   float x=5.5f*rs(i,61),y=-1.3f+3.1f*rr(i,62)+.12f*sinf(t*.8f+i),z=-3.2f+5.2f*rr(i,63);x+=.16f*sinf(t*.55f+i*1.7f);
   if(z>-2.9f&&!(z>1.1f&&fabsf(x)>2.6f))continue;float r=.006f+.020f*sq(rr(i,64));
   ball(Q_GLOW,{x,y,z},{r,r,r},V{510,330,120}*(.7f+.3f*sinf(t*2.2f+i*2)),8);}
 view(sh.eye*U,sh.aim*U,sh.width*U,sh.focus*U,19.f,sh.roll);
 sun(sh.id==2?V{.70f,.72f,.95f}:sh.id==3?V{-.25f,1.0f,1.2f}:V{-.12f,.75f,1.1f},sh.keyAt*U,sh.span*U);
 softness=.26f;keep=.55f*U;aoStrength=.62f;grain=1.0f;vignette=.70f;exposure=1.02f;bloom=0;
 beacon=(sh.id==1?flameAt(t):sh.id==2?V{.5f,-.75f,1.1f}:V{.35f,-.9f,1.0f})*U;lampStrength=(sh.id==1?.85f:.62f)+.05f*sinf(t*7.4f)+.03f*sinf(t*17);
 raster<true>();raster<false>();resolve();
 glow(*this,175,.13f,.012f);glow(*this,225,.20f,.045f);
 print();
}
int main(int argc,char**argv){
 if(argc!=5)return 2;
 Stage d('b',atoi(argv[1]),atoi(argv[2]));
 for(int i=0;i<atoi(argv[4]);i++)d.run(atoi(argv[3])+i);
}
