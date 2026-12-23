#pragma once
#include "face.hpp"
// Wardrobe, limbs and hair in head heights; every point goes through mesh() into engine units.
static Stage*G;
enum Q{Q_SKIN,Q_HAIR,Q_WOOL,Q_SHIRT,Q_SATIN,Q_GOLD,Q_MATTE};
static const int MAT[]={SKIN,HAIR,CLOTH,MATTE,SILK,GOLD,MATTE};
struct MV{V p,c;float u=0,v=0;};
template<class F>void mesh(int q,int nu,int nv,F f,bool wrap){G->grid(MAT[q],nu,nv,[&](float u,float v){MV m=f(u,v);return Vertex{m.p*U,m.c,V{m.u*.12f,m.v*.12f,m.u*.1f}};},wrap);}
template<class L,class N,class R>void ribbon(int q,int seg,int sides,L line,N out,R rad,float flat,V col){
  mesh(q,sides,seg,[&](float u,float v){
    V a=line(v),d=nz(line(min(1.f,v+.012f))-line(max(0.f,v-.012f))),n=out(v),x=nz(cross(d,n)),y=cross(x,d);
    float r=rad(v),h=u*6.2831853f;return MV{a+x*(cosf(h)*r)+y*(sinf(h)*r*flat),col,u,v};},true);}
inline void ball(int q,V p,V r,V col,int n=14){
  mesh(q,n,n/2+1,[&](float u,float v){float a=u*6.2831853f,b=(v-.5f)*3.1412f;return MV{p+V{r.x*sinf(a)*cosf(b),r.y*sinf(b),r.z*cosf(a)*cosf(b)},col,u,v};},true);}
struct Ring{float y,w,d,z;};
inline Ring ringAt(const Ring*k,int n,float y){
  int i=0;while(i<n-2&&y>k[i+1].y)i++;
  float t=(y-k[i].y)/(k[i+1].y-k[i].y);t=t<0?0:t>1?1:t;
  auto g=[&](float Ring::*m){float a=k[max(0,i-1)].*m,b=k[i].*m,c=k[i+1].*m,d=k[min(n-1,i+2)].*m;
    return b+.5f*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*(b-c)+d-a)));};
  return {y,max(.01f,g(&Ring::w)),max(.01f,g(&Ring::d)),g(&Ring::z)};}
