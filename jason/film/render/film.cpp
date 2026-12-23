// Data-driven film renderer. The set of a shot is baked once into a richly lit, lens-blurred plate; every frame
// draws only the cast, their shadows, weather and light on top. Units in the scene file are metres.
//   film scene.txt W H first last > rgb24       film scene.txt W H @frame > one frame
#include "cast.hpp"
#include "../../cpp3d/dof.hpp"
#include <cstring>
#include <fstream>
#include <map>
#include <memory>
#include <sstream>
#include <string>
struct Tex{int w=0,h=0;vector<unsigned char>d;V at(float u,float v)const{ // bilinear, sRGB values
  float x=sat(u)*(w-1),y=sat(v)*(h-1);int a=int(x),b=int(y);float fx=x-a,fy=y-b;int a1=min(a+1,w-1),b1=min(b+1,h-1);
  auto g=[&](int i,int j){const unsigned char*p=&d[(size_t(j)*w+i)*3];return V{float(p[0]),float(p[1]),float(p[2])};};
  return mix(mix(g(a,b),g(a1,b),fx),mix(g(a,b1),g(a1,b1),fx),fy);}
  V box(float u,float v,float r)const{if(r<=1.f/w)return at(u,v);V s{};for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++)s+=at(u+i*r*.5f,v+j*r*.5f);return s/9;}};
static map<string,shared_ptr<Tex>> texes;
shared_ptr<Tex> loadTex(const string&f){auto&t=texes[f];if(t)return t;t=make_shared<Tex>();FILE*fp=fopen(f.c_str(),"rb");if(!fp||fscanf(fp,"P6 %d %d 255",&t->w,&t->h)!=2){fprintf(stderr,"texture %s\n",f.c_str());exit(3);}fgetc(fp);t->d.resize(size_t(t->w)*t->h*3);if(!fread(t->d.data(),1,t->d.size(),fp))exit(3);fclose(fp);return t;}
struct PL{V p,c;float r;};
struct Fx{string k;vector<float>a;shared_ptr<Tex>t;};
struct Prim{string k;int m=0;vector<float>a;shared_ptr<Tex>t;};
struct Shot{
  int id=0,n=0;string bin;V eye,aim;float width=2,focus=3,ap=20,roll=0;Lights L;V keydir{.3f,.8f,1};float span=2.4f;V keyat{};
  V bg0{12,22,66},bg1{45,66,132},fog{40,50,95};float f0=6,f1=30,fa=.5f;vector<PL>pl;vector<Prim>prims;V sun{.3f,1,.4f},sunc{.5f,.45f,.4f},amb{.45f,.45f,.6f};float sunspan=12,contrast=1;
  vector<Look>cast;vector<int>layer;vector<Fx>fx;vector<Prim>dyn;V grade{1,1,1};float expo=1,sat_=1,vig=.6f,glowA=.22f,plateBlur=1,mono=0;
  vector<float>cur;int C=8;
  const float*frame(int f)const{return &cur[size_t(clamp(f,0,n-1))*(C+NP*cast.size())];}
};
static V rv(istream&s){V v;s>>v.x>>v.y>>v.z;return v;}
vector<Shot> load(const char*f){vector<Shot> r;ifstream in(f);string ln;if(!in){fprintf(stderr,"no scene\n");exit(3);}
  while(getline(in,ln)){istringstream s(ln);string k;if(!(s>>k)||k[0]=='#')continue;
    if(k=="shot"){r.emplace_back();s>>r.back().id>>r.back().n>>r.back().bin;continue;}
    Shot&c=r.back();
    if(k=="cam"){c.eye=rv(s);c.aim=rv(s);s>>c.width>>c.focus>>c.ap>>c.roll>>c.plateBlur;}
    else if(k=="key"){c.keydir=rv(s);c.L.key=rv(s);c.L.amb=rv(s);s>>c.span;c.keyat=rv(s);}
    else if(k=="rim"){c.L.rimdir=norm(rv(s));c.L.rim=rv(s);s>>c.L.rimAmt;}
    else if(k=="warm"){c.L.beacon=rv(s)*MT;c.L.warm=rv(s);s>>c.L.power;}
    else if(k=="sun"){c.sun=rv(s);c.sunc=rv(s);c.amb=rv(s);s>>c.sunspan;}
    else if(k=="bg"){c.bg0=rv(s);c.bg1=rv(s);}
    else if(k=="fog"){c.fog=rv(s);s>>c.f0>>c.f1>>c.fa;}
    else if(k=="pl"){PL p;p.p=rv(s)*MT;p.c=rv(s);s>>p.r;c.pl.push_back(p);}
    else if(k=="grade"){c.grade=rv(s);s>>c.expo>>c.sat_>>c.vig>>c.glowA>>c.mono;}
    else if(k=="fx"){Fx x;s>>x.k;if(x.k=="ovl"){string f;s>>f;x.t=loadTex(f);}float q;while(s>>q)x.a.push_back(q);c.fx.push_back(x);}
    else if(k=="cast"){Look l;int lay;s>>lay>>l.fem>>l.style>>l.outfit>>l.tie>>l.beard>>l.glasses>>l.earring>>l.lod>>l.chair>>l.jaw>>l.headw>>l.nose>>l.age>>l.brow>>l.stubble>>l.girth>>l.size>>l.tears;
      for(V*v:{&l.skin,&l.flush,&l.hair,&l.hair2,&l.iris,&l.lips,&l.coat,&l.coat2,&l.shirt,&l.tie1,&l.leg,&l.shoe})*v=rv(s);c.cast.push_back(l);c.layer.push_back(lay);}
    else{ // primitives:  [dyn] kind material [tex file] numbers...
      bool dy=k=="dyn";if(dy)s>>k;Prim p;p.k=k;s>>p.m;if(k=="quad"){string t;s>>t;if(t!="-")p.t=loadTex(t);}float q;while(s>>q)p.a.push_back(q);(dy?c.dyn:c.prims).push_back(p);}
  }
  for(auto&c:r){FILE*fp=fopen(c.bin.c_str(),"rb");c.cur.resize(size_t(c.n)*(c.C+NP*c.cast.size()));if(!fp||fread(c.cur.data(),4,c.cur.size(),fp)!=c.cur.size()){fprintf(stderr,"curves %s\n",c.bin.c_str());exit(3);}fclose(fp);}
  return r;}
