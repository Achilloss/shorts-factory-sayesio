#pragma once
// "The Wedding Tie": one staging, shared by three looks. Units are head heights (HH), +Y up, +Z to the lens.
// The including file provides V, the constant U (engine units per HH) and
//   template<class F> void mesh(int q,int nu,int nv,F f,bool wrap)   with f(u,v) -> MV in HH world space.
#include "lips.hpp"
enum Q{Q_SKIN,Q_HAIR,Q_WOOL,Q_SHIRT,Q_SATIN,Q_GOLD,Q_WALL,Q_GLOW,Q_WOOD};
enum Who{JASON,ELENA,MARK};
struct MV{V p,c;float u=0,v=0;};
template<class F>void mesh(int q,int nu,int nv,F f,bool wrap);
inline float ss(float a,float b,float x){x=(x-a)/(b-a);x=x<0?0:x>1?1:x;return x*x*(3-2*x);}
inline float hump(float x){return expf(-x*x);}
inline float up4(float a,float b,float c,float d,float x){return ss(a,b,x)*(1-ss(c,d,x));}
inline V nz(V a){return a*(1/sqrtf(max(1e-18f,dot(a,a))));}
inline V lrp(V a,V b,float t){return a+(b-a)*t;}
inline float lrp(float a,float b,float t){return a+(b-a)*t;}
inline float rr(int i,int j=0){unsigned x=i*1973u+j*9277u+26699u;x=(x<<13)^x;x=x*(x*x*15731u+789221u)+1376312589u;return float(x&0xffffff)/0xffffff;}
inline float rs(int i,int j=0){return rr(i,j)*2-1;}
struct Fr{V p,x,y,z;V dir(float a,float b,float c)const{return x*a+y*b+z*c;}V at(float a,float b,float c)const{return p+dir(a,b,c);}V at(V q)const{return at(q.x,q.y,q.z);}};
inline Fr turnTo(V p,float yaw,float pit,float rol){ // yaw>0 faces +x, pit>0 looks down
  float a=sinf(yaw),b=cosf(yaw),c=sinf(pit),d=cosf(pit),e=sinf(rol),f=cosf(rol);
  auto R=[&](V q){V r{q.x*f-q.y*e,q.x*e+q.y*f,q.z};r=V{r.x,r.y*d-r.z*c,r.z*d+r.y*c};return V{r.x*b+r.z*a,r.y,r.z*b-r.x*a};};
  return {p,R(V{1,0,0}),R(V{0,1,0}),R(V{0,0,1})};}
