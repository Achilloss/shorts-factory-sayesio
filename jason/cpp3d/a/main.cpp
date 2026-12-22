// A. Feature-animation look: warm key, blue rain-light rim, soft skin.
#include "studio.hpp"
#include "lens.hpp"
constexpr float U=2.18f;
#include "../scene.hpp"
static Stage*G;static const int MAT[]={SKIN,HAIR,CLOTH,MATTE,SILK,GOLD,SET,LAMP,DECOR};
template<class F>void mesh(int q,int nu,int nv,F f,bool wrap){G->grid(MAT[q],nu,nv,[&](float u,float v){MV m=f(u,v);return Vertex{m.p*U,m.c,q==Q_SKIN?V{m.u,m.v,0}:q==Q_WALL||q==Q_WOOD?m.p:V{m.u,m.v,0}};},wrap);}
Palette pal[3]={
 {rgb(0xeab793),rgb(0xd98463),rgb(0x3a2519),rgb(0x6d4730),rgb(0x7a4b26),rgb(0xc98270),rgb(0x6d7380),rgb(0x7c838f),rgb(0xf4ead6),{}},
 {rgb(0xeab08c),rgb(0xe5705f),rgb(0x24130f),rgb(0x5e3426),rgb(0x6b4224),rgb(0xc9474c),rgb(0xcf7f82),rgb(0x9a4b55),{},{}},
 {rgb(0xeeb48a),rgb(0xdb8060),rgb(0xa87a3c),rgb(0xe6bd74),rgb(0x4a86b4),rgb(0xcb7f6e),rgb(0x6b1f2c),rgb(0x7f2a38),rgb(0xf3f1ee),rgb(0xe3cb95)}};
