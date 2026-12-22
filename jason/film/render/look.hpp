#pragma once
#include "paint.hpp"
constexpr float U=.676f;        // engine units per head height
constexpr float MT=U/.245f;     // engine units per metre
inline float ss(float a,float b,float x){return s(a,b,x);}
inline float hump(float x){return expf(-x*x);}
inline float up4(float a,float b,float c,float d,float x){return ss(a,b,x)*(1-ss(c,d,x));}
inline V nz(V a){return norm(a);}
inline V lrp(V a,V b,float t){return a+(b-a)*t;}
inline float lrp(float a,float b,float t){return a+(b-a)*t;}
inline float rr(int i,int j=0){unsigned x=i*1973u+j*9277u+26699u;x=(x<<13)^x;x=x*(x*x*15731u+789221u)+1376312589u;return float(x&0xffffff)/0xffffff;}
inline float rs(int i,int j=0){return rr(i,j)*2-1;}
struct Fr{V p,x,y,z;V dir(float a,float b,float c)const{return x*a+y*b+z*c;}V at(float a,float b,float c)const{return p+dir(a,b,c);}V at(V q)const{return at(q.x,q.y,q.z);}V inv(V q)const{q=q-p;return {dot(q,x),dot(q,y),dot(q,z)};}};
inline Fr turnTo(V p,float yaw,float pit,float rol){
  float a=sinf(yaw),b=cosf(yaw),c=sinf(pit),d=cosf(pit),e=sinf(rol),f=cosf(rol);
  auto R=[&](V q){V r{q.x*f-q.y*e,q.x*e+q.y*f,q.z};r=V{r.x,r.y*d-r.z*c,r.z*d+r.y*c};return V{r.x*b+r.z*a,r.y,r.z*b-r.x*a};};
  return {p,R(V{1,0,0}),R(V{0,1,0}),R(V{0,0,1})};}
enum Outfit{SUIT,DRESS,BLOUSE,BLAZER,CARDI,HOODIE,WORK,POLICE,COAT,OPENSHIRT};
struct Look{
  int fem=0,style=0,outfit=0,tie=0,beard=0,glasses=0,earring=0,lod=0,chair=0;float jaw=.6f,headw=1,nose=1,age=0,brow=1.2f,stubble=0,girth=1,size=1,tears=0;
  V skin,flush,hair,hair2,iris,lips,coat,coat2,shirt,tie1,leg,shoe;
};
constexpr int NP=36;
struct Pose{ // one frame, built from the acting curves
  Fr head,chest,hip;V gaze;float open=0,round=0,smile=0,asym=0,up=0,furrow=0,squint=0,blink=0,worry=0,phase=0,walk=0,sit=0;V wl,wr;float bodyYaw=0;V root;float hl=0,hr=0;
};