struct Perf{Who who;Fr head,chest;V gaze;float open=0,round=0,smile=0,asym=0,up=0,furrow=0,squint=0,blink=0,worry=0;bool on=true;};
struct Shot{int id;float k;V eye,aim;float width;V focus;float roll=0;V keyAt;float span;};
constexpr float FPS=24;
// ---- timeline -------------------------------------------------------------------------------------------------
constexpr float C1=2.62f,C2=4.42f; // cuts, seconds
inline Shot shotAt(float t){
  Shot s;
  if(t<C1){float k=t/C1;s={1,k,{.15f-.25f*k,.14f,11.f},{0,-.17f,0},4.9f-.45f*k,{.75f,0,.3f},0,{0,-.2f,0},6.f};}
  else if(t<C2){float k=(t-C1)/(C2-C1);s={2,k,{2.3f,.02f,7.6f},{-.66f+.05f*k,-.07f,0},3.25f-.3f*k,{-1.0f,0,.35f},.0f,{-1,-.2f,0},4.2f};}
  else{float k=(t-C2)/(8-C2),r=ss(5.05f,5.75f,t);
    s={3,k,{-2.2f+.12f*k,.05f,7.6f},{1.75f+.42f*r,-.17f+.02f*r,-.4f},3.72f-.55f*ss(5.1f,8,t),lrp(V{.92f,0,.35f},V{3.52f,.05f,-2.0f},r),0,{2.2f,-.2f,-1},7.6f};}
  return s;
}
inline float blinkAt(float t,std::initializer_list<float> at){float b=0;for(float c:at)b=max(b,hump((t-c)/.062f)*1.02f);return min(1.f,b);}
inline Perf perform(Who w,float t){
  Shot s=shotAt(t);Perf p;p.who=w;
  int f=min(191,max(0,int(t*FPS+.5f)));p.open=lipOpen[w][f];p.round=lipRound[w][f];
  float life=t*1.9f+w*2.1f,sx=.012f*sinf(life),sy=.008f*sinf(life*1.31f+1);
  if(w==JASON){
    float turn=.94f,lean=.03f*ss(2.9f,4.2f,t);
    float yaw=turn-.03f*sinf(life*.7f)-.07f*p.open*.4f,pit=.03f+.07f*ss(2.7f,3.0f,t)-.05f*up4(3.0f,3.25f,3.6f,3.9f,t)+.03f*p.open;
    p.head=turnTo({-1.08f+sx+lean,.05f+sy,.0f},yaw,pit,-.03f+.05f*ss(2.7f,3.3f,t)+.012f*sinf(life));
    p.chest=turnTo({-1.13f+sx*.4f,-.755f+.012f*sinf(life*.8f),-.10f},.70f,.02f,0);
    p.gaze={.98f,.02f,.45f};
    p.blink=blinkAt(t,{1.25f,2.78f,3.62f});
    p.smile=.42f*up4(2.65f,2.8f,3.1f,3.5f,t);p.asym=.5f*up4(2.65f,2.8f,3.2f,3.6f,t);
    p.furrow=.35f+.65f*ss(3.1f,3.5f,t);p.squint=.22f+.25f*ss(3.0f,3.5f,t);p.up=.15f*up4(2.7f,2.8f,3.0f,3.3f,t);
  }else if(w==ELENA){
    float caught=ss(4.75f,4.95f,t),dart=up4(1.05f,1.15f,1.75f,1.9f,t),side=ss(5.0f,5.14f,t),turned=ss(5.2f,5.75f,t);
    float yaw=-.94f+.05f*sinf(life*.8f)+.10f*dart+.34f*turned,pit=-.01f-.05f*hump((t-.35f)/.2f)+.05f*dart+.035f*p.open-.03f*caught;
    p.head=turnTo({1.0f+sx*(1-.8f*caught),-.02f+sy-.012f*caught,.0f},yaw,pit,.06f-.05f*dart+.05f*sinf(life*.6f)*(1-caught));
    p.chest=turnTo({1.05f+sx*.4f,-.86f+.012f*sinf(life*.8f)+.02f*caught,-.10f},-.66f,.02f,0);
    V him{-1.0f,.05f,.45f},away{-.2f,-1.0f,3.4f},back{6.5f,.15f,1.2f};
    p.gaze=lrp(lrp(him,away,dart),back,side);
    p.blink=blinkAt(t,{.12f,1.08f,2.05f,4.62f,5.62f});
    p.smile=(.55f*ss(.0f,.5f,t)+.0f)*(1-ss(4.5f,4.8f,t))*(1-.5f*dart);
    p.up=.35f*up4(.15f,.3f,.6f,1.0f,t)+.25f*dart+.95f*caught;p.worry=.25f*dart+.8f*caught;p.open=max(p.open,.16f*caught);
  }else{
    float see=ss(5.55f,5.95f,t),k=s.id==3;
    float yaw=k?lrp(.75f,-.42f,ss(5.35f,5.85f,t)):2.5f,pit=.05f-.07f*see+.04f*p.open;
    V at=k?V{3.72f,.06f,-2.5f}:V{.12f,-.02f,-4.4f};
    p.head=turnTo(at+V{sx,sy,0},yaw+.02f*sinf(life),pit,.05f-.09f*see);
    p.chest=turnTo(at+V{.02f,-.80f+.01f*sinf(life*.8f)+.025f*up4(5.8f,6.0f,6.3f,7,t),-.1f},k?lrp(.02f,-.30f,see):2.7f,.0f,0);
    V look=lrp(V{7,-.2f,2.f},V{-1.5f,.1f,4.5f},ss(5.25f,5.45f,t));p.gaze=k?look:V{4,0,-9};
    p.blink=blinkAt(t,{5.42f,6.12f,7.45f});
    p.smile=.75f*(1-ss(5.75f,6.15f,t));p.asym=.4f*(1-see);p.up=.85f*ss(5.8f,6.0f,t);p.worry=.75f*ss(6.0f,6.5f,t);
    p.open=max(p.open,.18f*up4(5.8f,5.95f,6.3f,6.5f,t));
    if(s.id==2)p.on=false;
  }
  if(w==ELENA&&s.id==2)p.on=false;
  // eyes never roll past a natural angle: keep the target inside a cone around the face
  V d=nz(p.gaze-p.head.p);float gx=dot(d,p.head.x),gy=dot(d,p.head.y),gz=max(.05f,dot(d,p.head.z));
  float ax=atan2f(gx,gz),ay=atan2f(gy,gz);ax=.50f*tanhf(ax/.50f);ay=.34f*tanhf(ay/.34f);
  p.gaze=p.head.at(tanf(ax)*4,tanf(ay)*4,4);
  return p;
}
// ---- generic mesh helpers -------------------------------------------------------------------------------------
template<class L,class N,class R>void ribbon(int q,int seg,int sides,L line,N out,R rad,float flat,V col){
  mesh(q,sides,seg,[&](float u,float v){
    V a=line(v),d=nz(line(min(1.f,v+.012f))-line(max(0.f,v-.012f))),n=out(v),x=nz(cross(d,n)),y=cross(x,d);
    float r=rad(v),h=u*6.2831853f;return MV{a+x*(cosf(h)*r)+y*(sinf(h)*r*flat),col,u,v};},true);}
