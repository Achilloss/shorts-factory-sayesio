#pragma once
// Adapted from cpp-3d-styles 501 "Expressive feature animation" (MIT). The loft head is opened up into a cast:
// jaw, nose, brow, lids and lips are now parameters, and the mouth is driven by the recorded voice.
namespace feature {
const V lash=rgb(0x231419);
constexpr float ex=.373f,ey=.082f,er=.357f;
float bell2(float x,float y){return expf(-x*x-y*y);}
float roundAt(float r,float x,float y){return sqrtf(max(1.e-6f,r*r-x*x-y*y));}
struct Aperture{float lo,hi,u,w;};
struct Player{
 Stage& d;int who;
 float male,width,taper,jaw,eh,lipK,browK,stubble,ew;
 float startle,smile,asym,pucker,blink,open,chin,furrow,squint,worry;
 V skin,flush,brow,lipc,stub,base,target;M skull;
 Player(Stage& stage,const Perf&p):d(stage),who(p.who){
   const Palette&c=pal[who];male=who!=ELENA;
   width=who==ELENA?.785f:who==JASON?.755f:.785f;taper=who==ELENA?.17f:.06f;jaw=who==ELENA?-.01f:who==JASON?.055f:.105f;
   eh=who==ELENA?1.02f:who==JASON?.80f:.74f;ew=who==ELENA?.268f:.240f;lipK=male?.72f:1.05f;browK=who==ELENA?.82f:who==JASON?1.42f:1.25f;
   stubble=who==JASON?.30f:who==MARK?.10f:0;stub=mix(c.skin,c.hair,.62f);
   skin=c.skin;flush=c.flush;brow=who==MARK?c.hair*.72f:c.hair;lipc=c.lips;
   startle=p.up;smile=p.smile;asym=p.asym;pucker=.75f*p.round*p.open;blink=p.blink;open=p.open;furrow=p.furrow;squint=p.squint;worry=p.worry;
   chin=.075f*open+(who==JASON?.03f:who==MARK?.035f:0);
   skull={p.head.x,p.head.y,p.head.z};base=p.head.p*U-skull*V{0,.135f,0};target=p.gaze*U;
 }
 V P(V p)const{return base+skull*p;}
 float wide(float y)const{
   float r=(y-.135f)/(1.09f+chin);
   return (width+.04f*bell((y+.237f)/.29f)-taper*s(.20f,.90f,-y)+jaw*bell((y+.52f)/.24f))*sqrtf(max(.00001f,1-r*r));
 }
 float corner(float side)const{return smile*(1+.137f*side)+.30f*side*asym-.025f*startle-.42f*worry;}
 Aperture lips(float q)const{
   float half=.258f+.142f*smile-.104f*pucker+.008f*startle;
   float x=clamp(q/half,-1.f,1.f), m=sqrtf(max(0.f,1-x*x));
   float curve=-.448f+.121f*corner(x)*x*x-.039f*startle*x*x-.011f*pucker;
   float gap=(.150f+.050f*pucker)*open*m;
   return {curve-.78f*gap,curve+.22f*gap,x,m};
 }
 Aperture lids(float q)const{
   float u=clamp((abs(q)-ex)/ew,-1.f,1.f),m=powf(max(0.f,1-u*u),.65f);
   float side=q<0?-1:1;
   float axis=ey+.019f*u-.009f*u*u+.01f*side;
   float low=axis-m*(.105f*eh-.020f*smile+.023f*startle-.034f*squint);
   float high=axis+m*(.173f*eh-.024f*u+.040f*startle-.050f*squint+.006f*side-.022f*furrow);
   float seal=axis-m*(.069f);
   float close=sat(blink*1.04f+.013f*side*blink);
   return {mix(low,seal,close),mix(high,seal,close),u,m};
 }
 V globeCentre(float side)const{return {(ex*wide(ey)-.039f)*side,ey+.01f*side,.498f};}
 V globeAt(float q,float y)const{
   V c=globeCentre(q<0?-1:1);
   float x=q*wide(y);
   return {x,y,c.z+roundAt(er,x-c.x,y-c.y)};
 }
 // The outer skin, lip volume and sockets share a single differentiable base shape.
 Vertex face(float q,float y,bool back=false)const{
   float x=q*wide(y),a=abs(x),side=q<0?-1.f:1.f;
   float z=.882f*sqrtf(max(.000001f,1-sq((y-.135f)/(1.09f+chin))))*sqrtf(max(0.f,1-q*q));
   const float z0=z;
   if(back)return {P({x,y,-z-.048f*(1-q*q)}),skin,{q,y,-z}};
   float cheek=bell2((a-.49f)/.272f,(y+.208f-.073f*corner(side))/.232f);
   float socket=bell2((a-.362f)/.251f,(y-.103f)/.222f);
   float nose=bell2(x/.142f,(y+.133f)/.125f);
   float ala=bell2((a-.118f)/.073f,(y+.171f)/.068f);
   float bridge=bell2(x/.104f,(y-.001f)/.238f);
   float nostril=bell2((a-.085f)/.035f,(y+.207f-.20f*(a-.08f))/.0165f);
   float browRidge=bell2((a-.357f)/.34f,(y-.345f)/.121f);
   z+=.052f*bell2(x/.46f,(y+.49f)/.27f)+.097f*bell2(x/.298f,(y+.721f+chin)/.184f);
   z+=(.161f+.050f*male)*nose+(.048f+.022f*male)*ala+(.077f+.050f*male)*bridge-.026f*nostril;
   z+=(.088f+.050f*smile-.038f*male)*cheek+(.023f+.045f*male)*browRidge-(.045f+.02f*male)*socket;
   float groove=.37f*bell2((a-.183f-.48f*(-y-.202f))/.034f,(y+.288f)/.09f);
   z-=.012f*groove*smile;
   float philtrum=bell2(x/.033f,(y+.328f)/.083f);
   z-=.005f*philtrum;
   Aperture ap=lips(q);
   float ax=abs(q)-(.258f+.142f*smile-.104f*pucker+.008f*startle);
   float gap=y>=ap.hi?y-ap.hi:ap.lo-y;
   bool above=y>=ap.hi;
   float width=above?(.041f+.014f*bell((a-.068f)/.053f))*lipK:.068f*lipK;
   float mask=gap/(width*(.175f+.825f*ap.w));
   float lipstick=s(1.2f,.63f,mask)*s(.008f,-.009f,ax);
   float protrude=bell((mask-.47f)/.61f)*(.043f+.021f*pucker)*ap.w;
   float dimple=bell2(ax/.046f,(y-.5f*(ap.hi+ap.lo))/.037f);
   z+=protrude+.053f*pucker*bell2(x/.247f,(y+.461f)/.137f)-.015f*dimple*(.41f+smile);
   V col=mix(skin,flush,(.38f*cheek+.44f*nose+.22f*ala)*(1-.55f*male));
   col=mix(col,flush*.72f,.25f*socket);
   float beard=(s(-.16f,-.34f,y)*s(1.0f,.8f,abs(q))*(1-.75f*lipstick)*(1-.5f*bell2(x/.05f,(y+.34f)/.05f)));
   col=mix(col,stub,stubble*beard);
   col=mix(col,above?lipc*.80f:lipc,lipstick);
   col=mix(col,flush*.42f,.80f*nostril);
   col=col*(1-.067f*dimple-.053f*groove*smile-.051f*philtrum);
   col=mix(col,rgb(0x8b3539),.73f*s(.009f,.001f,gap)*s(.01f,-.008f,ax));
   // Wrap each lid around the globe, with a rolled wet inner rim.
   Aperture lid=lids(q);
   float outside=max(0.f,abs(abs(q)-ex)-ew);
   float v=y>=lid.hi?y-lid.hi:lid.lo-y;
   float dist=sqrtf(v*v+outside*outside);
   if(dist<.23f){
     float seam=q<0?-(ex+ew*lid.u):(ex+ew*lid.u);
     float along=(y>=lid.hi?lid.hi:lid.lo);
     V g=globeAt(seam,along);
     float zz=g.z+.010f+.007f*bell((dist-.026f)/.033f);
     float top=y>=lid.hi?1.f:0.f;
     float crease=bell((dist-.069f)/.018f)*lid.w*(1-.72f*blink);
     zz-=.007f*crease;
     zz-=.145f*dist*lid.w;
     z=mix(z,zz,s(.201f,.005f,dist));
     col=mix(col,rgb(0xaa5149),(.28f+.28f*top)*bell(dist/.058f));
     col=col*(1-.149f*crease);
     col=mix(col,rgb(0xec8e7d),.71f*s(.014f,.002f,dist));
   }
   z=mix(z0,z,s(1.f,.90f,abs(q)));
   return {P({x,y,z}),col,{q,y,z}};
 }
 void skinMesh(){
   auto sheet=[&](int parts,auto region){
     d.grid(SKIN,372,parts,[&](float u,float v){
       float q=sinf((u-.5f)*pi);
       return face(q,region(q,v));
     });
   };
   sheet(96,[&](float q,float v){return mix(-.955f-chin,lips(q).lo,sinf(v*pi*.5f));});
   sheet(108,[&](float q,float v){return mix(lips(q).hi,lids(q).lo,.5f-.5f*cosf(v*pi));});
   sheet(135,[&](float q,float v){return mix(lids(q).hi,1.225f+chin,1-cosf(v*pi*.5f));});
   d.grid(SKIN,70,64,[&](float u,float v){
     return face(sinf((u-.5f)*pi),.135f+(1.09f+chin)*sinf((v-.5f)*pi),true);});
   // Intraoral arch pinned to the upper jaw, the lower lip travels with the chin.
   d.grid(PITCH,100,31,[&](float u,float v){
     float q=(2*u-1)*(.258f+.142f*smile-.104f*pucker+.008f*startle);
     Aperture a=lips(q);float y=mix(a.lo,a.hi,v);
     V p=mix(face(q,a.lo).p,face(q,a.hi).p,v);
     p=p-skull.z*(.013f+.041f*a.w*sinf(pi*v));
     return Vertex{p,rgb(0x641924),{a.u,v,(a.hi-y)}};
   });
 }
 void eyes(float side){
   V centre=globeCentre(side);
   M axis=orient(skull.inv(target-P(centre)));
   auto lidAt=[&](float u,bool high){
     float q=side*(ex+ew*(2*u-1));
     auto a=lids(q);
     return globeAt(q,high?a.hi:a.lo);
   };
   if(blink<.992f)d.grid(EYE,107,53,[&](float u,float v){
      float q=side*(ex+ew*(2*u-1));
      auto a=lids(q);V p=globeAt(q,mix(a.lo,a.hi,v));
      V n=norm(p-centre);
      V pig=norm(n+V{-.081f*side,0,0});
      return Vertex{P(p),{u,v,float(who)},axis.inv(pig),skull*n};
   });
   for(bool high:{false,true}){
     d.loft(high?INK:GLAZE,65,9,[&](float u){
       V p=lidAt(u,high);
       float r=(.001f+powf(max(.0001f,sinf(pi*u)),.62f)*(high?(male>.5f?.0075f:.0125f):.0050f));
       return Vertex{P(p+Z*(high?.014f:.012f)),high?lash:rgb(0xffb19a),gray(r)};
     },skull.z);
   }
   for(int i=0;i<(male>.5f?0:26);i++){
      float u=.165f+.822f*(i+.3f*rnd(i+13))/26;
      V a=lidAt(u,true)+Z*.014f;
      float r=(.014f+.049f*powf(u,1.27f))*(.85f+.26f*rnd(i+72));
      V b=a+V{side*r*.42f,.33f*r,r*.71f};
      V c=a+V{side*r*.72f,r*(.94f-.6f*blink),r*.91f};
      d.tube(INK,6,5,[&](float v){return P(bez(a,b,c,v));},lash,.0047f,.0003f);
   }
   // Brows have separate tension and follow-through.
   auto browAt=[&](float u){
     float q=side*(.151f+.535f*u);
     float y=.334f-.030f*male+(.102f-.045f*male)*sinf(pi*(u+.07f))-.057f*u;
     y+=startle*(.060f*(1-u)+.055f)+.05f*asym*side-furrow*(.085f*(1-u)-.012f)+worry*(.075f*(1-u)-.035f*u)-.022f*blink;
     return face(q,y).p+skull.z*.011f;
   };
   d.loft(HAIR,47,12,[&](float u){
     float width=browK*.036f*powf(max(.0001f,sinf(pi*u)),.37f)*(1.31f-.77f*u);
     return Vertex{browAt(u),brow,{width,width*.47f,0}};
   },skull.z);
   for(int i=0;i<38;i++){
      float u=.91f*rnd(i*3+33);
      V a=browAt(u)+skull*V{0,-.018f*bipolar(i+16),.009f};
      V b=browAt(u+.076f)+skull*V{0,.022f*(1-u),.015f};
      d.tube(HAIR,4,4,[&](float v){return bez(a,(a+b)*.5f+skull.y*.008f,b,v);},brow*(.97f+.27f*bipolar(i)),.0037f,.0002f);
   }
 }
 void ear(float side){
   V a{(wide(-.05f)-.03f)*side,-.060f,-.041f};
   M L=ry(.82f*side)*rz(-.22f*side);
   d.globe(SKIN,52,30,[&](V q,float u,float v){
     V p=q*V{.130f,.235f,.105f};float hollow=bell2(q.x/.48f,(q.y-.13f)/.43f);
     p.z-=.074f*hollow*s(0,.5f,q.z);
     return Vertex{P(a+L*p),mix(skin,flush*.9f,.20f+.49f*hollow),p};
   });
   if(male<.5f){d.ell(GOLD,P(a+L*V{.049f*side,-.19f,.068f}),gray(.040f),rgb(0xf2c777),{},27);}
 }
 void pose(){skinMesh();eyes(-1);eyes(1);ear(-1);ear(1);}
};
}