static vector<shared_ptr<Tex>> bound;
static const int SM[]={S_MATTE,S_WOOD,S_GLOSS,S_METAL,S_GLASS,S_EMIT,S_FABRIC,S_STONE,S_WATER};
void build(Stage&d,const vector<Prim>&P,float t){
  for(auto&p:P){auto&a=p.a;int m=SM[p.m];auto g=[&](int i,float def=0){return i<(int)a.size()?a[i]:def;};V c{g(0)*MT,g(1)*MT,g(2)*MT};
    if(p.k=="box"&&(a[3]>2.f&&a[5]>1.5f)){ // ground: finely divided so that the part behind the camera can be dropped
      V h{g(3)*MT,g(4)*MT,g(5)*MT};V col{g(6),g(7),g(8)};d.grid(m,40,60,[&](float u,float v){return Vertex{c+V{(2*u-1)*h.x,h.y,(2*v-1)*h.z},col,V{u,v,0},Y};});}
    else if(p.k=="box"){V h{g(3)*MT,g(4)*MT,g(5)*MT};V col{g(6),g(7),g(8)};d.box(m,c,h,col,ry(g(9))*rx(g(10))*rz(g(11)));}
    else if(p.k=="rbox"){V h{g(3)*MT,g(4)*MT,g(5)*MT};V col{g(6),g(7),g(8)};M R=ry(g(9))*rx(g(10))*rz(g(11));float pw=.22f; // soft box
      d.globe(m,36,20,[&](V q,float,float){auto f=[&](float x){return copysignf(powf(fabsf(x),pw),x);};V e{f(q.x),f(q.y),f(q.z)};float l=max({fabsf(e.x),fabsf(e.y),fabsf(e.z),.001f});V z=mix(e/l,norm(e),.16f);V o{z.x*h.x,z.y*h.y,z.z*h.z};return Vertex{c+R*o,col,o};});}
    else if(p.k=="cyl"){V b{g(3)*MT,g(4)*MT,g(5)*MT};V col{g(8),g(9),g(10)};d.solid(m,c,b,g(6)*MT,col,g(7)*MT,28);}
    else if(p.k=="ball"){V h{g(3)*MT,g(4)*MT,g(5)*MT};d.ell(m,c,h,V{g(6),g(7),g(8)},ry(g(9)),int(g(10,20)));}
    else if(p.k=="rock"){V h{g(3)*MT,g(4)*MT,g(5)*MT};d.ell(m,c,h,V{g(6),g(7),g(8)},ry(g(9)),40,.28f);}
    else if(p.k=="ring"){d.ring(m,c,ry(g(3))*rx(g(4)),g(5)*MT,g(6)*MT,V{g(7),g(8),g(9)},48,8);}
    else if(p.k=="tube"){V b{g(3)*MT,g(4)*MT,g(5)*MT},e{g(6)*MT,g(7)*MT,g(8)*MT};d.tube(m,20,8,[&](float u){return bez(c,b,e,u);},V{g(10),g(11),g(12)},g(9)*MT);}
    else if(p.k=="drape"){ // curtain: centre-top x y z, half width, drop, yaw, folds, colour
      M R=ry(g(5));float w=g(3)*MT,h=g(4)*MT,f=g(6,9);V col{g(7),g(8),g(9)};d.grid(m,int(f*9),10,[&](float u,float v){float x=(2*u-1)*w,z=.055f*MT*sinf(u*f*tau)*(.6f+.4f*v)+.02f*MT*sinf(u*f*tau*2.3f+1);return Vertex{c+R*V{x,-h*v,z},col*(.86f+.14f*sinf(u*f*tau)),V{x,-h*v,0}};});}
    else if(p.k=="quad"){ // centre, half w, half h, yaw, pitch, roll, tint rgb, emissive flag in material 5
      M R=ry(g(5))*rx(g(6))*rz(g(7));V tint{g(8,1),g(9,1),g(10,1)};float w=g(3)*MT,h=g(4)*MT;int mm=m;float ti=-1;if(p.t){mm=m==S_EMIT?S_TEXEMIT:S_TEX;bound.push_back(p.t);ti=bound.size()-1;}
      int nn=p.t?1:8;d.grid(mm,nn,nn,[&](float u,float v){return Vertex{c+R*V{(2*u-1)*w,(1-2*v)*h,0},tint,V{u,v,ti},R*Z};});}
    (void)t;}
}
struct Img{int w=0,h=0;vector<V>c;vector<float>z;vector<unsigned char>m;};
// ---- the plate --------------------------------------------------------------------------------------------------
V plateSky(const Shot&S,V r){float k=s(-.12f,.42f,r.y);V c=mix(S.bg1,S.bg0,k);return c*(1+.05f*noise(r*V{5,22,6})+.03f*noise(r*V{17,60,17}));}
V plateShade(const Shot&S,Stage&d,int m,V p,V n,V v,V c,V uv,int x,int y,float z,V&spec){
  spec={};if(m==S_EMIT)return c;if(m==S_TEXEMIT)return bound[int(uv.z+.5f)]->box(uv.x,uv.y,z/d.cam.focal*.3f)*c;
  if(m==S_TEX)c=bound[int(uv.z+.5f)]->box(uv.x,uv.y,.0008f)*c;
  if(dot(n,v)<0)n=-n;float gl=0,pw=30,mt=0;
  V q=p/MT;
  if(m==S_WOOD){float g=noise(V{q.x*2.1f,q.y*(fabsf(n.y)>.7f?1.f:9.f),q.z*14})*.5f+noise(V{q.x*7,q.y*30,q.z*46})*.3f;c=c*(1+.16f*g);gl=.18f;pw=40;}
  else if(m==S_GLOSS){float g=noise(q*V{1.4f,1.4f,1.4f});c=c*(1+.07f*g);if(fabsf(n.y)>.8f){float a=frac(q.x/1.2f),b=frac(q.z/1.2f);if(min(min(a,1-a),min(b,1-b))<.007f)c=c*.72f;}gl=.5f;pw=120;}
  else if(m==S_METAL){gl=.75f;pw=60;mt=1;}
  else if(m==S_GLASS){gl=.9f;pw=200;}
  else if(m==S_FABRIC)c=c*(1+.05f*noise(q*160));
  else if(m==S_STONE){c=c*(1+.13f*noise(q*V{9,9,9})+.10f*noise(q*31)+.07f*noise(q*2.1f));}
  else if(m==S_WATER){n=norm(n+V{.10f*noise(V{q.x*2.2f,q.z*4.5f,1})+.05f*noise(V{q.x*7,q.z*15,3}),0,.10f*noise(V{q.x*2.4f,q.z*5,7})+.05f*noise(V{q.x*7,q.z*15,9})});gl=1;pw=90;}
  else if(m==S_MATTE)c=c*(1+.03f*noise(q*3)+.02f*noise(q*28));
  float sh=d.shade(p,n,16),ao=d.ao(x,y,n,z,1.0f,16,1.15f);V ld=d.lamp;
  float dl=sat(dot(n,ld)*.9f+.1f)*sh;V lit=S.amb*(.72f+.28f*n.y)*ao+S.sunc*dl;
  V rf=reflect(-v,n);spec=S.sunc*(sh*gl*powf(sat(dot(rf,ld)),pw)*1.2f);
  for(auto&l:S.pl){V to=l.p-p;float D=len(to);V a=to/max(.001f,D);float r=l.r*MT,f=1/(1+sq(D/r)*4)*sat(1.15f-D/(r*5));float w=sat(dot(n,a)*.75f+.25f);
    lit+=l.c*(f*w*(.35f+.65f*ao));spec+=l.c*(f*gl*powf(sat(dot(rf,a)),pw)*1.6f);}
  V o=c*lit+spec*(mt?1.f:1.f)*150*(mt?c/200.f:V{1,1,1});
  if(mt){float r=rf.y;o=o*.8f+c*(.10f+.35f*s(-.1f,.5f,r));}
  o=mix(o,S.fog,S.fa*s(S.f0*MT,S.f1*MT,z));return o;
}
void bake(const Shot&S,int W,int H,Img&out,float pad){
  auto D=make_unique<Stage>();Stage&d=*D;int pw=int(W*pad)&~1,ph=int(H*pad)&~1;d.size(pw,ph,2,1536);bound.clear();build(d,S.prims,0);
  V e=S.eye*MT,a=S.aim*MT;d.cam={e,orient(e-a)*rz(S.roll),len(e-a)*(W*2)/(S.width*MT)};d.aoStrength=.9f;d.softness=.10f;
  V cen=a;cen.y=1.2f*MT;d.sun(S.sun,cen,S.sunspan*MT);d.raster<true>();d.raster<false>();
  out.w=pw;out.h=ph;out.c.assign(size_t(pw)*ph,V{});out.z.assign(size_t(pw)*ph,1000);out.m.assign(size_t(pw)*ph,0);vector<float>coc(size_t(pw)*ph);
  vector<float>gl(size_t(pw)*ph);vector<V>nn(size_t(pw)*ph),pp(size_t(pw)*ph);float fo=S.focus*MT;
  for(int y=0;y<ph;y++)for(int x=0;x<pw;x++){V sum{};float zc=1000,g=0;int wat=0;V N0{},P0{};
    int done[4]={-1,-1,-1,-1};
    for(int k=0;k<4;k++){int px=2*x+(k&1),py=2*y+(k>>1);const Sample&q=d.samples[size_t(py)*d.rw+px];
      if(q.i<0){V r=norm(d.cam.axes*V{px-d.cx,d.cy-py,-d.cam.focal});sum+=plateSky(S,r);continue;}
      const Face&f=d.faces[q.i];const Vertex&A=d.verts[f.a],&B=d.verts[f.b],&C=d.verts[f.c];float u=q.u,v=q.v;auto it=[&](V a,V b,V c){return a*(1-u-v)+b*u+c*v;};(void)done;
      V p=it(A.p,B.p,C.p),n=norm(it(A.n,B.n,C.n)),sp;float z=1/q.w;sum+=plateShade(S,d,f.m,p,n,norm(d.cam.eye-p),it(A.col,B.col,C.col),it(A.uv,B.uv,C.uv),px,py,z,sp);
      if(z<zc){zc=z;N0=n;P0=p;}if(f.m==S_GLOSS||f.m==S_WATER)g+=.25f*(f.m==S_WATER?1.f:.55f)*(fabsf(n.y)>.7f);if(f.m==S_WATER)wat++;}
    size_t i=size_t(y)*pw+x;out.c[i]=sum*.25f;out.z[i]=zc;gl[i]=g;nn[i]=N0;pp[i]=P0;out.m[i]=wat>1;
    coc[i]=min(W*(26.f/1024.f),max(0.f,fabsf(zc-fo)-.5f*U)/zc*S.ap*W/1024)*S.plateBlur;}
  // mirror-like floors and water: march the depth buffer
  vector<V>src=out.c;
  for(int y=0;y<ph;y++)for(int x=0;x<pw;x++){size_t i=size_t(y)*pw+x;if(gl[i]<.05f)continue;V p=pp[i],n=nn[i];bool wa=out.m[i];
    if(wa){V q=p/MT;n=norm(V{.035f*noise(V{q.x*2.2f,q.z*6,1}),1,.05f*noise(V{q.x*2.4f,q.z*7,7})});}else n=norm(V{.006f*bipolar(i*3),1,.006f*bipolar(i*3+1)});
    V v=norm(p-d.cam.eye),r=reflect(v,n);float fr=.10f+.75f*powf(1-sat(-dot(v,n)),3.f);V hit=plateSky(S,r);float st=.05f*MT,t=st;
    for(int k=0;k<56;k++){V q=p+r*t;V c=d.cam.project(q);if(c.z<.1f)break;float X=(d.cx+d.cam.focal*c.x/c.z)*.5f,Y=(d.cy-d.cam.focal*c.y/c.z)*.5f;int a=int(X),b=int(Y);if(a<0||b<0||a>=pw||b>=ph)break;
      float z=out.z[size_t(b)*pw+a];if(z<900&&c.z>z&&c.z<z+.5f*MT+t*.1f){hit=src[size_t(b)*pw+a];break;}t*=1.085f;t+=.01f*MT;}
    out.c[i]=mix(out.c[i],hit,min(.85f,gl[i]*fr*1.5f));}
  lensBlur(pw,ph,out.c,out.z,coc,W*(26.f/1024.f));
}
// ---- cast ----------------------------------------------------------------------------------------------------
Pose poseOf(const Shot&S,const Look&K,const float*q){Pose P;float k=K.size;
  float hipH=3.34f;V root{q[0]*MT/U,q[1]*MT/U,q[2]*MT/U};P.root=root;P.sit=q[33];P.walk=q[23];P.phase=q[22];P.bodyYaw=q[3];
  float bob=P.walk*(-.05f+.045f*cosf(2*P.phase)),drop=P.sit*1.52f;Fr B=turnTo(root,q[3],0,0);
  V hp=B.at(0,hipH-drop+bob,P.sit*-.05f);P.hip=turnTo(hp,q[3]+.10f*P.walk*sinf(P.phase),.02f,.03f*P.walk*cosf(P.phase));
  Fr sp=turnTo(hp,q[3]+q[6],q[4],q[5]);V ne=sp.at(0,2.65f+.012f*q[30],0);
  P.chest=turnTo(ne,q[3]+q[6]-.08f*P.walk*sinf(P.phase),q[4],q[5]);
  P.head=turnTo(P.chest.at(0,.715f,.05f),q[7],q[8],q[9]);
  P.gaze=V{q[10],q[11],q[12]}*(MT);
  {V g=P.gaze/U;V d=nz(g-P.head.p);float gx=dot(d,P.head.x),gy=dot(d,P.head.y),gz=max(.05f,dot(d,P.head.z));float ax=.50f*tanhf(atan2f(gx,gz)/.50f),ay=.34f*tanhf(atan2f(gy,gz)/.34f);P.gaze=P.head.at(tanf(ax)*4,tanf(ay)*4,4)*U;}
  P.open=q[13];P.round=q[14];P.smile=q[15];P.asym=q[16];P.up=q[17];P.furrow=q[18];P.squint=q[19];P.blink=q[20];P.worry=q[21];
  P.wl={q[24],q[25],q[26]};P.wr={q[27],q[28],q[29]};P.hl=q[31];P.hr=q[32];(void)S;(void)k;return P;}