inline void ball(int q,V p,V r,V col,int n=16){
  mesh(q,n,n/2+1,[&](float u,float v){float a=u*6.2831853f,b=(v-.5f)*3.1412f;return MV{p+V{r.x*sinf(a)*cosf(b),r.y*sinf(b),r.z*cosf(a)*cosf(b)},col,u,v};},true);}
inline void slab(int q,V c,V h,V col){
  for(int k=0;k<3;k++)for(float s:{-1.f,1.f})mesh(q,1,1,[&](float u,float v){float a=2*u-1,b=2*v-1;
    V n=k==0?V{s,a,b}:k==1?V{b,s,a}:V{a,b,s};return MV{c+V{n.x*h.x,n.y*h.y,n.z*h.z},col,u,v};},false);}
// ---- wardrobe -------------------------------------------------------------------------------------------------
struct Palette{V skin,flush,hair,hair2,iris,lips,coat,coat2,shirt,tie;};
extern Palette pal[3];
struct Ring{float y,w,d,z;};
inline Ring ringAt(const Ring*k,int n,float y){
  int i=0;while(i<n-2&&y>k[i+1].y)i++;
  float t=(y-k[i].y)/(k[i+1].y-k[i].y);t=t<0?0:t>1?1:t;
  auto g=[&](float Ring::*m){float a=k[max(0,i-1)].*m,b=k[i].*m,c=k[i+1].*m,d=k[min(n-1,i+2)].*m;
    return b+.5f*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*(b-c)+d-a)));};
  return {y,max(.01f,g(&Ring::w)),max(.01f,g(&Ring::d)),g(&Ring::z)};}