#include "face.hpp"
V Stage::background(float x,float y){return mix(rgb(0x1b2c4a),rgb(0x0a1326),sat(1-y/rh*1.2f));}
V Stage::material(int m,V p,V N,V eye,V c,V uv,int x,int y,float z){
 using namespace feature;
 if(m==LAMP||m==BRIGHT)return c;
 if(dot(N,eye)<0)N=-N;
 float a=dot(N,lamp),view=sat(dot(N,eye)),fres=sq(1-view);
 V R=reflect(-eye,N);
 if(m==SET||m==DECOR){float f=.50f+.30f*s(-1,1,p.y/U)+.22f*sat(a);V r=c*f;if(m==DECOR)r+=V{150,96,52}*(.22f*pow8(sat(dot(R,norm(V{0,.45f,-1})))));return r;}
 float occ=ao(x,y,N,z),visibility=shade(p,N);
 float rim=sat(dot(N,norm(V{.95f,.48f,-.42f})));
 float reflectance=pow4(sat(dot(R,lamp)));
 if(m==EYE){
    const float radius=.483f;
    float r=sqrtf(sq(uv.x)+sq(uv.y))/radius;
    float theta=atan2f(uv.y,uv.x);
    float iris=s(1.005f,.969f,r)*s(.01f,.72f,uv.z);
    float pupil=s(.566f,.528f,r);
    float stroma=.46f*noise2(cosf(theta)*25,sinf(theta)*25+r*6)+.33f*noise2(cosf(theta)*74,sinf(theta)*74+r*8);
    float grad=.51f-.91f*uv.y+.22f*uv.x+.39f*stroma;
    V amber=mix(pal[int(c.z+.5f)].iris*.42f,pal[int(c.z+.5f)].iris*1.35f,grad);
    amber=mix(amber,rgb(0x331e25),s(.80f,.96f,r));
    amber=mix(amber,rgb(0x170f1d),pupil);
    float canthus=s(.147f,0,c.x)+s(.82f,1,c.x);
    V ivory=mix(rgb(0xfff4eb),rgb(0xe0958b),.52f*canthus);
    float shadow=1-.29f*s(.47f,.95f,c.y)-.16f*s(.3f,0,c.y);
    V eyeTone=mix(ivory,amber,iris)*shadow*(.876f+ .163f*a)*(.51f+.49f*occ);
    float radius1=len2(R-norm(V{-.026f,.319f,1}));
    float radius2=len2(R-norm(V{-.26f,.388f,1}));
    float windows=s(.42f,.73f,R.y)*s(.07f,.64f,R.z)*(.35f+.57f*s(.052f,.11f,abs(frac(R.x*3+.1f)-.5f)));
    float caustic=s(.26f,.47f,-R.y)*s(.62f,.46f,-R.y)*s(.25f,.5f,R.z);
    return eyeTone+V{238,252,255}*(1.055f*s(.027f,.014f,radius1)+.83f*s(.0037f,.0014f,radius2)+.305f*windows)+V{74,181,203}*(.21f*caustic+.18f*fres+.965f*s(.015f,.007f,len2(R-norm(V{.285f,-.38f,1}))));
 }
 if(m==PITCH){
    float edge=1-s(.0f,.006f,uv.z);
    float white=s(.048f,.035f,uv.z)*s(.008f,.044f,uv.z/max(.0001f,1-uv.y))*s(.98f,.71f,abs(uv.x))*s(.05f,.24f,uv.y);
    float tongue=s(.45f,.15f,uv.y);
    return mix(mix(c,rgb(0xcb5a65),.65f*tongue),rgb(0xfff1da),white)*(.78f+.25f*uv.y-.12f*edge)*(.89f+.11f*occ);
 }
 if(m==SPECK){
    float glint=s(.27f,.017f,len2(R-lamp));
    return c*(.87f-.16f*N.y-.35f*fres)+V{224,241,252}*(glint+.25f*s(.47f,.82f,N.y)+.21f*fres);
 }
 if(m==GLAZE)return c*(.64f+.17f*a)+V{255,234,212}*(.46f*pow4(sat(dot(R,lamp)))+.38f*s(.19f,.04f,len2(R-norm(V{.3f,.6f,1}))));
 if(m==INK)return c*(.65f+.16f*a)+V{28,17,12}*reflectance;
 
 float wrap=s(-.69f,.96f,a)*(.44f+.56f*visibility);
 V direct={.86f,.67f,.47f};
 V sky={.085f,.125f,.215f};
 V bounce={.20f,.105f,.050f};
 float pool=.58f+.29f*sinf(13*p.x+6*p.z+.1f*frame)+.18f*sinf(17*p.z-19*p.y-.062f*frame);
 float low=s(.22f,-.81f,N.y);
 V env=sky*(.81f+.34f*N.y)+bounce*(low*(.61f+.69f*pool))+V{.085f,.070f,.085f};
 V light=env*(.53f+.47f*occ)+direct*wrap;
 V add=V{120,176,250}*(1.35f*pow4(rim)*(.33f+.68f*fres));
 float spec=pow4(reflectance);
 if(m==SKIN){
    float cheek=bell2((abs(uv.x)-.492f)/.251f,(uv.y+.171f)/.112f);
    float freckle=0;
    for(int i=0;i<2;i++){
      float u=uv.x*(i?40.f:24.f),v=uv.y*(i?39.f:29.f);
      int ix=floorf(u),iy=floorf(v);
      uint32_t id=ix*HX+iy*HY+17*i;
      float k=rnd(id);
      if(k>.31f)continue;
      freckle+=s(.21f+.077f*rnd(id+23),.07f,len(V{frac(u)-.5f-.21f*bipolar(id+1),frac(v)-.5f-.24f*bipolar(id+2),0}))*(.29f+.4f*k);
    }
    c=c*(1-.35f*freckle*(cheek+.29f*bell2(uv.x/.31f,(uv.y+.129f)/.092f))+.026f*noise(uv*123.f)+.024f*noise(uv*23.f));
    add+=V{42,12,2}*(.64f*bell((a-.076f)/.43f)+.75f*fres+.26f*low);
    add+=V{255,223,190}*((.103f*spec+.028f*reflectance)*visibility)+V{40,77,92}*(fres*(.46f+.16f*N.y));
 }else if(m==HAIR){
    add+=V{69,39,25}*(.3f*reflectance+.59f*fres);
 }else if(m==GOLD){
    add+=V{255,238,195}*(.67f*pow8(reflectance)+.16f*spec+.27f*fres);
 }else{
    add+=V{255,224,207}*((.18f*spec+.095f*reflectance)*visibility+.11f*fres);
    if(m==CLOTH)c=c*(1+.026f*sinf(uv.x*91)+.025f*noise(uv*127));
 }
 return (c*light+add)*(.53f+.47f*occ);
}
// A diffusion kernel across skin only. Prevent red from spilling into cornea and lips.
void Stage::diffuse(){
 vector<unsigned char> flesh(w*h);
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
   int i=y*w+x,idx=samples[(2*y)*rw+2*x].i;
   flesh[i]=idx>=0&&faces[idx].m==SKIN;
 }
 for(int dir:{1,w}){
   for(int y=0;y<h;y++)for(int x=0;x<w;x++){
     int i=y*w+x;
     if(!flesh[i]||x<9||y<9||x>=w-9||y>=h-9)continue;
     auto a=depths[i];V sum=a.light;float wt=1;
     for(int j=-7;j<=7;j++)if(j){
        int k=i+j*dir;
        if(!flesh[k])continue;
        float f=bell(j/4.7f)*s(.085f,0,abs(depths[k].z-a.z));
        wt+=f;sum+=depths[k].light*f;
     }
     work[i]=a.light+(sum/wt-a.light)*V{.73f,.45f,.28f};
   }
   for(int y=9;y<h-9;y++)for(int x=9;x<w-9;x++)if(flesh[y*w+x])depths[y*w+x].light=work[y*w+x];
 }
}
void Stage::run(int fi){
  frame=fi;float t=fi/FPS;verts.clear();faces.clear();G=this;Shot sh=shotAt(t);
  for(Who w:{JASON,ELENA,MARK}){Perf p=perform(w,t);if(!p.on)continue;
    feature::Player(*this,p).pose();dressUp(p,{w==ELENA?.385f:w==JASON?.372f:.385f,.515f,.420f,w==ELENA?.70f:.68f},t,w==ELENA?20:28,w==ELENA?70:60);}
  SetLook L{rgb(0x2b3550),rgb(0x5a3524),rgb(0x1d1a26),V{430,300,150},{V{330,200,90},V{320,70,60},V{90,190,300},V{250,235,210}},V{105,135,175},V{520,360,150},V{34,52,86},V{10,18,38}};
  barSet(L,t,sh.id);
  view(sh.eye*U,sh.aim*U,sh.width*U,sh.focus*U,34.f,sh.roll);
  sun(sh.id==2?V{.75f,.75f,1.05f}:sh.id==3?V{-.25f,1.0f,1.2f}:V{-.12f,.75f,1.1f},sh.keyAt*U,sh.span*U);
  softness=.26f;aoStrength=.62f;keep=.55f*U;bloom=.10f;grain=1.0f;vignette=.75f;exposure=1.0f;
  raster<true>();raster<false>();resolve();print();
}
int main(int argc,char** argv){
 if(argc!=5)return 2;
 Stage st('b',atoi(argv[1]),atoi(argv[2]));
 for(int i=0;i<atoi(argv[4]);i++)st.run(atoi(argv[3])+i);
}