struct Layer{vector<V>c;vector<float>a,z;int x0=0,y0=0,x1=-1,y1=-1;};
void shadeCast(Stage&d,int W,int H,Layer&o){
  o.x0=clamp(d.bx0/2,0,W-1);o.y0=clamp(d.by0/2,0,H-1);o.x1=clamp(d.bx1/2,0,W-1);o.y1=clamp(d.by1/2,0,H-1);
  o.c.resize(size_t(W)*H);o.a.resize(size_t(W)*H);o.z.resize(size_t(W)*H);
  for(int y=o.y0;y<=o.y1;y++)for(int x=o.x0;x<=o.x1;x++){size_t i=size_t(y)*W+x;
    struct Gp{int m,n;V p,nn,uv,c;float z;int px,py;}gp[4];int ng=0,cov=0;float zc=1000;
    for(int k=0;k<4;k++){int px=2*x+(k&1),py=2*y+(k>>1);const Sample&q=d.samples[size_t(py)*d.rw+px];if(q.i<0)continue;cov++;
      const Face&f=d.faces[q.i];const Vertex&A=d.verts[f.a],&B=d.verts[f.b],&C=d.verts[f.c];float u=q.u,v=q.v,w=1-u-v;auto it=[&](const V&a,const V&b,const V&c){return a*w+b*u+c*v;};
      float z=1/q.w;zc=min(zc,z);V p=it(A.p,B.p,C.p),n=it(A.n,B.n,C.n);int g=0;for(;g<ng;g++)if(gp[g].m==f.m&&fabsf(gp[g].z/gp[g].n-z)<.05f&&dot(gp[g].nn,n)>0)break;
      if(g==ng)gp[ng++]={f.m,1,p,n,it(A.uv,B.uv,C.uv),it(A.col,B.col,C.col),z,px,py};
      else{Gp&G2=gp[g];G2.n++;G2.p+=p;G2.nn+=n;G2.uv+=it(A.uv,B.uv,C.uv);G2.c+=it(A.col,B.col,C.col);G2.z+=z;}}
    if(!cov){o.a[i]=0;continue;}V s{};
    for(int g=0;g<ng;g++){Gp&q=gp[g];float r=1.f/q.n;V p=q.p*r;V n=norm(q.nn);int m=q.m;V c;
      if(m>=S_MATTE){float h=.55f+.45f*sat(dot(n,d.lamp));c=(m==S_EMIT)?q.c*r:(m==S_TEXEMIT)?bound[int(q.uv.z*r+.5f)]->box(q.uv.x*r,q.uv.y*r,.001f)*(q.c*r):(m==S_TEX)?bound[int(q.uv.z*r+.5f)]->box(q.uv.x*r,q.uv.y*r,.001f)*(q.c*r)*h:d.material(m==S_METAL?GOLD:m==S_FABRIC?CLOTH:m==S_GLOSS||m==S_GLASS?SILK:MATTE,p,n,norm(d.cam.eye-p),q.c*r,q.uv*r,q.px,q.py,q.z*r);}
      else c=d.material(m,p,n,norm(d.cam.eye-p),q.c*r,q.uv*r,q.px,q.py,q.z*r);
      s+=c*float(q.n);}
    o.c[i]=s*.25f;o.a[i]=cov*.25f;o.z[i]=zc;}
}
void blurLayer(Layer&o,int W,int H,int r){if(o.x1<o.x0||r<1)return;int x0=max(0,o.x0-3*r),x1=min(W-1,o.x1+3*r),y0=max(0,o.y0-3*r),y1=min(H-1,o.y1+3*r);int w=x1-x0+1,h=y1-y0+1;
  struct P4{float r,g,b,a;};vector<P4>a(size_t(w)*h,P4{0,0,0,0}),b(size_t(w)*h);float zn=1000;
  for(int y=o.y0;y<=o.y1;y++)for(int x=o.x0;x<=o.x1;x++){size_t i=size_t(y)*W+x;if(o.a[i]>0){V c=o.c[i];a[size_t(y-y0)*w+x-x0]={c.x,c.y,c.z,o.a[i]};zn=min(zn,o.z[i]);}}
  auto pass=[&](int n,int m,int sx,int sy){float k=1.f/(2*r+1);
    for(int j=0;j<m;j++){P4 t{0,0,0,0};bool edge0=false;(void)edge0;auto at=[&](int i)->P4&{return a[size_t(j)*sy+size_t(clamp(i,0,n-1))*sx];};
      for(int i=-r;i<=r;i++){P4&q=at(i);t.r+=q.r;t.g+=q.g;t.b+=q.b;t.a+=q.a;}
      for(int i=0;i<n;i++){b[size_t(j)*sy+size_t(i)*sx]={t.r*k,t.g*k,t.b*k,t.a*k};P4&q=at(i+r+1),&e=at(i-r);t.r+=q.r-e.r;t.g+=q.g-e.g;t.b+=q.b-e.b;t.a+=q.a-e.a;}}
    swap(a,b);};
  for(int k=0;k<3;k++){pass(w,h,1,w);pass(h,w,w,1);}
  o.x0=x0;o.x1=x1;o.y0=y0;o.y1=y1;for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){size_t i=size_t(y)*W+x;P4 q=a[size_t(y-y0)*w+x-x0];o.c[i]={q.r,q.g,q.b};o.a[i]=min(1.f,q.a);o.z[i]=zn;}
}
// ---- frame ---------------------------------------------------------------------------------------------------
struct Film{
  int W,H;Img plate;int cached=-1;Stage d;vector<V>im;vector<float>zb;Layer la,lb;float pad=1.14f;V lastDir;
  Film(int w,int h):W(w),H(h){d.size(W,H,2,1024);im.resize(size_t(W)*H);zb.resize(size_t(W)*H);}
  void sprite(float x,float y,float r,V c,float z,float soft=1){ // additive soft disc
    int x0=max(0,int(x-r)),x1=min(W-1,int(x+r+1)),y0=max(0,int(y-r)),y1=min(H-1,int(y+r+1));float ir=1/max(.6f,r);
    for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){float q=(sq(i-x)+sq(j-y))*ir*ir;if(q>=1)continue;size_t k=size_t(j)*W+i;if(z>zb[k])continue;float w=soft>0?sq(1-q):1;im[k]+=c*w;}}
  void line(float x0,float y0,float x1,float y1,float w,V c,float z){int n=max(1,int(fabsf(y1-y0)));float dx=(x1-x0)/n,dy=(y1-y0)/n;
    for(int i=0;i<=n;i++){float x=x0+dx*i,y=y0+dy*i;int j=int(y);if(j<0||j>=H)continue;float t=float(i)/n;int a=int(floorf(x-w)),b=int(ceilf(x+w));for(int u=max(0,a);u<=min(W-1,b);u++){float k=sat(w+.5f-fabsf(u-x));size_t q=size_t(j)*W+u;if(k>0&&z<=zb[q])im[q]+=c*(k*(.3f+.7f*t));}}}
  void render(const Shot&S,int idx,int f){
    if(cached!=idx){bake(S,W,H,plate,pad);cached=idx;}
    const float*q=S.frame(f);float zc=q[0],sx=q[1]*W,sy=q[2]*W,zbg=q[3],bx=q[4]*W,by=q[5]*W,flick=q[6];float t=f/24.f+S.id*7.3f;
    // background: similarity transform of the plate; water shimmers
    float k=1/zbg,cx=(plate.w-1)*.5f,cy=(plate.h-1)*.5f,hx=(W-1)*.5f,hy=(H-1)*.5f;
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){float u=cx+(x-hx-bx)*k,v=cy+(y-hy-by)*k;int a=clamp(int(u),0,plate.w-2),b=clamp(int(v),0,plate.h-2);size_t j=size_t(b)*plate.w+a;
      if(plate.m[j]){float dz=plate.z[j];float am=min(5.f,260.f/dz)*W/1920;u+=am*sinf(v*.21f*1920/W+t*2.1f+3*sinf(u*.011f));v+=am*.6f*sinf(v*.33f*1920/W-t*1.7f+u*.02f);a=clamp(int(u),0,plate.w-2);b=clamp(int(v),0,plate.h-2);j=size_t(b)*plate.w+a;}
      float fx=sat(u-a),fy=sat(v-b);size_t i=size_t(y)*W+x;const V&A=plate.c[j],&B=plate.c[j+1],&C=plate.c[j+plate.w],&D=plate.c[j+plate.w+1];
      float w0=(1-fx)*(1-fy),w1=fx*(1-fy),w2=(1-fx)*fy,w3=fx*fy;im[i]={A.x*w0+B.x*w1+C.x*w2+D.x*w3,A.y*w0+B.y*w1+C.y*w2+D.y*w3,A.z*w0+B.z*w1+C.z*w2+D.z*w3};zb[i]=plate.z[j];}
    V e=S.eye*MT,a=S.aim*MT;d.cam={e,orient(e-a)*rz(S.roll),len(e-a)*(W*2)/(S.width*MT)*zc};d.cx=.5f*(d.rw-1)+sx*2;d.cy=.5f*(d.rh-1)+sy*2;d.L=S.L;d.L.power=S.L.power*flick;
    auto proj=[&](V p){V c=d.cam.project(p*MT);float iz=1/max(.02f,c.z);return V{(d.cx+d.cam.focal*c.x*iz)*.5f,(d.cy-d.cam.focal*c.y*iz)*.5f,c.z};};
    // soft contact shadows on the ground
    if(!S.cast.empty()){V ex=d.cam.axes.x,ey=d.cam.axes.y,ez=d.cam.axes.z;
      for(size_t c=0;c<S.cast.size();c++){const float*g=q+S.C+NP*c;if(g[34]<.5f||g[35]>.5f)continue;V r{g[0],g[1],g[2]};V s0=proj(r);float R=.62f*MT*d.cam.focal/max(.1f,s0.z)*.5f;if(s0.z<.5f||s0.y-R*.6f>H)continue;
        int x0=max(0,int(s0.x-R*1.6f)),x1=min(W-1,int(s0.x+R*1.6f)),y0=max(0,int(s0.y-R)),y1=min(H-1,int(s0.y+R));
        for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){size_t i=size_t(y)*W+x;V dir=ex*(x*2-d.cx)+ey*(d.cy-y*2)-ez*d.cam.focal;if(dir.y>-1e-4f)continue;float tt=(r.y*MT-e.y)/dir.y;V p=e+dir*tt;V o=p/MT-r;float z=-dot(p-e,ez);if(fabsf(z-zb[i])>.12f*MT)continue;
          float D=sqrtf(sq(o.x)+sq(o.z));float k=.62f*expf(-sq(D/.23f))+.24f*expf(-sq(D/.55f));im[i]=im[i]*(1-k);}}}
    for(int pass=0;pass<2;pass++){ // sharp cast first, blurred foreground second
      d.clear();if(pass==0){bound.clear();build(d,S.dyn,t);}bool any=pass==0&&!S.dyn.empty();V cen{};int nc=0;
      for(size_t c=0;c<S.cast.size();c++){if((S.layer[c]>0)!=(pass==1))continue;const float*g=q+S.C+NP*c;if(g[34]<.5f)continue;any=true;size_t v0=d.verts.size();Pose P=poseOf(S,S.cast[c],g);person(d,S.cast[c],P,t);
        if(fabsf(S.cast[c].size-1)>.002f){V o=P.root*U;for(size_t v=v0;v<d.verts.size();v++)d.verts[v].p=o+(d.verts[v].p-o)*S.cast[c].size;}
        cen+=P.head.p*U;nc++;}
      if(!any)continue;
      d.sun(S.keydir,nc?cen/float(nc)-V{0,.8f*U,0}:a,S.span*MT);d.raster<true>();d.raster<false>();Layer&l=pass?lb:la;shadeCast(d,W,H,l);
      if(pass)blurLayer(l,W,H,int(W*.0042f*S.ap/20+.5f));
      for(int y=l.y0;y<=l.y1;y++)for(int x=l.x0;x<=l.x1;x++){size_t i=size_t(y)*W+x;if(l.a[i]<=0)continue;if(!pass&&zb[i]<l.z[i]-.02f*MT)continue;im[i]=im[i]*(1-l.a[i])+l.c[i];if(l.a[i]>.5f)zb[i]=l.z[i];}
    }
    for(auto&x:S.fx)effect(S,x,t,f,proj);
    finish(S,f);
  }
  template<class Pr>void effect(const Shot&S,const Fx&x,float t,int f,Pr proj){const auto&a=x.a;float px=W/1920.f;auto g=[&](int i,float d=0){return i<(int)a.size()?a[i]:d;};
    if(x.k=="ovl"){ // printed or on-screen text: white adds light, position and size in frame units, optional fade
      float X=g(0)*W,Y=g(1)*H,w=g(2,1)*W,h=g(3,1)*H,fi=g(4,0),k=fi>0?sat((f/24.f-g(5))/fi):1;if(k<=0)return;for(int y=max(0,int(Y));y<min(H,int(Y+h));y++)for(int i=max(0,int(X));i<min(W,int(X+w));i++){V c=x.t->at((i+.5f-X)/w,(y+.5f-Y)/h);float m=max({c.x,c.y,c.z})/255*k;V&o=im[size_t(y)*W+i];o=o*(1-m)+c*k;}return;}
    if(x.k=="rain"){int n=g(0);float zn=g(1)*MT,zf=g(2)*MT;V c{g(3),g(4),g(5)};float slant=g(6,.06f);
      for(int i=0;i<n;i++){float dep=rr(i,3),z=mix(zn,zf,dep),sc=1/(1+3*dep),sp=(1.9f+.7f*rr(i,5))*sc*1.6f;float y=frac(rr(i,2)+t*sp)*1.3f-.2f,X=rr(i,1)*1.1f+slant*(y)*1.f;float L=.10f*sc*(.7f+.6f*rr(i,6));
        line(X*W-slant*L*W,(y-L)*H,X*W,y*H,(.5f+.55f*sc)*px,c*(.25f+.75f*sc),z);}}
    else if(x.k=="splash"){int n=g(0);V c{g(1),g(2),g(3)};for(int i=0;i<n;i++){float p=frac(t*2.2f+rr(i,1));int cyc=int(t*2.2f+rr(i,1));V w{mix(g(4),g(5),rr(i,cyc*3+7)),g(8,0),mix(g(6),g(7),rr(i,cyc*3+8))};V s=proj(w);if(s.z<.3f)continue;float r=p*34*px/s.z*3;for(int k=0;k<10;k++){float q=k*.628f;sprite(s.x+r*cosf(q),s.y+r*.3f*sinf(q),1.2f*px,c*(1-p),s.z-.1f);}}}
    else if(x.k=="motes"){int n=g(0);V c{g(1),g(2),g(3)};V lo{g(4),g(5),g(6)},hi{g(7),g(8),g(9)};float sp=g(10,1);for(int i=0;i<n;i++){V w{mix(lo.x,hi.x,rr(i,1))+.06f*sinf(t*.5f*sp+i*1.7f),mix(lo.y,hi.y,rr(i,2))+.05f*sinf(t*.7f*sp+i),mix(lo.z,hi.z,rr(i,3))};V s=proj(w);if(s.z<.4f)continue;sprite(s.x,s.y,(3.5f+9*sq(rr(i,4)))*px*3.5f/max(2.f,s.z)*1.6f,c*(.35f+.65f*sq(sinf(t*.8f+i*2.1f)))*(.3f+.7f*rr(i,5)),s.z);}}
    else if(x.k=="embers"){int n=g(0);V c{g(1),g(2),g(3)};V lo{g(4),g(5),g(6)},hi{g(7),g(8),g(9)};float up=g(10,.5f);for(int i=0;i<n;i++){float L=2+3*rr(i,6),p=frac(t/L+rr(i,7));V w{mix(lo.x,hi.x,rr(i,1))+.25f*sinf(t*1.1f+i)*p,mix(lo.y,hi.y,up>0?p:1-p),mix(lo.z,hi.z,rr(i,3))};V s=proj(w);if(s.z<.4f)continue;sprite(s.x,s.y,(2.5f+4*rr(i,4))*px*5/max(2.5f,s.z),c*(sinf(pi*p)*(.6f+.4f*sinf(t*9+i*3))),s.z);}}
    else if(x.k=="smoke"){int n=g(0);V c{g(1),g(2),g(3)};V o{g(4),g(5),g(6)};float r0=g(7),r1=g(8),rise=g(9),drift=g(10);for(int i=0;i<n;i++){float L=5+3*rr(i,1),p=frac(t/L+rr(i,2));V w=o+V{drift*p+.3f*r1*rs(i,3)*p+.12f*r1*sinf(t*.6f+i),rise*p,.2f*rs(i,4)};V s=proj(w);if(s.z<.4f)continue;sprite(s.x,s.y,mix(r0,r1,p)*MT*d.cam.focal*.5f/s.z,c*(sinf(pi*powf(p,.7f))),s.z);}}
    else if(x.k=="fire"){int n=g(0);V o{g(1),g(2),g(3)};float w=g(4),h=g(5);for(int i=0;i<n;i++){float L=.5f+.5f*rr(i,1),p=frac(t/L+rr(i,2));V q=o+V{w*rs(i,3)*(1-.6f*p)+.05f*sinf(t*7+i),h*p*(.6f+.6f*rr(i,5)),.15f*rs(i,4)};V s=proj(q);if(s.z<.4f)continue;float r=(.16f+.10f*rr(i,6))*h*(1-.65f*p)*MT*d.cam.focal*.5f/s.z;sprite(s.x,s.y,r,mix(V{250,150,45},V{190,40,10},p)*(.34f*(1-p)*min(1.f,p*8)),s.z);}}
    else if(x.k=="twinkle"){int n=g(0);V lo{g(1),g(2),g(3)},hi{g(4),g(5),g(6)};float r=g(7),gain=g(8,1);static const V col[4]={{235,150,60},{220,95,95},{110,150,235},{240,205,130}};for(int i=0;i<n;i++){V w{mix(lo.x,hi.x,rr(i,1)),mix(lo.y,hi.y,sq(rr(i,2))),mix(lo.z,hi.z,rr(i,3))};V s=proj(w);if(s.z<.4f)continue;float tw=.62f+.38f*sinf(t*(1+2.6f*rr(i,4))+i*2);sprite(s.x,s.y,r*(.5f+rr(i,5))*px,col[int(rr(i,6)*3.99f)]*(tw*gain),s.z,.6f);}}
    else if(x.k=="cars"){int n=g(0);float y=g(1),z=g(2),x0=g(3),x1=g(4),r=g(5);for(int i=0;i<n;i++){float sp=(i&1?1:-1)*(.05f+.05f*rr(i,1)),p=frac(rr(i,2)+t*sp);V s=proj({mix(x0,x1,p),y+.02f*rr(i,3),z+.6f*(i&1)});for(int k=-1;k<=1;k+=2)sprite(s.x+k*r*1.2f*px,s.y,r*px,i&1?V{255,225,170}:V{255,60,50},s.z);}}
    else if(x.k=="beam"){ // light shaft: from point, to point, widths, colour
      V A=proj({g(0),g(1),g(2)}),B=proj({g(3),g(4),g(5)});float w0=g(6)*px,w1=g(7)*px;V c{g(8),g(9),g(10)};float dy=B.y-A.y;if(fabsf(dy)<1)return;for(int y=max(0,int(min(A.y,B.y)));y<min(H,int(max(A.y,B.y)));y++){float u=(y-A.y)/dy,m=mix(A.x,B.x,u),w=mix(w0,w1,u);for(int X=max(0,int(m-w));X<min(W,int(m+w));X++){float q=(X-m)/w;size_t i=size_t(y)*W+X;float n=.8f+.2f*sinf(q*7+t*.4f)*sinf(q*3-t*.25f);if(zb[i]>min(A.z,B.z)*.8f)im[i]+=c*(sq(1-q*q)*(1-.75f*u)*n);}}}
    else if(x.k=="pulse"){ // revolving lamp: colours a and b alternate over the whole frame from a side
      V c0{g(0),g(1),g(2)},c1{g(3),g(4),g(5)};float X=g(6)*W,Y=g(7)*H,hz=g(8,1.1f),amt=g(9,1);float p=sinf(t*hz*tau);V c=p>0?c0:c1;float k=powf(fabsf(p),1.6f)*amt;float R=1.f/(W*.62f);
      for(int y=0;y<H;y++)for(int xx=0;xx<W;xx++){size_t i=size_t(y)*W+xx;float q=1/(1+(sq(xx-X)+sq(y-Y))*R*R*5);im[i]+=(im[i]*V{c.x/160,c.y/160,c.z/160}+c*.10f)*(q*k);}}
    else if(x.k=="flick"){float k=1+g(0)*(noise(V{t*g(1,6),3,1}));for(auto&c:im)c=c*k;}
    else if(x.k=="flash"){ // camera flashes at pseudo random moments
      int per=int(g(0,40));int c=f/per;int at=int(rr(c+S.id,5)*(per-8));int k=f-c*per-at;if(k>=0&&k<5){float m=(k==0?.85f:k==1?.55f:.3f/(k))*g(1,1);V s=proj({g(2)+g(5)*rs(c,9),g(3),g(4)});for(int y=0;y<H;y++)for(int xx=0;xx<W;xx++){size_t i=size_t(y)*W+xx;float q=1/(1+(sq(xx-s.x)+sq(y-s.y))/sq(W*.22f));im[i]=im[i]*(1+.5f*m)+V{225,232,255}*(m*(q*.9f+.06f));}}}
    else if(x.k=="scan"){for(int y=0;y<H;y++){float k=(y/(max(1,int(3*px)))%2)?.86f:1.06f;float r=y==int(frac(t*.11f)*H)?1.5f:1;for(int xx=0;xx<W;xx++){V&c=im[size_t(y)*W+xx];float l=.3f*c.x+.55f*c.y+.15f*c.z;l+=11*bipolar(f*7919u+y*W+xx);c=V{l*g(0,.86f),l*g(1,1.02f),l*g(2,.95f)}*(k*r);}}}
    else if(x.k=="glow2"){V s=proj({g(0),g(1),g(2)});float r=g(3)*MT*d.cam.focal*.5f/max(.3f,s.z);V c{g(4),g(5),g(6)};float fl=1+g(7)*noise(V{t*5,1,7});sprite(s.x,s.y,r,c*fl,s.z+g(8,30)*MT);}
  }
  vector<V>gl,gm;
  void finish(const Shot&S,int f){
    int sw=(W+3)/4,sh=(H+3)/4;gl.assign(size_t(sw)*sh,V{});gm.resize(gl.size());
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){const V&c=im[size_t(y)*W+x];float l=.3f*c.x+.53f*c.y+.17f*c.z;if(l>132)gl[size_t(y/4)*sw+x/4]+=c*(s(132,235,l)/16);}
    int r=max(1,sw/50);auto blur=[&](int w,int h,int sx,int sy){float k=1.f/(2*r+1);for(int y=0;y<h;y++){auto at=[&](int x)->V&{return gl[size_t(y)*sy+size_t(clamp(x,0,w-1))*sx];};V t{};for(int j=-r;j<=r;j++)t+=at(j);for(int x=0;x<w;x++){gm[size_t(y)*sy+size_t(x)*sx]=t*k;t+=at(x+r+1)-at(x-r);}}swap(gl,gm);};
    for(int n=0;n<3;n++){blur(sw,sh,1,sw);blur(sh,sw,sw,1);}
    static vector<unsigned char>out;out.resize(size_t(W)*H*3);float iw=1.f/W,ih=1.f/H,ga=S.glowA*1.5f;
    for(int y=0;y<H;y++){float v=max(0.f,(y-1.5f)*.25f);int b=min(int(v),sh-1),b1=min(b+1,sh-1);float fy=v-b;
      for(int x=0;x<W;x++){float u=max(0.f,(x-1.5f)*.25f);int a=min(int(u),sw-1),a1=min(a+1,sw-1);float fx=u-a;size_t i=size_t(y)*W+x;
        V g=mix(mix(gl[size_t(b)*sw+a],gl[size_t(b)*sw+a1],fx),mix(gl[size_t(b1)*sw+a],gl[size_t(b1)*sw+a1],fx),fy);V c=im[i]+g*ga;
        float vg=sq(x*iw-.5f)+sq(y*ih-.5f);c=c*S.grade*(S.expo*(1-S.vig*vg));float l=.3f*c.x+.55f*c.y+.15f*c.z;c=V{l,l,l}+(c-V{l,l,l})*S.sat_;
        // gentle S-curve and film shoulder
        float n=(rnd(uint32_t(i)+uint32_t(f)*HZ)-.5f)*2.6f;auto cv=[&](float q){q=q<0?0:q;q=q/255;q=q+.10f*(q*q*(3-2*min(q,1.f))-q)*(q<1);q*=255;if(q>214)q=214+41*(1-expf(-(q-214)/41));q+=n+.5f;return (unsigned char)(q<0?0:q>255?255:q);};
        out[i*3]=cv(c.x);out[i*3+1]=cv(c.y);out[i*3+2]=cv(c.z);}}
    fwrite(out.data(),1,out.size(),stdout);
  }
};
int main(int argc,char**argv){
  if(argc<5)return 2;auto S=load(argv[1]);int W=atoi(argv[2]),H=atoi(argv[3]);Film F(W,H);
  auto one=[&](int g){int b=0;for(size_t i=0;i<S.size();i++){if(g<b+S[i].n){F.render(S[i],i,g-b);return;}b+=S[i].n;}};
  if(argv[4][0]=='@'){one(atoi(argv[4]+1));return 0;}
  for(int g=atoi(argv[4]);g<atoi(argv[5]);g++)one(g);
}