// y is measured from the pit of the neck
static const Ring male[]={{-2.6f,.74f,.42f,0},{-1.7f,.76f,.43f,.02f},{-1.0f,.84f,.47f,.04f},{-.55f,.90f,.46f,.03f},{-.26f,.89f,.38f,-.01f},{-.08f,.76f,.30f,-.04f},{.05f,.50f,.245f,-.06f},{.15f,.27f,.205f,-.07f},{.25f,.205f,.19f,-.07f}};
static const Ring lady[]={{-2.6f,.60f,.42f,0},{-1.7f,.48f,.33f,.0f},{-1.15f,.53f,.36f,.02f},{-.75f,.60f,.40f,.05f},{-.42f,.66f,.32f,.0f},{-.17f,.665f,.25f,-.04f},{-.02f,.54f,.21f,-.06f},{.08f,.30f,.18f,-.07f},{.17f,.180f,.168f,-.07f},{.27f,.150f,.150f,-.07f}};
struct Body{
  const Perf&P;const Ring*k;int n;bool f;float topY;
  Body(const Perf&p):P(p),f(p.who==ELENA){k=f?lady:male;n=f?10:9;topY=.25f;}
  V on(float a,float y,float off=0)const{
    Ring r=ringAt(k,n,y);float sw=sinf(a),cw=cosf(a);
    float z=r.z+(r.d+off)*cw;
    if(f&&cw>0)z+=.105f*hump((y+.72f)/.2f)*(hump((r.w*sw-.24f)/.17f)+hump((r.w*sw+.24f)/.17f));
    return P.chest.at((r.w+off)*sw,y+off*ss(-.3f,.1f,y),z);}
  V onX(float x,float y,float off)const{Ring r=ringAt(k,n,y);float q=x/r.w;q=q<-.99f?-.99f:q>.99f?.99f:q;return on(asinf(q),y,off);}
  void neck()const{
    V a=P.chest.at(0,.12f,-.07f),b=P.head.at(0,-.26f,-.10f),c=lrp(a,b,.5f)+P.chest.z*.0f;
    float r0=f?.170f:.222f,r1=f?.158f:.205f;
    mesh(Q_SKIN,48,20,[&](float u,float v){float h=u*6.2831853f;V q=lrp(lrp(a,c,v),lrp(c,b,v),v);
      float r=lrp(r0,r1,v)-.035f*sq(sq(1-v));V x=nz(lrp(P.chest.x,P.head.x,v)),z=nz(lrp(P.chest.z,P.head.z,v));
      float cord=(f?.010f:.017f)*(hump((h-.55f-.25f*v)/.17f)+hump((h-5.73f+.25f*v)/.17f))*(1-.6f*v);
      float adam=f?0:.022f*hump((h>3.14f?h-6.283f:h)/.2f)*hump((v-.52f)/.16f);
      return MV{q+(x*sinf(h)+z*cosf(h))*(r+cord+adam),pal[P.who].skin*(1-.10f*v),-9+u,-9+v};},true);}
  void arms(int q,V col)const{
    for(float s:{-1.f,1.f}){
      V a=P.chest.at(s*(f?.575f:.76f),f?-.20f:-.27f,-.02f),b=P.chest.at(s*(f?.66f:.93f),-1.25f,-.02f),c=P.chest.at(s*(f?.52f:.78f),-2.3f,.34f);
      float r=f?.122f:.205f;
      mesh(q,30,26,[&](float u,float v){float h=u*6.2831853f;V p=v<.55f?lrp(a,b,v/.55f):lrp(b,c,(v-.55f)/.45f);
        float cap=sqrtf(max(.0004f,1-sq(max(0.f,1-v/.10f))));float w=r*(1-.2f*v)*cap*(1+(q==Q_WOOL?.035f*sinf(v*31+h*2)*ss(.2f,.5f,v):0));
        return MV{p+(P.chest.x*(sinf(h)*w)+P.chest.z*(cosf(h)*w)),col,u*3-9,v*3-9};},true);}}
  // tailored jacket, shirt, optional tie
  void suit(bool tie)const{
    const Palette&c=pal[P.who];
    auto open=[&](float y){return .235f*powf(max(0.f,min(1.f,(y+1.42f)/1.52f)),.8f);};
    mesh(Q_WOOL,220,80,[&](float u,float v){float a=(u-.5f)*6.2831853f,y=lrp(-2.6f,.10f,v);
      float wr=.006f*sinf(9*a+4*y)*ss(-.5f,-1.4f,y);
      float off=.03f+wr;if(cosf(a)>0){float x=fabsf(sinf(a))*ringAt(k,n,y).w;off=lrp(-.11f,off,ss(open(y)+.0f,open(y)+.07f,x));}
      return MV{on(a,y,off),c.coat,u*9,v*9};},true);
    arms(Q_WOOL,c.coat);
    mesh(Q_SHIRT,40,50,[&](float u,float v){float y=lrp(-1.42f,.15f,v);return MV{onX((2*u-1)*(open(y)+.05f),y,lrp(.045f,-.035f,ss(-.02f,.14f,y))+.004f*sinf(y*17+u*5)*(1-hump((u-.5f)*7))),c.shirt,u*6,v*6};},false);
    if(!tie){ // open collar: a wedge of skin and two buttons
      mesh(Q_SKIN,20,20,[&](float u,float v){float y=lrp(-.40f,.19f,v);return MV{onX((2*u-1)*(.012f+.165f*v),y,lrp(.0515f,-.030f,ss(-.02f,.17f,y))),c.skin*(.98f),-9+u,-9+v};},false);
      for(float y:{-.52f,-.86f,-1.2f})ball(Q_SHIRT,onX(0,y,.056f),{.016f,.016f,.012f},c.shirt*.82f,10);
    }
    for(float s:{-1.f,1.f}){
      // lapel with notch
      mesh(Q_WOOL,18,54,[&](float u,float v){float y=lrp(-1.40f,.12f,v);
        float w=.015f+.27f*powf(max(.0f,sinf(3.14159f*min(1.f,.08f+.80f*v))),.75f);if(v>.74f&&v<.80f)w*=.80f;if(v>=.80f)w*=.93f;
        float x=open(y)-.004f+w*u;return MV{onX(s*x,y,.060f+.022f*sinf(3.14159f*min(1.f,u*1.0f))*(1-.5f*u)+.012f*(1-u)),c.coat2,u*4,v*9};},false);
      // shirt collar blade: stands on the neck, folds over and points down on to the chest
      mesh(Q_SHIRT,40,14,[&](float u,float v){
        float a=s*lrp(3.1f,tie?.16f:.50f,u),r=.238f+.012f*u;
        V top=P.chest.at(r*sinf(a),.235f-.10f*u*u,-.07f+r*.95f*cosf(a)+.035f*u);
        V fold=P.chest.at((r+.045f)*sinf(a),.10f,-.07f+(r+.045f)*cosf(a)*.95f);
        V tip=onX(s*(tie?.150f:.235f),-.17f,.088f);
        V low=lrp(fold,tip,ss(.45f,1.f,u));
        V q=lrp(top,low,v)+nz(P.chest.dir(sinf(a),.3f,cosf(a)))*(.030f*sinf(3.1416f*v)*(1-.3f*u));return MV{q,c.shirt*1.03f,u*4,v*4};},false);
    }
    if(tie){
      V kn=onX(0,-.005f,.085f);
      mesh(Q_SATIN,20,10,[&](float u,float v){float a=u*6.2831853f,w=lrp(.052f,.092f,v),y=lrp(-.075f,.075f,v);float e=(v<.02f||v>.98f)?.4f:1;
        return MV{kn+P.chest.x*(w*sinf(a)*e)+P.chest.y*y+P.chest.z*(.052f*cosf(a)*e),c.tie,u,v*.4f};},true);
      mesh(Q_SATIN,60,300,[&](float u,float v){float y=lrp(-.07f,-1.62f,v),w=lrp(.055f,.135f,ss(0,.75f,v)),x=(2*u-1)*w;
        V col=c.tie;float st=y*5.2f+x*5.0f;st=st-floorf(st);col=st<.17f?c.tie*.62f:st<.23f?c.tie*1.12f:c.tie;
        return MV{onX(x,y,.083f+.028f*(1-sq(2*u-1))-.012f*hump((x)/.018f)*hump((v-.02f)/.07f)),col,u,v*4};},false);
      ribbon(Q_GOLD,8,8,[&](float t){return onX(lrp(-.125f,.075f,t),-.80f,.128f);},[&](float){return P.chest.z;},[](float){return .014f;},.7f,V{236,190,98});
    }
  }
  void dress()const{
    const Palette&c=pal[ELENA];
    mesh(Q_SKIN,120,40,[&](float u,float v){float a=(u-.5f)*6.2831853f,y=lrp(-1.0f,.25f,v);
      float col=.012f*hump((y-.035f+.10f*fabsf(sinf(a)))/.028f)*ss(.05f,.2f,fabsf(sinf(a)))*(cosf(a)>0);return MV{on(a,y,col),c.skin,-9+u,-9+v};},true);
    arms(Q_SKIN,c.skin);
    auto top=[&](float a){float x=fabsf(sinf(a));return cosf(a)>0?-.46f+.50f*ss(.22f,.72f,x):-.20f+.2f*ss(.3f,.75f,x);};
    mesh(Q_SATIN,170,50,[&](float u,float v){float a=(u-.5f)*6.2831853f,y=lrp(-2.6f,top(a),v);
      float fold=.010f*sinf(13*a+3*y)*ss(-.55f,-1.0f,y)+.006f*sinf(22*a*(1+.2f*v)+9*v);return MV{on(a,y,.022f+fold),lrp(c.coat2,c.coat,ss(.2f,.8f,v)),u*8,v*8};},true);
    ribbon(Q_SATIN,160,8,[&](float t){float a=(t-.5f)*6.28f;return on(a,top(a)-.006f,.03f);},[&](float){return P.chest.y;},[](float){return .014f;},.9f,c.coat*1.08f);
    for(float s:{-1.f,1.f}){ // cap sleeve
      V a=P.chest.at(s*.575f,-.20f,-.02f);
      mesh(Q_SATIN,30,16,[&](float u,float v){float h=u*6.2831853f,b=lrp(1.45f,-.55f,v);float r=.168f;
        V o=P.chest.dir(s*.10f,-1,0);return MV{a+P.chest.dir(sinf(h)*cosf(b)*r+s*.02f,sinf(b)*r*1.12f,cosf(h)*cosf(b)*r)+o*(.05f*v),c.coat,u*4,v*4};},true);}
    auto chain=[&](float t){float x=(2*t-1)*.215f;return onX(x,.075f-.33f*(1-sq(2*t-1)),.016f);};
    ribbon(Q_GOLD,60,6,chain,[&](float){return P.chest.z;},[](float){return .0065f;},1,V{240,196,110});
    ball(Q_GOLD,chain(.5f)-P.chest.y*.03f+P.chest.z*.01f,{.022f,.034f,.014f},V{240,196,110},14);
  }
};
// ---- hair -----------------------------------------------------------------------------------------------------
struct Skull{float rx,ry,rz,line;}; // half extents of the native head in HH, normalised forehead hairline height
inline V scalp(const Fr&H,const Skull&k,V d,float off){d=nz(d);
  V e{d.x*k.rx,d.y*k.ry,d.z*k.rz};V n=nz(V{d.x/k.rx,d.y/k.ry,d.z/k.rz});e=e+n*off;return H.at(e);}
