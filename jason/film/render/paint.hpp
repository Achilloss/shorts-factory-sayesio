#pragma once
#include "core.hpp"
// Continuous lofts swept from measured cross sections. The local forward axis is Z.
struct Space {
 V p; M B{};
 V operator()(float x=0,float y=0,float z=0)const{return p+B*V{x,y,z};}
 V operator()(V q)const{return p+B*q;}
 Space child(V q,M r={})const{return {p+B*q,B*r};}
};
M up(V y,V front=Z){
 y=norm(y); V x=norm(cross(y,front)); if(len2(x)<1e-7f)x=norm(cross(y,X));
 return {x,y,cross(x,y)};
}
struct Sec{float y,w,d,z=0,x=0;};
template<class T>T spline(T b,T c,T d,T e,float t){
 return c+(d-b+(b*2.f-c*5.f+d*4.f-e+(c*3.f-b-d*3.f+e)*t)*t)*(.5f*t);
}
Sec section(const vector<Sec>& k,float v){
 int n=int(k.size())-1; float u=v*n;int i=min(n-1,int(u));float t=u-i;
 auto get=[&](float Sec::*p){return spline(k[max(i-1,0)].*p,k[i].*p,k[i+1].*p,k[min(n,i+2)].*p,t);};
 return {get(&Sec::y),max(.0001f,get(&Sec::w)),max(.0001f,get(&Sec::d)),get(&Sec::z),get(&Sec::x)};
}
V wheel(float a){return {cosf(a),sinf(a),0};}
V cycle(float a){return {sinf(a),0,cosf(a)};}
V profile(Sec s,float a,float sharp=1){
 return {s.x+spow(sinf(a),sharp)*s.w,s.y,s.z+spow(cosf(a),sharp)*s.d};
}
void turn(Stage& d,int m,Space a,V c,const vector<Sec>& k,int nx=32,int ny=18,float sharp=1){
 d.grid(m,nx,ny,[&](float u,float v){V q=profile(section(k,v),u*tau,sharp);return Vertex{a(q),c,q};},true);
}
void sphere(Stage& d,int m,Space a,V size,V c,int slices=24){d.ell(m,a.p,size,c,a.B,slices);}
void bead(Stage& d,int m,V a,float r,V c,int sl=12){d.ell(m,a,gray(r),c,{},sl);}
const V umber=rgb(0x451a26),dark=rgb(0x2e152c),ivory=rgb(0xffeed5);
float power(float a,float k){return powf(sat(a),k);}
V Stage::material(int m,V p,V n,V v,V c,V uv,int x,int y,float z)const{
 if(m==BRIGHT||m==SPECK||m==INK)return c;
 if(m==PITCH){float teeth=s(.60f,.72f,uv.y)*s(.97f,.7f,abs(uv.x))*s(.22f,.5f,uv.z);return mix(mix(c,rgb(0xc45563),s(.45f,.1f,uv.y)*.7f),ivory,teeth);}
 if(dot(n,v)<0)n=-n;
 float e=dot(n,v),h=dot(n,lamp),cold=dot(n,L.rimdir);
 V to=L.beacon-p;
 float dist=len(to);
 V a=to/max(.00001f,dist);
 float g=dot(a,n),shine=L.power/(1+6.7f*dist*dist);
 float sh=shade(p,n);
 float aoAmount=ao(x,y,n,z);
 float ref=dot(norm(a+v),n);
 float gloss=dot(norm(lamp+v),n);
 float rim=power(1-e,2.62f);
 V light=L.warm;
 V cool=L.rim;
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
    eye+=V{183,231,283}*power(dot(norm(L.rimdir+v),n),192);
    eye+=V{331,376,556}*s(.219f,.128f,len(V{uv.x+.291f,uv.y-.359f,0}));
    eye+=V{183,153,141}*s(.143f,.081f,len(V{uv.x-.429f,uv.y-.137f,0}));
    return eye;
 }
 float wrap=s(-.51f,.93f,h);
 float key=(.22f+.78f*sh)*wrap;
 float secondary=(.73f+.27f*n.y);
 V ambient=L.amb*secondary;
 V lit=ambient+L.key*key+cool*(.83f*sat(cold)+.187f*rim)+light*(shine*(.06f+sat(g))*1.76f);
 V glowBlue=L.rim*(195*L.rimAmt)*(power(sat(cold),2)*(.41f+rim)+.15f*rim);
 if(m==SKIN||m==CHIN){
    float scatter=s(-.664f,.88f,h)*(.48f+.52f*sh);
    V bounce=L.amb*V{1.44f,1.21f,1.05f}+L.key*V{.85f,.954f,1.066f}*scatter+cool*(.541f*sat(cold));
    bounce+=L.warm*(shine*(.15f+s(-.64f,.91f,g))*1.267f);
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
    res+=V{145,111,181}*power(dot(norm(L.rimdir+v),n),31);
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
