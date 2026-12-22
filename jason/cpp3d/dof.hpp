#pragma once
// Scatter-as-gather lens blur with soft near silhouettes. depth: larger = farther. coc in output pixels.
inline void lensBlur(int w,int h,std::vector<V>&img,const std::vector<float>&depth,const std::vector<float>&coc,float cap){
  int R=int(ceilf(cap));std::vector<float> a(coc),b(coc.size());
  auto pass=[&](int n,int m,int st,int row,std::vector<float>&in,std::vector<float>&out){ // sliding maximum
    std::vector<int> q(n+1);for(int j=0;j<m;j++){int hd=0,tl=0;auto at=[&](int i){return in[j*row+i*st];};
      for(int i=0;i<n+R;i++){if(i<n){while(tl>hd&&at(q[tl-1])<=at(i))tl--;q[tl++]=i;}int c=i-R;if(c>=0&&c<n){while(q[hd]<c-R)hd++;out[j*row+c*st]=at(q[hd]);}}}};
  pass(w,h,1,w,a,b);pass(h,w,w,1,b,a);
  std::vector<V> sqr(img.size()),out(img.size());for(size_t i=0;i<img.size();i++)sqr[i]=img[i]*img[i];
  // a tight first gather removes the sampling pattern that the wide second gather would leave on small lights
  for(int stage=0;stage<2;stage++){
   const int N=stage?120:24;const float K=stage?1.f:.20f;float ox[128],oy[128],od[128];
   for(int k=0;k<N;k++){float r=sqrtf((k+.5f)/N),t=2.39996323f*k+stage;ox[k]=r*cosf(t);oy[k]=r*sinf(t);od[k]=r;}
   for(int y=0;y<h;y++)for(int x=0;x<w;x++){int i=y*w+x;float rad=max(a[i],coc[i])*K;if(max(a[i],coc[i])<.7f){out[i]=sqr[i];continue;}
    float me=coc[i],z=depth[i];float w0=stage?max(.02f,rad*rad/max(1.f,me*me)/N):1.f;V s=sqr[i]*w0;float tw=w0;
    for(int k=0;k<N;k++){int X=x+int(roundf(ox[k]*rad)),Y=y+int(roundf(oy[k]*rad));X=X<0?0:X>=w?w-1:X;Y=Y<0?0:Y>=h?h-1:Y;int j=Y*w+X;
      float d=od[k]*rad,c=(depth[j]>z*1.02f?min(coc[j],me):coc[j])*(stage?1.f:K);float q=c-d+.9f;if(q<=0)continue;if(q>1)q=1;
      if(stage&&c>1.f)q*=min(4.f,rad*rad/(c*c));
      if(!stage&&coc[j]<1.f)continue;s=s+sqr[j]*q;tw+=q;}
    out[i]=s*(1/tw);}
   sqr.swap(out);}
  for(size_t i=0;i<img.size();i++)if(coc[i]>=.7f||a[i]>=.7f)img[i]=V{sqrtf(max(0.f,sqr[i].x)),sqrtf(max(0.f,sqr[i].y)),sqrtf(max(0.f,sqr[i].z))};
}