inline V scalpN(const Fr&H,const Skull&k,V d){d=nz(d);V n=nz(V{d.x/k.rx,d.y/k.ry,d.z/k.rz});return H.dir(n.x,n.y,n.z);}
inline V slerp(V a,V b,float t){a=nz(a);b=nz(b);float c=dot(a,b);c=c<-.995f?-.995f:c>.9999f?.9999f:c;float w=acosf(c),s=sinf(w);if(s<.001f)return a;return a*(sinf((1-t)*w)/s)+b*(sinf(t*w)/s);}
struct Hair{
  const Perf&P;Skull k;float t;int density;float strand; // density: number of locks, strand: fine fly-aways
  float lineY(float a)const{ // hairline height (normalised) by azimuth, 0 = face, pi = nape
    a=fabsf(a);bool f=P.who==ELENA;
    float y=k.line-(f?.10f:.03f)*sq(a/.9f);
    y=lrp(y,f?.10f:.02f,ss(.82f,1.20f,a));      // temple to sideburn
    y=lrp(y,f?-.2f:-.10f,ss(1.35f,1.55f,a));y=lrp(y,.12f,.8f*up4(1.42f,1.55f,1.72f,1.9f,a)*(f?0:1)); // round the ear
    return lrp(y,-.62f,ss(1.8f,2.5f,a));}
  V dirAt(float a,float y)const{float c=sqrtf(max(0.f,1-y*y));return {sinf(a)*c,y,cosf(a)*c};}
  void cap(V col,float thick)const{
    mesh(Q_HAIR,140,40,[&](float u,float v){float a=(u-.5f)*6.2831853f;float y0=asinf(lineY(a)),e=lrp(y0,1.5707f,v);
      float o=thick*ss(0,.16f,v)+.002f;return MV{scalp(P.head,k,dirAt(a,sinf(e)),o),col,a*6,v};},true);}
  void lock(V a,V b,float h0,float h1,float bulge,float peak,float w,float flat,V col,float t0=0)const{
    ribbon(Q_HAIR,22,9,[&](float t){V d=slerp(a,b,t0+(1-t0)*t);float o=lrp(h0,h1,t)+bulge*hump((t-peak)/.26f);return scalp(P.head,k,d,o);},
      [&](float t){return scalpN(P.head,k,slerp(a,b,t0+(1-t0)*t));},[&](float t){return w*powf(max(.0002f,sinf(3.14159f*powf(.004f+.98f*t,.62f))),.72f);},flat,col);
  }
  void shortHair()const{
    const Palette&c=pal[P.who];bool j=P.who==JASON;
    cap(c.hair,.035f);
    int n=density;
    for(int layer=0;layer<2;layer++)for(int i=0;i<n;i++){
      float u=(i+.5f+.35f*rs(i,layer))/n,a=lrp(-1.32f,1.32f,u);float y=lineY(a)-.035f-.03f*rr(i,6)+.13f*layer*rr(i,5);
      V root=dirAt(a,min(.93f,y));
      V pole;float bul,peak=.20f;
      if(j){ // side part on his left temple, fringe rolled over to the other side
        float part=.42f;bool over=a<part;
        pole=over?V{-.75f,.32f+.2f*rs(i,1),-.62f}:V{.86f,-.02f,-.62f};bul=over?.105f*ss(-1.3f,.3f,a)+.012f:.004f;
      }else{pole=V{.42f+.25f*sinf(a),.10f+.15f*rs(i,1),-1};bul=(.125f+.03f*rs(i,8))*hump((a-.1f)/.66f)+.006f;peak=.19f;}
      V col=lrp(c.hair,c.hair2,.15f+.75f*rr(i,layer+9));
      lock(root,pole,.006f+.030f*layer,.03f,bul*(1-.35f*layer),peak,(j?.074f:.078f)*(1+.25f*rs(i,3))*26/n*(n>30?1.35f:1),.42f,col);
    }
    for(int i=0;i<n;i++){ // back and sides
      float a=lrp(1.25f,5.03f,(i+.5f)/n);if(a>3.14159f)a-=6.2831853f;
      V tip=dirAt(a,lineY(a)+.02f),top=dirAt(a*.96f,.80f);
      lock(top,tip,.034f,.010f,.012f,.4f,.085f*26/n*(n>30?1.35f:1),.32f,lrp(c.hair,c.hair2,.4f*rr(i,21)));
    }
    if(strand>0)for(int i=0;i<int(strand);i++){float a=1.3f*rs(i,31);V root=dirAt(a,min(.95f,lineY(a)+.05f+.3f*rr(i,32)));
      V pole=j?(a<.42f?V{-.75f,.32f+.3f*rs(i,1),-.62f}:V{.86f,-.02f,-.62f}):V{.42f+.25f*sinf(a),.1f+.3f*rs(i,1),-1};
      float b=j?(a<.42f?.105f*ss(-1.3f,.3f,a)+.012f:.004f):.13f*hump((a-.1f)/.66f)+.006f;
      lock(root,pole,.040f+.012f*rr(i,33),.034f,b,.19f,.0055f,1,lrp(c.hair,c.hair2,.6f+1.0f*rr(i,34)));}
  }
  void longHair()const{
    const Palette&c=pal[ELENA];cap(c.hair,.05f);
    int n=density;float part=-.14f;
    auto strandAt=[&](float side,float along,float dep,int id,float t){ // along 0 front .. 1 back of crown
      // over the skull to ear level, then a free wavy fall on to the shoulder
      V root=dirAt(0,0);float z=lrp(k.line*.62f+.05f,-.75f,along);root=nz(V{part+side*.03f,sqrtf(max(.04f,1-z*z)),z});
      V ear=nz(V{side*1.0f,-.05f,lrp(.30f,-.95f,along)});
      float cutT=.42f;
      if(t<cutT){float q=t/cutT;V d=slerp(root,ear,q);return scalp(P.head,k,d,.045f+dep+.075f*sinf(q*3.1416f)*(1-.4f*along));}
      float q=(t-cutT)/(1-cutT);V a=scalp(P.head,k,ear,.045f+dep);
      float len=1.02f+.12f*rs(id,2),w=(.055f+.045f*q)*sinf(q*8.2f+id*.55f+along*2)*ss(0,.25f,q);
      V fall{0,-1,0};V out=P.head.dir(side,0,0),fw=P.head.dir(0,0,1);V bodyf=P.chest.z,bx=P.chest.x*side;
      float sway=.018f*sinf(t*2+this->t*1.6f+id)*q;
      return a+fall*(len*q)+lrp(out,bx,q)*(.05f*sinf(q*3.1416f)-.13f*q*q+w+sway)+fw*(w*.6f)+bodyf*(.30f*q*q*(1-along)*ss(.2f,1,q)-.10f*along*q);
    };
    for(int s=-1;s<=1;s+=2)for(int layer=0;layer<2;layer++)for(int i=0;i<n;i++){
      float al=(i+.5f+.3f*rs(i,s+layer*3))/n;float dep=.03f*layer*(.4f+rr(i,s+7));int id=i+50*layer+(s>0?200:0);
      V col=lrp(c.hair,c.hair2,(.1f+.8f*rr(id,4))*(.5f+.5f*layer));
      float w=(.105f+.02f*rs(id,6))*18/n*(n>24?1.3f:1);
      ribbon(Q_HAIR,40,9,[&](float t){return strandAt(s,al,dep,id,t);},[&](float t){return nz(P.head.dir(s*ss(0,.35f,t),1-ss(0,.4f,t),.25f-.9f*al+.2f*t));},
        [&](float t){return w*(.32f+.68f*ss(0,.22f,t))*powf(max(.0f,1-t),.45f)*(1+.18f*sinf(t*12+id))+.0006f;},.42f,col);
    }
    if(strand>0)for(int i=0;i<int(strand);i++){float s=i%2?1:-1;V col=lrp(c.hair,c.hair2,.5f+1.1f*rr(i,44));
      ribbon(Q_HAIR,34,5,[&](float t){return strandAt(s,rr(i,45),.035f+.035f*rr(i,46),i/3,t)+P.head.dir(.05f*rs(i,47)*t,0,.05f*rs(i,48)*t);},[&](float){return P.head.z;},[&](float t){return .0052f*(1-t*t)+.0004f;},1,col);}
  }
  void grow()const{if(P.who==ELENA)longHair();else shortHair();}
};
inline void dressUp(const Perf&p,const Skull&k,float t,int density,float strand){
  Body b(p);b.neck();if(p.who==ELENA)b.dress();else b.suit(p.who==MARK);
  Hair h{p,k,t,density,strand};h.grow();
}
// ---- the bar: rain, window, city, lamps, candle ----------------------------------------------------------------
struct SetLook{V wall,wood,frame,lamp,city[4],rain,flame,sky0,sky1;float cityGain=1;};
inline V flameAt(float t){return {.02f+.006f*sinf(t*9),-.86f+.004f*sinf(t*13),.95f};}
inline void barSet(const SetLook&L,float t,int shot){
  // window wall
  slab(Q_WALL,{0,-3.1f,-6.4f},{14,1.95f,.2f},L.wall);slab(Q_WOOD,{0,-1.12f,-6.1f},{14,.07f,.35f},L.wood);
  slab(Q_WALL,{0,4.2f,-6.4f},{14,1.6f,.2f},L.wall*.8f);
  for(int i=-5;i<=5;i++)slab(Q_WOOD,{i*2.35f+.6f,.8f,-6.25f},{.07f,2.1f,.12f},L.frame);
  slab(Q_WOOD,{0,1.62f,-6.25f},{14,.045f,.10f},L.frame);
  mesh(Q_GLOW,2,12,[&](float u,float v){return MV{V{-26+52*u,-6+16*v,-19},lrp(L.sky0,L.sky1,ss(.2f,.75f,v)),u,v};},false);
  // city beyond the glass: soft blocks and hundreds of lights
  for(int i=0;i<26;i++){float x=-17+34*rr(i,1),h=.4f+4.2f*rr(i,2);slab(Q_WALL,{x,-3+h*.5f,-15-3*rr(i,3)},{.7f+.8f*rr(i,4),h,.4f},L.wall*(.35f+.3f*rr(i,5)));}
  for(int i=0;i<210;i++){float x=16*rs(i,11),y=-1.6f+5.2f*sq(rr(i,12)),r=.045f+.085f*rr(i,13);
    float tw=.8f+.2f*sinf(t*(1+3*rr(i,14))+i);ball(Q_GLOW,{x,y,-12.5f-2*rr(i,15)},{r,r,r},L.city[int(rr(i,16)*3.99f)]*(L.cityGain*tw),10);}
  for(int i=0;i<7;i++){float x=fmodf(i*4.7f+t*(i%2?1.3f:-1.1f)+60,28)-14;for(float d:{-.16f,.16f})ball(Q_GLOW,{x+d,-1.0f,-11.5f},{.10f,.08f,.08f},L.city[i%2?1:0]*(L.cityGain*1.1f),10);}
  // rain: slanted streaks outside, slow beads running down the glass
  for(int i=0;i<150;i++){float x=9*rs(i,21),sp=6+4*rr(i,22),y=4-fmodf(rr(i,23)*8+t*sp,8),l=.20f+.25f*rr(i,24);float z=-6.9f-2.5f*rr(i,25);
    mesh(Q_GLOW,1,1,[&](float u,float v){return MV{V{x+(u-.5f)*.012f+.05f*v,y+l*v,z},L.rain*(.4f+.6f*v),u,v};},false);}
  for(int i=0;i<90;i++){float x=8*rs(i,31),sp=.05f+.5f*sq(rr(i,32)),y=2.6f-fmodf(rr(i,33)*3.7f+t*sp,3.7f),r=.012f+.02f*rr(i,34);ball(Q_GLOW,{x,y,-6.05f},{r,r*1.5f,r},L.rain*1.5f,8);}
  // pendant lamps
  for(int i=-3;i<=3;i++){float x=i*2.6f+(shot==1?1.3f:.55f),y=1.36f+.10f*(i&1);V p{x,y,-4.6f};
    ball(Q_GLOW,p,{.13f,.15f,.13f},L.lamp,16);
    mesh(Q_GOLD,28,8,[&](float u,float v){float h=u*6.2831853f,r=lrp(.30f,.05f,v*v);return MV{p+V{r*sinf(h),.02f+.27f*v,r*cosf(h)},V{120,84,48},u,v};},true);
    slab(Q_WOOD,p+V{0,1.8f,0},{.008f,1.55f,.008f},L.frame);}
  if(shot==1){ // small table and candle between them
    mesh(Q_WOOD,60,10,[&](float u,float v){float h=u*6.2831853f,r=1.15f*v+.0001f;return MV{V{r*sinf(h),-1.33f,.75f+r*.8f*cosf(h)},L.wood,r*sinf(h)*3,r*cosf(h)*3};},true);
    V f=flameAt(t);mesh(Q_SHIRT,24,6,[&](float u,float v){float h=u*6.2831853f,r=v>.99f?.001f:.055f;return MV{V{.02f+r*sinf(h),-1.33f+.40f*min(1.f,v*1.2f),.95f+r*cosf(h)},V{236,222,196},u,v};},true);
    ribbon(Q_GLOW,16,10,[&](float q){return f+V{.012f*sinf(t*11+q*2)*q,-.055f+.19f*q,0};},[](float){return V{0,0,1};},[](float q){return .036f*powf(max(.0001f,sinf(3.14159f*powf(q*.97f+.02f,.6f))),.9f);},1,L.flame);
  }
}