static const Ring maleR[]={{-3.1f,.665f,.43f,0},{-2.6f,.645f,.42f,0},{-1.7f,.625f,.405f,.02f},{-1.0f,.695f,.435f,.04f},{-.55f,.745f,.43f,.03f},{-.26f,.745f,.365f,-.01f},{-.08f,.665f,.295f,-.04f},{.05f,.46f,.245f,-.06f},{.15f,.26f,.205f,-.07f},{.25f,.205f,.19f,-.07f}};
static const Ring ladyR[]={{-3.1f,.665f,.475f,-.03f},{-2.6f,.655f,.465f,-.03f},{-2.2f,.585f,.41f,-.02f},{-1.7f,.455f,.325f,.0f},{-1.15f,.505f,.35f,.02f},{-.75f,.585f,.39f,.05f},{-.42f,.645f,.32f,.0f},{-.17f,.645f,.25f,-.04f},{-.02f,.52f,.21f,-.06f},{.08f,.29f,.18f,-.07f},{.17f,.175f,.165f,-.07f},{.27f,.148f,.148f,-.07f}};
struct Body{
  const Look&K;const Pose&P;const Ring*k;int n;bool f;float g;
  Body(const Look&l,const Pose&p):K(l),P(p),f(l.fem){k=f?ladyR:maleR;n=f?12:10;g=l.girth;}
  Ring R(float y)const{Ring r=ringAt(k,n,y);float b=lrp(g,1,ss(-.5f,.05f,y));r.w*=lrp(1,b,.7f);r.d*=b;if(g>1.05f&&y<-.6f)r.z+=.14f*(g-1)*hump((y+1.7f)/.7f)*2;return r;}
  V place(V q)const{ // the lower torso follows the hips, the upper torso the chest
    V a=P.chest.at(q);if(q.y>-1.f)return a;V b=P.hip.at(q.x,q.y+2.65f,q.z);return lrp(a,b,ss(-1.f,-2.5f,q.y));}
  V on(float a,float y,float off=0)const{
    Ring r=R(y);float sw=sinf(a),cw=cosf(a);float z=r.z+(r.d+off)*cw;
    if(f&&cw>0)z+=(K.age>.5f?.10f:.150f)*hump((y+.74f)/.24f)*(hump((r.w*sw-.24f)/.19f)+hump((r.w*sw+.24f)/.19f));
    return place({(r.w+off)*sw,y+off*ss(-.3f,.1f,y),z});}
  V onX(float x,float y,float off)const{Ring r=R(y);float q=x/r.w;q=q<-.99f?-.99f:q>.99f?.99f:q;return on(asinf(q),y,off);}
  void neck()const{
    V a=P.chest.at(0,.12f,-.07f),b=P.head.at(0,-.26f,-.10f),c=lrp(a,b,.5f);
    float r0=f?.170f:.222f*(1+.35f*(g-1)),r1=f?.158f:.205f*(1+.35f*(g-1));
    mesh(Q_SKIN,36,14,[&](float u,float v){float h=u*6.2831853f;V q=lrp(lrp(a,c,v),lrp(c,b,v),v);
      float r=lrp(r0,r1,v)-.035f*sq(sq(1-v));V x=nz(lrp(P.chest.x,P.head.x,v)),z=nz(lrp(P.chest.z,P.head.z,v));
      float cord=(f?.010f:.017f)*(hump((h-.55f-.25f*v)/.17f)+hump((h-5.73f+.25f*v)/.17f))*(1-.6f*v);
      float adam=f?0:.022f*hump((h>3.14f?h-6.283f:h)/.2f)*hump((v-.52f)/.16f);
      return MV{q+(x*sinf(h)+z*cosf(h))*(r+cord+adam),K.skin*(1-.10f*v),-9+u,-9+v};},true);}
  // two-bone arms with real wrists; the elbow drops back and out
  struct Arm{V a,e,w;};
  Arm arm(float s)const{Arm r;r.a=P.chest.at(s*(f?.575f:.745f*(1+.25f*(g-1))),f?-.20f:-.27f,-.02f);r.w=P.chest.at(s<0?P.wr:P.wl);
    float up=ss(-.8f,-.1f,(s<0?P.wr:P.wl).y);V pole=P.chest.dir(s*lrp(.30f,.55f,up),lrp(-.55f,-.8f,up),lrp(-.85f,1.0f,up));float A=f?1.12f:1.2f,B=f?1.02f:1.1f;V z=r.w-r.a;float d=len(z);if(d>A+B-.01f){r.w=r.a+z*((A+B-.01f)/d);d=A+B-.01f;}
    r.e=knuckle2(r.a,r.w,A,B,pole);return r;}
  static V knuckle2(V a,V w,float A,float B,V pole){V z=nz(w-a);V b=nz(pole-z*dot(z,pole));float d=max(.02f,len(w-a)),t=.5f*(d+(A*A-B*B)/d);return a+z*t+b*sqrtf(max(.001f,A*A-t*t));}
  void arms(int q,V col,float cuff,V cuffc)const{
    for(float s:{-1.f,1.f}){Arm m=arm(s);float r=f?.122f:.198f*(1+.2f*(g-1));if(q==Q_SKIN)r*=.86f;
      auto line=[&](float v){float t=v*2;V p0=m.a,p1=m.e,p2=m.w;if(t<.8f)return lrp(p0,p1,t);if(t>1.2f)return lrp(p1,p2,t-1);float k=(t-.8f)/.4f;V x=lrp(p0,p1,.8f),y=lrp(p1,p2,.2f);return lrp(lrp(x,p1,k),lrp(p1,y,k),k);};
      ribbon(q,22,18,line,[&](float){return P.chest.x;},[&](float v){float cap=sqrtf(max(.0004f,1-sq(max(0.f,1-v/.08f))));return r*(1-.32f*v+(q==Q_SKIN?.05f*hump((v-.62f)/.1f):0))*cap*(1+(q!=Q_SKIN?.03f*sinf(v*38+s)*ss(.3f,.5f,v):0));},1,col);
      if(cuff>0){V d=nz(m.w-m.e);ribbon(Q_SHIRT,3,16,[&](float v){return m.w-d*(.05f-.10f*v);},[&](float){return P.chest.x;},[&](float){return r*.63f;},1,cuffc);}
      hand(s,m);}}
  void hand(float s,const Arm&m)const{
    float grip=s<0?P.hr:P.hl;V z=nz(m.w-m.e),in=nz(P.chest.dir(-s,0,.25f));in=nz(in-z*dot(in,z));V x=cross(z,in)*s; // x: towards the thumb side (front)
    float k=f?.82f:1;V b=m.w+z*.03f;V c=K.skin;
    ribbon(Q_SKIN,8,14,[&](float v){return b+z*(.40f*k*v)+in*(.02f*v);},[&](float){return in;},[&](float v){return k*(.080f+.062f*ss(0,.5f,v)-.02f*ss(.7f,1,v))*(v>.97f?.5f:1);},.46f,c);
    if(s<0&&grip>.8f){V o=b+z*.34f+in*.085f;V wx=x*.115f,hz=z*.33f; // phone in the hand
      mesh(Q_SATIN,4,6,[&](float u,float v){int q=int(u*4+.5f)%4;float e=(v<.01f||v>.99f)?.0f:1;float vv=v<.5f?-1:1;V c4=q==0?wx+in*.018f:q==1?wx-in*.018f:q==2?wx*-1.f-in*.018f:wx*-1.f+in*.018f;return MV{o+hz*(e>0?vv*std::min(1.f,1.2f*fabsf(2*v-1)):vv)+c4*e,V{26,28,44},u,v};},true);}
    if(K.lod){ribbon(Q_SKIN,5,10,[&](float v){return b+z*(k*(.36f+.33f*v))+in*(.12f*v*v+.2f*grip*v);},[&](float){return in;},[&](float v){return k*.115f*sqrtf(max(.02f,1-v*v));},.42f,c);return;}
    for(int i=0;i<4;i++){float o=(i-1.5f)*.062f*k,L=k*(.33f-.035f*fabsf(i-1.2f));V r0=b+z*(.36f*k)-x*o*1.02f;
      ribbon(Q_SKIN,8,8,[&](float v){float a=v*(.35f+1.5f*grip);return r0+(z*cosf(a*.6f)+in*sinf(a*.6f))*(L*v)-x*(o*.12f*v);},[&](float){return x;},[&](float v){return k*.036f*(1-.25f*v)*sqrtf(max(.02f,1-powf(v,6.f)));},1,c);}
    V t0=b+z*(.10f*k)+x*(.10f*k);ribbon(Q_SKIN,8,8,[&](float v){return t0+(z*.30f+x*(.13f-.16f*v)+in*(.10f+.10f*grip))*(v*k);},[&](float){return in;},[&](float v){return k*(.050f-.012f*v)*sqrtf(max(.02f,1-powf(v,6.f)));},1,c);
  }
  // legs: ankle targets from the walk cycle or a seat
  void legs(bool trousers,float hem)const{
    for(float s:{-1.f,1.f}){V h=P.hip.at(s*(f?.27f:.31f),-.08f,0);float ph=P.phase+(s>0?pi:0),c=cosf(ph),n=sinf(ph);
      float tw=ph/tau;tw-=floorf(tw);float z,lift;if(tw<.5f){z=1-4*tw;lift=0;}else{float q=(tw-.5f)*2;z=-1+2*smooth(q);lift=sinf(pi*q);}(void)c;(void)n;
      float A=.80f*P.walk;float toe=0;V a;
      Fr B=turnTo(P.root,P.bodyYaw,0,0);
      if(P.sit>.5f)a=B.at(s*.32f,.30f,1.35f);else{a=B.at(s*lrp(.27f,.17f,P.walk),.30f+.42f*lift*P.walk,z*A+.02f);toe=P.walk*(tw>=.5f?.7f*(1-(tw-.5f)*2.6f):-.0f-.45f*ss(.38f,.5f,tw)*-1.f);}
      V kn=knuckle2(h,a,1.53f,1.48f,B.z+B.x*(s*.08f)+V{0,.3f,0}*P.sit);
      auto line=[&](float v){float t=v*2;if(t<.82f)return lrp(h,kn,t);if(t>1.18f)return lrp(kn,a,t-1);float k=(t-.82f)/.36f;V x=lrp(h,kn,.82f),y=lrp(kn,a,.18f);return lrp(lrp(x,kn,k),lrp(kn,y,k),k);};
      if(trousers)ribbon(Q_WOOL,24,18,line,[&](float){return B.x;},[&](float v){return lrp(.335f*(1+.5f*(g-1)),.205f,ss(0,.85f,v))*(1+.025f*sinf(v*40+s*2)*ss(.4f,.6f,v));},1,K.leg);
      else ribbon(Q_SKIN,24,16,line,[&](float){return B.x;},[&](float v){return lrp(.26f,.085f,ss(0,1,v))+.05f*hump((v-.64f)/.12f);},1,K.leg);
      // shoe
      V fz=nz(B.z*cosf(toe)+V{0,-sinf(toe),0}),fy=cross(fz,B.x);V o=a-fy*.0f;
      float L=f?.50f:.62f,W=f?.125f:.165f;
      ribbon(Q_SATIN,14,14,[&](float v){return o+fz*(lrp(-.17f,L,v))+fy*(-.16f+.05f*(1-v)*(f?2.2f:1));},[&](float){return fy;},[&](float v){return W*powf(max(.001f,sinf(pi*(.10f+.84f*v))),.5f)*(1-.12f*v);},f?.62f:.78f,K.shoe);
      if(f)ribbon(Q_SATIN,3,8,[&](float v){return o-fz*.12f+V{0,-.05f-.25f*v,0};},[&](float){return B.z;},[&](float v){return .05f-.02f*v;},1,K.shoe);
      else ribbon(Q_SATIN,4,14,[&](float v){return o+V{0,-.14f+.22f*v,0}-fz*.02f;},[&](float){return B.z;},[&](float){return .155f;},1,K.shoe);
    }
    if(!trousers){ // skirt: one bell round both legs, pushed by the knees
      V a=P.hip.p;Fr B=turnTo(P.root,P.bodyYaw,0,0);(void)a;
      mesh(Q_WOOL,60,20,[&](float u,float v){float h=u*6.2831853f,y0=K.outfit==BLOUSE?-1.72f:-2.2f,y=lrp(y0,-2.2f-hem,v);Ring r=R(max(-3.0f,y));float fl=ss(-2.45f,-3.6f,y),o=K.outfit==BLOUSE?.045f:0,w=r.w*(1+.02f*fl)+o,d=r.d*(1+.20f*fl)+.13f*fl+o;
        float swing=.32f*P.walk*v;V q=P.hip.at(w*sinf(h),y+2.65f,(d+swing*fabsf(cosf(P.phase)))*cosf(h));q=q+P.hip.x*(.02f*sinf(7*h)*v);return MV{q,K.coat2,u*8,v*6};},true);}
  }
  void collar(bool tie,V c)const{
    for(float s:{-1.f,1.f})mesh(Q_SHIRT,30,10,[&](float u,float v){
        float a=s*lrp(3.1f,tie?.16f:.50f,u),r=(f?.196f:.238f*(1+.35f*(g-1)))+.012f*u;
        V top=P.chest.at(r*sinf(a),.235f-.10f*u*u,-.07f+r*.95f*cosf(a)+.035f*u);
        V fold=P.chest.at((r+.045f)*sinf(a),.10f,-.07f+(r+.045f)*cosf(a)*.95f);
        V tip=onX(s*(tie?.150f:.235f)*(f?.85f:1),-.17f,.088f);
        V low=lrp(fold,tip,ss(.45f,1.f,u));
        V q=lrp(top,low,v)+nz(P.chest.dir(sinf(a),.3f,cosf(a)))*(.030f*sinf(3.1416f*v)*(1-.3f*u));return MV{q,c,u*4,v*4};},false);}
  void tieOn()const{V kn=onX(0,-.005f,.085f);
      mesh(Q_SATIN,18,8,[&](float u,float v){float a=u*6.2831853f,w=lrp(.052f,.092f,v),y=lrp(-.075f,.075f,v);float e=(v<.02f||v>.98f)?.4f:1;
        return MV{kn+P.chest.x*(w*sinf(a)*e)+P.chest.y*y+P.chest.z*(.052f*cosf(a)*e),K.tie1,u,v*.4f};},true);
      mesh(Q_SATIN,24,140,[&](float u,float v){float y=lrp(-.07f,-1.62f,v),w=lrp(.055f,.135f,ss(0,.75f,v)),x=(2*u-1)*w;
        float st=y*5.2f+x*5.0f;st=st-floorf(st);V col=st<.17f?K.tie1*.66f:st<.23f?K.tie1*1.12f:K.tie1;
        return MV{onX(x,y,.083f+.028f*(1-sq(2*u-1))-.012f*hump((x)/.018f)*hump((v-.02f)/.07f)),col,u,v*4};},false);}
  V bands(V c,float y)const{ // reflective tape for hi-vis and police
    if(K.outfit==WORK||K.outfit==POLICE){for(float b:{-1.25f,-1.85f})if(fabsf(y-b)<.09f)return V{232,236,240};}return c;}
  void suit()const{
    bool police=K.outfit==POLICE,work=K.outfit==WORK,hood=K.outfit==HOODIE,coat=K.outfit==COAT;float bot=coat?-4.3f:f?-2.62f:-3.02f,low=f?-1.15f:-1.42f;bool closed=police||work;
    auto open=[&](float y){float b=closed?.13f:.235f;return b*(f?.85f:1)*powf(max(0.f,min(1.f,(y-low)/(.10f-low))),.8f);};
    mesh(Q_WOOL,K.lod?70:120,K.lod?36:60,[&](float u,float v){float a=(u-.5f)*6.2831853f,y=lrp(bot,.10f,v);
      float wr=.006f*sinf(9*a+4*y)*ss(-.5f,-1.4f,y);float off=.03f+wr+(coat||hood||work?.035f:0);float yy=max(y,-3.1f);
      if(cosf(a)>0&&y>low-.1f){float x=fabsf(sinf(a))*R(yy).w;off=lrp(lrp(off,-.11f,ss(low-.02f,low+.16f,y)),off,ss(open(y),open(y)+.07f,x));}
      V q=on(a,yy,off);if(y<-3.1f)q=P.hip.at((R(-3.1f).w+off)*sinf(a)*(1+.10f*(-3.1f-y)),y+2.65f,(R(-3.1f).d+off)*cosf(a)*(1+.25f*(-3.1f-y)));
      V c=bands(K.coat,y);if(!closed&&!hood&&y<low&&cosf(a)>0&&fabsf(sinf(a))<.03f)c=c*.7f;return MV{q,c,u*9,v*9};},true);
    arms(Q_WOOL,K.coat,hood||work?0:1,K.shirt);
    mesh(Q_SHIRT,24,30,[&](float u,float v){float y=lrp(low,.15f,v);return MV{onX((2*u-1)*(open(y)+.05f),y,lrp(.045f,-.035f,ss(-.02f,.14f,y))+.004f*sinf(y*17+u*5)*(1-hump((u-.5f)*7))),K.shirt,u*6,v*6};},false);
    if(!K.tie&&!hood)mesh(Q_SKIN,14,14,[&](float u,float v){float y=lrp(f?-.55f:-.40f,.19f,v);return MV{onX((2*u-1)*(.012f+.165f*v)*(f?.86f:1),y,lrp(.0515f,-.030f,ss(-.02f,.17f,y))),K.skin*(.86f),-9+u,-9+v};},false);
    if(!K.lod)for(float y:{-.72f,-1.02f})ball(Q_SHIRT,onX(0,y,.056f),{.016f,.016f,.012f},K.shirt*.82f,8);
    if(hood){ // hood lying on the back and shoulders, two cords
      ribbon(Q_WOOL,40,12,[&](float t){float a=lrp(-2.75f,2.75f,t)+3.14159f*0;float b=a;V q=P.chest.at(.36f*sinf(b),.10f-.10f*cosf(b)-.0f,-.07f-.02f+.33f*cosf(b));return q;},[&](float){return P.chest.y;},[&](float t){return .085f+.11f*fabsf(2*t-1);},1.1f,K.coat*.94f);
      for(float s:{-1.f,1.f})ribbon(Q_SHIRT,10,6,[&](float t){return onX(s*(.12f+.03f*t),-.12f-.5f*t,.11f);},[&](float){return P.chest.z;},[](float){return .014f;},1,V{232,226,214});
    }else for(float s:{-1.f,1.f})if(!closed)
      mesh(Q_WOOL,14,34,[&](float u,float v){float y=lrp(low+.02f,.12f,v);
        float w=.015f+.27f*(coat?1.25f:1)*powf(max(.0f,sinf(3.14159f*min(1.f,.08f+.80f*v))),.75f);if(v>.74f&&v<.80f)w*=.80f;if(v>=.80f)w*=.93f;
        float x=open(y)-.004f+w*u;return MV{onX(s*x,y,.060f+(coat?.035f:0)+.022f*sinf(3.14159f*min(1.f,u*1.0f))*(1-.5f*u)+.012f*(1-u)),K.coat2,u*4,v*9};},false);
    if(!hood)collar(K.tie,K.shirt*1.03f);
    if(K.tie)tieOn();
    if(police){ball(Q_GOLD,onX(.42f,-.62f,.07f),{.07f,.085f,.02f},V{230,232,240},12);}
    if(K.outfit==SUIT&&K.tie){V q=onX(.46f,-.66f,.075f);for(float s:{-.04f,.035f})ball(Q_SHIRT,q+P.chest.x*s+P.chest.y*.02f,{.045f,.05f,.012f},K.tie1*1.1f,8);}
  }
  void dress()const{
    mesh(Q_SKIN,70,24,[&](float u,float v){float a=(u-.5f)*6.2831853f,y=lrp(-1.0f,.25f,v);
      float col=.012f*hump((y-.035f+.10f*fabsf(sinf(a)))/.028f)*ss(.05f,.2f,fabsf(sinf(a)))*(cosf(a)>0);return MV{on(a,y,col),K.skin,-9+u,-9+v};},true);
    bool blouse=K.outfit!=DRESS;
    arms(blouse?Q_SATIN:Q_SKIN,blouse?K.coat:K.skin,0,K.coat);
    auto top=[&](float a){float x=fabsf(sinf(a));if(blouse)return cosf(a)>0?-.30f+.36f*ss(.10f,.55f,x):.05f;return cosf(a)>0?-.46f+.50f*ss(.22f,.72f,x):-.20f+.2f*ss(.3f,.75f,x);};
    mesh(Q_SATIN,100,40,[&](float u,float v){float a=(u-.5f)*6.2831853f,y=lrp(-2.75f,top(a),v);
      float fold=(blouse?ss(-1.9f,-1.6f,y):1.f)*.010f*sinf(13*a+3*y)*ss(-.55f,-1.0f,y)+.006f*sinf(22*a*(1+.2f*v)+9*v);return MV{on(a,y,.022f+fold),K.coat,u*8,v*8};},true);
    if(!blouse)for(float s:{-1.f,1.f}){V a=P.chest.at(s*.575f,-.20f,-.02f);
      mesh(Q_SATIN,24,12,[&](float u,float v){float h=u*6.2831853f,b=lrp(1.45f,-.55f,v);float r=.168f;
        return MV{a+P.chest.dir(sinf(h)*cosf(b)*r+s*.02f+s*.005f*v,sinf(b)*r*1.12f-.05f*v,cosf(h)*cosf(b)*r),K.coat,u*4,v*4};},true);}
    auto chain=[&](float t){float x=(2*t-1)*.215f;return onX(x,.075f-.30f*(1-sq(2*t-1)),.022f);};
    ribbon(Q_GOLD,40,6,chain,[&](float){return P.chest.z;},[](float){return .0065f;},1,V{240,196,110});
    ball(Q_GOLD,chain(.5f)-P.chest.y*.03f+P.chest.z*.01f,{.022f,.034f,.014f},K.earring==2?V{24,190,126}:V{240,196,110},10);
  }
  void cardigan()const{dress();
    mesh(Q_WOOL,90,50,[&](float u,float v){float a=lrp(.30f,6.2831853f-.30f,u),y=lrp(-2.9f,.06f,v);float edge=hump(u/.02f)+hump((1-u)/.02f);
      return MV{on(a,y,.055f+.012f*sinf(60*a)*.3f+.02f*edge),K.coat2*(1-.12f*edge),u*14,v*14};},false);
    arms(Q_WOOL,K.coat2,0,K.coat2);
    for(int i=0;i<15;i++){float t=i/14.f,x=(2*t-1)*.23f;ball(Q_SHIRT,onX(x,.06f-.17f*(1-sq(2*t-1)),.05f),{.026f,.026f,.026f},V{250,244,232},8);}}
  void wear()const{neck();
    switch(K.outfit){case DRESS:case BLOUSE:dress();break;case CARDI:cardigan();break;default:suit();}
    if(!K.chair||P.sit>0)legs(!f,K.outfit==DRESS?1.55f:1.45f);}
};
// hair
struct Skull{float rx,ry,rz,line;}; // half extents of the native head in HH, normalised forehead hairline height
inline V scalp(const Fr&H,const Skull&k,V d,float off){d=nz(d);
  V e{d.x*k.rx,d.y*k.ry,d.z*k.rz};V n=nz(V{d.x/k.rx,d.y/k.ry,d.z/k.rz});e=e+n*off;return H.at(e);}
