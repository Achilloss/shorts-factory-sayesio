#pragma once
// The portrait of cpp-3d-styles 531 (MIT) opened up: jaw, nose, age, beard, glasses, speaking mouth.
#include "look.hpp"
struct Portrait{
 int who;float male,browK,stubble,open,pucker,smile,asym,up,furrow,worry,squint,blink;
 V skin,honey,blush,lip,hair,brow,iris,target;Space H0;vector<Sec> sculpt;
 const Look&K;float jaw,age,ns;
 Portrait(const Look&k,const Pose&p):who(k.fem?1:0),K(k){
   male=k.fem?0:1;browK=k.brow;stubble=k.stubble;jaw=k.jaw;age=k.age;ns=k.nose;
   open=p.open;pucker=.75f*p.round*p.open;smile=p.smile;asym=p.asym;up=p.up;furrow=p.furrow;worry=p.worry;squint=min(1.f,p.squint+.25f*age);blink=p.blink;
   skin=k.skin;blush=mix(k.flush,k.skin,.35f*male);honey=mix(skin,blush,.35f);lip=k.lips;hair=k.hair;brow=mix(k.hair*.8f,k.hair,.4f*age);iris=k.iris;target=p.gaze;
   H0.B={p.head.x*k.headw,p.head.y,p.head.z};H0.p=p.head.p*U-H0.B*V{0,.023f,-.015f};
   sculpt={{-.315f,.018f,.022f,.161f},{-.293f,.092f,.094f,.129f},{-.252f,.161f,.169f,.078f},{-.178f,.212f,.233f,.027f},{-.106f,.252f,.26f,.001f},{-.036f,.269f,.273f,-.008f},
    {.033f,.269f,.285f,-.02f},{.119f,.27f,.298f,-.019f},{.207f,.251f,.281f,-.023f},{.289f,.208f,.224f,-.029f},{.343f,.116f,.134f,-.036f},{.361f,.013f,.021f,-.041f}};
   float j=jaw;sculpt[0].w+=.02f*j;sculpt[1].w+=.040f*j;sculpt[2].w+=.044f*j;sculpt[3].w+=.030f*j;sculpt[4].w+=.010f*j;
   if(male){for(auto&q:sculpt)if(q.y>-.12f)q.w*=.955f;for(int i=0;i<3;i++)sculpt[i].z+=.010f;}
 }
 Sec at(float y)const{
    int j=0;while(j<10&&y>sculpt[j+1].y)j++;
    float t=sat((y-sculpt[j].y)/(sculpt[j+1].y-sculpt[j].y));
    return section(sculpt,(j+t)/11.f);
 }
 float relief(float x,float y)const{
    float w=abs(x),s=smile;
    float nose=ns*(.037f+.020f*male)*bell(y/.128f)*bell(x/(.032f+.006f*male))+ns*(.058f+.012f*male)*bell((y+.084f)/.036f)*bell(x/(.049f+.008f*male));
    float wing=ns*.032f*bell((y+.102f)/.022f)*bell((w-.044f)/.023f);
    float socket=-.026f*bell((w-.112f)/.082f)*bell((y-.011f)/.063f);
    float cheek=(.021f+.015f*s)*bell((w-.153f)/.084f)*bell((y+.083f-.011f*s)/.067f);
    float lips=.013f*bell((y+.166f)/.049f)*bell(x/.097f);
    float ridge=.020f*male*bell((y-.075f)/.034f)*bell((w-.10f)/.09f);
    float crease=-.0135f*age*bell((w-.088f-.055f*(-.10f-y))/.013f)*::s(-.215f,-.165f,y)*::s(-.075f,-.11f,y);float bag=.0075f*age*bell((y+.045f)/.017f)*bell((w-.112f)/.045f);
    return crease+bag+ridge+nose+wing+socket+cheek+lips;
 }
 float drop(float y)const{return -.036f*open*::s(-.165f,-.235f,y);}
 V local(float x,float y,float extra=0.f)const{
    Sec k=at(y);
    float z=k.z+k.d*sqrtf(max(0.f,1-sq(x/k.w)));
    return {x,y+drop(y),z+relief(x,y)+extra};
 }
 V q(float x,float y,float z=0)const{return H0(local(x,y,z));}
 void face(Stage&d){
   const Space&H=H0;
   d.grid(SKIN,K.lod?70:112,K.lod?56:84,[&](float u,float v){
      float y=mix(-.315f,.361f,v);
      float a=u*tau;
      Sec b=at(y);
      float x=b.w*sinf(a);
      V p={x,y+drop(y),b.z+b.d*cosf(a)+relief(x,y)*s(.1f,.57f,cosf(a))};
      float cheek=(.448f-.25f*male)*bell((abs(x)-.159f)/.068f)*bell((y+.084f)/.052f);
      float nose=.315f*bell(x/.042f)*bell((y+.084f)/.04f);
      float shadow=.27f*bell((abs(x)-.118f)/.091f)*bell((y-.048f)/.036f);
      V tone=mix(mix(skin,blush,cheek+nose*(1-.4f*male)),lip,shadow);
      tone=mix(tone,mix(skin,hair,.6f),stubble*::s(-.075f,-.15f,y)*::s(-.3f,.2f,cosf(a))*(1-.6f*bell((y+.172f)/.024f)*bell(x/.07f)));
      if(age>.3f&&cosf(a)>0){float l=0;for(float yy:{.165f,.196f,.227f})l+=bell((y-yy-.010f*bell(x/.10f))/.0045f)*bell(x/.13f);tone=tone*(1-.10f*age*l-.12f*age*bell((abs(x)-.092f-.055f*(-.10f-y))/.008f)*::s(-.215f,-.165f,y)*::s(-.075f,-.11f,y));}
      return Vertex{H(p),tone,p};
   },true);
   for(int j:{-1,1}){
      d.ell(SKIN,H(j*.269f,-.063f,-.016f),{.046f,.079f,.036f},honey,H.B*rz(-j*.178f),23);
      d.ell(SKIN,H(j*.276f,-.06f,.004f),{.027f,.047f,.017f},blush,H.B,17);
      d.ell(CHIN,q(j*.032f,-.107f,.0007f),{.012f,.0043f,.003f},umber,H.B*ry(j*.46f)*rx(.651f),13);
      eye(d,j);
   }
   extras(d);
      const float half=(.069f+.033f*smile-.026f*pucker)*(1+.07f*male),lf=1-.30f*male;
   auto mid=[&](float t){return -.174f+(.031f*smile-.026f*worry)*t*t+.016f*asym*t;};
   auto edge=[&](float t,int j){float m=powf(max(.0001f,1-t*t),.62f);return mid(t)+(j>0?.010f+.004f*pucker:-.040f-.008f*pucker)*open*m;};
   auto at3=[&](float x,float y,float z){V p=local(x,y,z);p.y=y;return H(p);};
   d.grid(PITCH,46,14,[&](float u,float v){float t=2*u-1;float y=mix(edge(t,-1),edge(t,1),v);
       return Vertex{at3(t*half,y,.0035f),rgb(0x541523),{t,v,open}};});
   for(int j:{-1,1}){
     d.grid(CHIN,47,12,[&](float u,float v){
       float t=u*2-1,x=t*(half+.004f),r=1-t*t;
       float top=(.014f+.009f*bell((abs(t)-.31f)*5.7f))*lf*powf(max(.001f,r),.68f);
       float bottom=.025f*lf*powf(max(.001f,r),.842f);
       float y=edge(t,j)+(j>0?top:-bottom)*v;
       return Vertex{at3(x,y,r*(.0065f+(.010f+.006f*pucker)*sinf(pi*min(1.f,v+.12f)))+.001f),mix(lip,skin,(j>0?.10f:.28f)*v+.12f*male),{x,y,0}};
     });
   }
   if(open<.35f)d.loft(INK,31,8,[&](float u){
      float t=2*u-1,x=t*half,r=1-t*t;
      return Vertex{at3(x,edge(t,1),.005f+.005f*r),umber,{.0040f*r*(1-open*2.5f),.0024f*r,0}};
   },H.B.z);
 }
 void extras(Stage&d){
   const Space&H=H0;
   if(K.beard){ // a shell over jaw, chin and lip that opens round the mouth
     float th=K.beard==2?.026f:.014f;V col=K.hair,col2=K.hair2;
     if(K.beard!=3)d.grid(HAIR,96,40,[&](float u,float v){float a=mix(-1.92f,1.92f,u),y=mix(-.330f,mix(-.045f,-.112f,bell(a/.95f)),v);
       float yy=max(-.314f,y);Sec b=at(yy);float x=b.w*sinf(a);float w=abs(x);
       float hole=bell(x/(.092f+.02f*smile))*bell((yy+.176f+.02f*open)/(.026f+.02f*open));
       float edge=::s(0,.16f,v)*::s(1,.86f,v)*::s(0,.10f,u)*::s(1,.90f,u);
       float o=th*edge*(1+.35f*noise(V{x*90,y*60,3}))-.030f*hole-.004f*(1-edge)-.02f*bell(w/.02f)*bell((yy+.12f)/.02f);
       V p{x*(1+o/.25f),y+drop(yy)-(K.beard==2?.018f*::s(-.24f,-.32f,y):0),b.z+(b.d+o)*cosf(a)+relief(x,yy)*::s(.1f,.57f,cosf(a))};
       return Vertex{H(p),mix(col,col2,.5f+.5f*noise(V{x*70,y*40,1})),V{x*2,y*2,0}};});
     for(int j:{-1,1})d.loft(HAIR,14,8,[&](float t){float x=j*(.008f+.085f*t),y=-.128f-.030f*t*t+.012f*smile*t;float r=.014f*powf(max(.0001f,sinf(pi*(.12f+.86f*t))),.7f);
       return Vertex{q(x,y,.010f),mix(col,col2,.4f),{r,.010f,0}};},H.B.z);
   }
   if(K.glasses){V fr=K.glasses==2?V{190,160,96}:rgb(0x2b2430);
     for(int j:{-1,1}){Space E={q(.112f*j,.0f,.040f),H.B*ry(j*.22f)};
       d.grid(K.glasses==2?GOLD:SILK,40,6,[&](float u,float v){float a=u*tau,c=cosf(a),n=sinf(a);float rx=.078f,ry_=.060f;V e{spow(c,.8f)*rx,spow(n,.8f)*ry_-.008f,0};V nn=norm(V{c/rx,n/ry_,0});
         return Vertex{E(e+nn*(.0062f*cosf(v*tau))+Z*(.0062f*sinf(v*tau))),fr,e};},true,true);
       d.tube(SILK,6,6,[&](float t){return mix(E(j*.074f,.012f,0),H(j*.272f,.012f,.0f),t);},fr,.0055f);}
     d.tube(SILK,6,6,[&](float t){return mix(q(-.036f,.006f,.042f),q(.036f,.006f,.042f),t)+H.B.y*(.010f*sinf(pi*t));},fr,.0055f);}
   if(K.earring)for(int j:{-1,1})d.ell(GOLD,H(j*.279f,-.150f,.004f),{.011f,.016f,.011f},K.earring==2?rgb(0x18a872):V{244,226,196},H.B,12);
   if(K.tears>0)for(int j:{-1,1}){V a=q(j*.112f,-.055f,.004f);d.ell(CHIN,a,{.006f,.011f,.004f},V{235,215,215},H.B,8);d.ell(CHIN,q(j*.128f,-.115f,.003f),{.005f,.012f,.004f},V{235,205,200},H.B,8);}
 }
 void eye(Stage&d,int j){
    const Space&H=H0;
    Space E={q(.109f*j,.007f),H.B*ry(j*.392f)};
    V centre=E(0,0,-.061f);
    V gaze=norm(target-centre);
    V look=H.B.inv(gaze);
    M G=orient(E.B*norm(V{.612f*look.x+.038f-.043f*j,.68f*look.y,.988f}));
    float open=max(.019f,(1-blink)*(1-.38f*squint));
    float size=(.046f+.010f*up-.006f*smile)*(1-.17f*male);
    float width=.076f*(1-.09f*male);
    auto lens=[&](float t,float k,float inflate){
       float h=powf(max(.0001f,1-t*t),.767f);
       float x=t*width*j,y=.008f*t+h*size*(k*open-.354f*(1-open))+.006f*h;
       float z=sqrtf(max(.00001f,sq(.0977f)-x*x-y*y));
       return centre+E.B*V{x,y,z+inflate};
    };
    if(open>.041f)d.grid(IRIS,36,21,[&](float u,float v){
       V p=lens(2*u-1,2*v-1,0);
       V n=norm(p-centre);
       V g=G.inv(n);
       return Vertex{p,iris,{g.x*2.04f,g.y*2.04f,1-v},n};
    });
    for(int side:{1,-1}){
       auto rim=[&](float t){return lens(t,float(side),.0021f);};
       d.grid(SKIN,36,9,[&](float u,float v){
          float t=2*u-1; V a=rim(t);
          V b=H.B.inv(a-H.p);
          float k=powf(max(.001f,1-t*t),.436f);
          float x=b.x+.004f*j*t*v;
          float y=b.y+v*side*(side>0?.061f:.048f)*k;
          V p=mix(a,q(x,y,-.001f),v);
          p+=E.B.z*(.005f*sinf(pi*v)*k);
          return Vertex{p,mix(side>0?lip:honey,skin,.51f+.49f*v),{x,y,v}};
       });
       d.loft(HAIR,29,8,[&](float u){
          float t=u*2-1;
          float r=(side>0?.0077f*(1-.52f*male):.0021f)*powf(max(.0001f,sinf(pi*u)),.49f)*(.53f+.981f*u);
          return Vertex{rim(t)+E.B.z*.0013f,side>0?dark:umber,{r,r*.74f,0}};
       },E.B.z);
       if(side>0&&male<.5f)for(int k=0;k<7;k++){
          V a=rim(.29f+.109f*k),b=a+E.B*V{j*.015f,.005f,.008f};
          V end=b+E.B*V{.018f*j,.016f+.003f*k,.006f};
          d.stroke(HAIR,a,b,b,end,dark,.0043f,.0001f,10);
       }
    }
    d.loft(HAIR,32,10,[&](float u){
       float x=j*(.047f+.151f*u);
       float y=.103f-.010f*male+(.019f-.008f*male)*sinf(pi*u)-.019f*u+.024f*up+.012f*asym*j-furrow*(.026f*(1-u)-.004f)+worry*(.026f*(1-u)-.010f*u);
       float w=browK*.013f*powf(max(.0001f,sinf(pi*u)),.48f)*(1.416f-.998f*u);
       return Vertex{q(x,y,.004f),brow,{w,.007f,0}};
    },E.B.z);
 }
};