inline V scalpN(const Fr&H,const Skull&k,V d){d=nz(d);V n=nz(V{d.x/k.rx,d.y/k.ry,d.z/k.rz});return H.dir(n.x,n.y,n.z);}
inline V slerp(V a,V b,float t){a=nz(a);b=nz(b);float c=dot(a,b);c=c<-.995f?-.995f:c>.9999f?.9999f:c;float w=acosf(c),s=sinf(w);if(s<.001f)return a;return a*(sinf((1-t)*w)/s)+b*(sinf(t*w)/s);}
struct Hair{
  const Look&K;const Pose&P;Skull k;float t;int density;float strand; // density: number of locks, strand: fine fly-aways
  float lineY(float a)const{ // hairline height (normalised) by azimuth, 0 = face, pi = nape
    a=fabsf(a);bool f=K.fem;
    float y=k.line-(f?.10f:.03f)*sq(a/.9f);
    if(K.style==5)y+=.16f*hump((a-.55f)/.3f)+.10f*hump(a/.3f);if(K.style==7)y+=.05f;
    y=lrp(y,f?.10f:.02f,ss(.82f,1.20f,a));      // temple to sideburn
    y=lrp(y,f?-.2f:-.10f,ss(1.35f,1.55f,a));y=lrp(y,.12f,.8f*up4(1.42f,1.55f,1.72f,1.9f,a)*(f?0:1)); // round the ear
    return lrp(y,-.62f,ss(1.8f,2.5f,a));}
  V dirAt(float a,float y)const{float c=sqrtf(max(0.f,1-y*y));return {sinf(a)*c,y,cosf(a)*c};}
  void cap(V col,float thick)const{
    mesh(Q_HAIR,K.lod?60:90,24,[&](float u,float v){float a=(u-.5f)*6.2831853f;float y0=asinf(lineY(a)),e=lrp(y0,1.5707f,v);
      float o=thick*ss(0,.16f,v)+.002f;return MV{scalp(P.head,k,dirAt(a,sinf(e)),o),col,a*6,v};},true);}
  void lock(V a,V b,float h0,float h1,float bulge,float peak,float w,float flat,V col,float t0=0)const{
    ribbon(Q_HAIR,K.lod?10:16,7,[&](float t){V d=slerp(a,b,t0+(1-t0)*t);float o=lrp(h0,h1,t)+bulge*hump((t-peak)/.26f);return scalp(P.head,k,d,o);},
      [&](float t){return scalpN(P.head,k,slerp(a,b,t0+(1-t0)*t));},[&](float t){return w*powf(max(.0002f,sinf(3.14159f*powf(.004f+.98f*t,.62f))),.72f);},flat,col);
  }
  // 0 side part, 1 swept, 2 long wavy, 3 bob, 4 slick back, 5 receding, 6 shaved, 7 chignon, 8 beanie, 9 flat cap, 10 thin back, 11 sleek bob, 12 police cap
  void shortHair()const{
    int st=K.style;cap(K.hair,st==6?.008f:st==10?.012f:.035f);if(st==6)return;
    int n=K.lod?12:density;
    for(int layer=0;layer<2;layer++)for(int i=0;i<n;i++){
      float u=(i+.5f+.35f*rs(i,layer))/n,a=lrp(-1.32f,1.32f,u);float y=lineY(a)-.035f-.03f*rr(i,6)+.13f*layer*rr(i,5);
      V root=dirAt(a,min(.93f,y)),pole;float bul,peak=.20f,w=.076f;
      if(st==0||st==12){float part=.42f;bool over=a<part;pole=over?V{-.75f,.32f+.2f*rs(i,1),-.62f}:V{.86f,-.02f,-.62f};bul=over?.105f*ss(-1.3f,.3f,a)+.012f:.004f;}
      else if(st==1){pole=V{.42f+.25f*sinf(a),.10f+.15f*rs(i,1),-1};bul=(.125f+.03f*rs(i,8))*hump((a-.1f)/.66f)+.006f;peak=.19f;}
      else if(st==5){pole=V{-.35f+.4f*sinf(a),.10f+.1f*rs(i,1),-1};bul=.055f*hump(a/.6f)+.004f;}
      else{pole=V{.55f*sinf(a),-.05f+.1f*rs(i,1),-1};bul=st==4?.045f*hump(a/.8f)+.006f:.006f;w=st==10?.05f:.07f;}
      V col=lrp(K.hair,K.hair2,.15f+.75f*rr(i,layer+9));
      lock(root,pole,.006f+(st==10?.010f:.030f)*layer,st==10?.012f:.03f,bul*(1-.35f*layer),peak,w*(1+.25f*rs(i,3))*26/n,.42f,col);
    }
    for(int i=0;i<n;i++){float a=lrp(1.25f,5.03f,(i+.5f)/n);if(a>3.14159f)a-=6.2831853f;
      lock(dirAt(a*.96f,.80f),dirAt(a,lineY(a)+.02f),st==10?.012f:.034f,.010f,.012f,.4f,.085f*26/n,.32f,lrp(K.hair,K.hair2,.4f*rr(i,21)));}
  }
  void longHair()const{
    int st=K.style;cap(K.hair,.05f);int n=K.lod?8:density;float part=st==11?0:-.14f;float full=st==2?1.02f:st==3?.34f:.40f,wave=st==2?1:st==3?.35f:.05f,curl=st==3?1:st==11?.55f:0;
    auto strandAt=[&](float side,float along,float dep,int id,float t){
      V root=dirAt(0,0);float z=lrp(k.line*.62f+.05f,-.75f,along);root=nz(V{part+side*.03f,sqrtf(max(.04f,1-z*z)),z});
      V ear=nz(V{side*1.0f,-.05f,lrp(.30f,-.95f,along)});float cutT=st==2?.42f:.62f;
      if(t<cutT){float q=t/cutT;V d=slerp(root,ear,q);return scalp(P.head,k,d,.045f+dep+.075f*sinf(q*3.1416f)*(1-.4f*along));}
      float q=(t-cutT)/(1-cutT);V a=scalp(P.head,k,ear,.045f+dep);
      float len=full+.12f*rs(id,2)*(st==2?1:.15f),w=wave*(.055f+.045f*q)*sinf(q*8.2f+id*.55f+along*2)*ss(0,.25f,q);
      V fall{0,-1,0};V out=P.head.dir(side,0,0),fw=P.head.dir(0,0,1);V bx=P.chest.x*side;
      float sway=.018f*sinf(this->t*1.6f+id)*q;
      return a+fall*(len*q)+lrp(out,bx,q)*(.05f*sinf(q*3.1416f)-.13f*q*q*(st==2?1:0)-.10f*curl*q*q+w+sway)+fw*(w*.6f+curl*.05f*q*q)+P.chest.z*(st==2?(.30f*q*q*(1-along)*ss(.2f,1,q)-.10f*along*q):0);};
    for(int s=-1;s<=1;s+=2)for(int layer=0;layer<2;layer++)for(int i=0;i<n;i++){
      float al=(i+.5f+.3f*rs(i,s+layer*3))/n;float dep=.03f*layer*(.4f+rr(i,s+7));int id=i+50*layer+(s>0?200:0);
      V col=lrp(K.hair,K.hair2,(.1f+.8f*rr(id,4))*(.5f+.5f*layer));float w=(.105f+.02f*rs(id,6))*18/n;float blunt=st==2?.45f:.16f;
      ribbon(Q_HAIR,K.lod?16:26,7,[&](float t){return strandAt(s,al,dep,id,t);},[&](float t){return nz(P.head.dir(s*ss(0,.35f,t),1-ss(0,.4f,t),.25f-.9f*al+.2f*t));},
        [&](float t){return w*(.32f+.68f*ss(0,.22f,t))*powf(max(.0f,1-t),blunt)*(1+.18f*wave*sinf(t*12+id))+.0006f;},.42f,col);
    }
  }
  void chignon()const{cap(K.hair,.045f);int n=K.lod?14:22;
    for(int i=0;i<n;i++){float a=lrp(-3.0f,3.0f,(i+.5f)/n);V root=dirAt(a,min(.9f,lineY(a)-.03f)),pole=nz(V{0,-.12f,-1});
      lock(root,pole,.012f,.05f,.055f*hump(a/1.1f)+.02f,.3f,.115f*22/n,.45f,lrp(K.hair,K.hair2,.15f+.7f*rr(i,9)));}
    V c=scalp(P.head,k,nz(V{0,-.12f,-1}),.13f);
    for(int j=0;j<3;j++)ribbon(Q_HAIR,30,9,[&](float t){float a=t*6.283f+j*2.1f,r=.13f-.03f*j;return c+P.head.dir(r*cosf(a),r*sinf(a),-.03f*j-.05f*t);},[&](float){return P.head.z*-1;},[&](float){return .075f;},.9f,lrp(K.hair,K.hair2,.2f+.3f*j));}
  void hat()const{int st=K.style;
    if(st==8){V c=K.coat2;mesh(Q_WOOL,70,24,[&](float u,float v){float a=(u-.5f)*6.2831853f,y0=.36f-.42f*ss(.9f,2.2f,fabsf(a)),e=lrp(asinf(y0),1.5707f,v);float rib=.010f*sinf(a*34);float o=.075f+rib+.05f*ss(.4f,1,v)+(v<.2f?.03f:0);return MV{scalp(P.head,k,dirAt(a,sinf(e)),o),v<.2f?c*.86f:c,a*8,v*5};},true);return;}
    V c=st==12?rgb(0x1a2040):K.coat*.72f; // flat cap / police cap: crown and peak
    mesh(Q_WOOL,60,20,[&](float u,float v){float a=(u-.5f)*6.2831853f,y0=.42f-.22f*ss(.9f,2.2f,fabsf(a)),e=lrp(asinf(y0),1.5707f,v);float o=.06f+(st==12?.10f:.085f)*hump((v-.35f)/.3f);V q=scalp(P.head,k,dirAt(a,sinf(e)),o)+P.head.dir(0,st==12?.05f*v:0,(st==9?.07f:.02f)*v*(1-v)*4*.5f);
      V col=st==12&&v<.22f&&int(floorf(a*6))%2==0?V{230,232,238}:c;return MV{q,col,a*6,v*5};},true);
    mesh(Q_SATIN,24,6,[&](float u,float v){float a=lrp(-.85f,.85f,u);V q=scalp(P.head,k,dirAt(a,.40f),.055f);return MV{q+P.head.dir(.10f*sinf(a)*v,-.045f*v*v-.02f*v,.24f*v*cosf(a*.9f)),c*.8f,u*3,v*3};},false);}
  void grow()const{int st=K.style;if(st==2||st==3||st==11)longHair();else if(st==7)chignon();else shortHair();if(st==8||st==9||st==12)hat();}
};
inline void chairOn(const Pose&P){ // a wheelchair round the seated figure
  Fr B=turnTo(P.root,P.bodyYaw,0,0);V fr{70,74,92},se{44,40,60};
  auto rod=[&](V a,V b,float r){ribbon(Q_SATIN,3,8,[&](float t){return lrp(B.at(a),B.at(b),t);},[&](float){return B.x;},[&](float){return r;},1,fr);};
  for(float s:{-1.f,1.f}){for(int j=0;j<2;j++){V c{s*.78f,j?.30f:1.18f,j?1.15f:-.25f};float R=j?.28f:1.15f;
      mesh(Q_SATIN,54,8,[&](float u,float v){float a=u*6.2831853f,b=v*6.2831853f;float r=R+.055f*cosf(b);return MV{B.at(c.x+.05f*sinf(b),c.y+r*sinf(a),c.z+r*cosf(a)),V{34,34,44},u,v};},true);
      for(int i=0;i<8;i++){float a=i*pi/8;rod({c.x,c.y+R*sinf(a),c.z+R*cosf(a)},{c.x,c.y-R*sinf(a),c.z-R*cosf(a)},.010f);}}
    rod({s*.66f,1.35f,-.62f},{s*.66f,3.5f,-.86f},.04f);rod({s*.70f,2.55f,-.6f},{s*.70f,2.55f,.65f},.07f);rod({s*.6f,1.4f,.9f},{s*.4f,.35f,1.5f},.04f);}
  mesh(Q_WOOL,20,14,[&](float u,float v){return MV{B.at(lrp(-.66f,.66f,u),1.38f+2.0f*v,-.66f-.16f*v-.05f*sinf(pi*u)),se,u*4,v*4};},false);
  mesh(Q_WOOL,20,10,[&](float u,float v){return MV{B.at(lrp(-.66f,.66f,u),1.40f,lrp(-.66f,.85f,v)),se,u*4,v*4};},false);
}
inline void person(Stage&d,const Look&K,const Pose&P,float t){
  G=&d;Portrait(K,P).face(d);Body(K,P).wear();
  float hw=(K.fem?.405f:.388f)*K.headw;Hair{K,P,{hw,.510f,.435f,K.fem?.70f:K.style==5||K.style==10?.76f:.68f},t,K.fem?11:16,0}.grow();
  if(K.chair)chairOn(P);
}
