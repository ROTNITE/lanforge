/* Portable software renderer. Compiled to WebAssembly without a runtime.
   Same geodesic table, ray-plane intersections and disk transfer model as GLSL. */
#define PI 3.14159265358979323846f
#define TAU 6.2831853071795864769f
#define N 768
#define ROWS 193
#define DP .045f
#define SW 4096
#define SH 2048
#define DW 2048
#define DH 512
#define MAXPIX 1600000
static unsigned char sky[SW*SH*4], disk[DW*DH*4], pixels[MAXPIX*4];
static float lut[N*(ROWS+1)], p[40];
__attribute__((export_name("sky_ptr"))) unsigned char*sky_ptr(){return sky;}
__attribute__((export_name("disk_ptr"))) unsigned char*disk_ptr(){return disk;}
__attribute__((export_name("pixels_ptr"))) unsigned char*pixels_ptr(){return pixels;}
__attribute__((export_name("lut_ptr"))) float*lut_ptr(){return lut;}
__attribute__((export_name("params_ptr"))) float*params_ptr(){return p;}
typedef struct{float x,y,z;} V;
static inline float minf(float a,float b){return a<b?a:b;}
static inline float maxf(float a,float b){return a>b?a:b;}
static inline float absf(float a){return a<0?-a:a;}
static inline float cl(float a,float lo,float hi){return minf(hi,maxf(lo,a));}
static inline float lerp(float a,float b,float f){return a+(b-a)*f;}
static inline float sm(float a,float b,float x){float t=cl((x-a)/(b-a),0,1);return t*t*(3-2*t);}
static inline float sq(float x){return x*x;}
static inline float root(float x){return __builtin_sqrtf(maxf(0,x));}
static inline V add(V a,V b){return(V){a.x+b.x,a.y+b.y,a.z+b.z};}
static inline V scale(V a,float b){return(V){a.x*b,a.y*b,a.z*b};}
static inline V sub(V a,V b){return add(a,scale(b,-1));}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V norm(V a){return scale(a,1/maxf(.0000001f,root(dot(a,a))));}
static inline V mixv(V a,V b,float f){return add(a,scale(sub(b,a),f));}
static inline float wrap(float x){int i=(int)x;return x-i+(x<i?1:0);}
// polynomial atan on [0,1], absolute error < 0.00002 rad
static inline float atan01(float a){float s=a*a;return a*(.99997726f+s*(-.33262347f+s*(.19354346f+s*(-.11643287f+s*(.05265332f-s*.01172120f)))));}
static inline float at2(float y,float x){float ax=absf(x),ay=absf(y);float a=ay<=ax?atan01(ay/maxf(ax,1e-12f)):PI*.5f-atan01(ax/maxf(ay,1e-12f));if(x<0)a=PI-a;return y<0?-a:a;}
static inline float cs(float a){a=(wrap(a/TAU+.5f)-.5f)*TAU;float s=1;if(a>PI*.5f){a=PI-a;s=-1;}else if(a< -PI*.5f){a=-PI-a;s=-1;}float z=a*a;return s*(1+z*(-.5f+z*(.04166664f+z*(-.00138873f+z*.00002438f))));}
static inline float sn(float a){return cs(a-PI*.5f);}
static inline V sample(unsigned char*im,int w,int h,float u,float v){float xx=wrap(u)*w-.5f,yy=cl(v,0,1)*(h-1);int x=(int)xx;if(xx<x)x--;int y=(int)yy;float fx=xx-x,fy=yy-y;int x0=(x+w)%w,x1=(x0+1)%w,y1=minf(y+1,h-1);unsigned char *a=im+(y*w+x0)*4,*b=im+(y*w+x1)*4,*c=im+(y1*w+x0)*4,*d=im+(y1*w+x1)*4;return(V){lerp(lerp(a[0],b[0],fx),lerp(c[0],d[0],fx),fy)/255.f,lerp(lerp(a[1],b[1],fx),lerp(c[1],d[1],fx),fy)/255.f,lerp(lerp(a[2],b[2],fx),lerp(c[2],d[2],fx),fy)/255.f};}
static inline V skycol(V dir){float u=at2(dir.z,dir.x)/TAU+.5f,v=.5f-at2(dir.y,root(dir.x*dir.x+dir.z*dir.z))/PI;V c=sample(sky,SW,SH,u,v);float m=maxf(c.x,maxf(c.y,c.z));float neb=lerp(p[17],1,sm(.025f,.15f,m));return scale((V){sq(c.x),sq(c.y),sq(c.z)},1.25f*neb);}
static inline float row(int r,int x,float f){return lerp(lut[r*N+x],lut[r*N+x+1],f);}
static inline float orbit(float phi,int x,float f){float z=cl(phi/DP,0,ROWS-1.0001f);int a=(int)z;return lerp(row(a+1,x,f),row(a+2,x,f),z-a);}
static inline V material(float r,V pos,V tangent,float phase,float dy,float *opacity){
 float inner=6.0f,outer=26.f;float edge=sm(inner,inner+.8f,r)*(1-sm(outer-9,outer,r));if(edge<=.0001f){*opacity=0;return(V){0,0,0};}
 float a=at2(pos.z,pos.x)/TAU+.5f;float ratio=8/r;float spin=ratio*root(ratio);V tex=sample(disk,DW,DH,a-p[15]*.024f*p[18]*spin,(r-inner)/(outer-inner));
 float density=cl(.08f+tex.x*1.28f,0,1);float temp=cl((12.8f-r)/7,0,1);float shear=cl(.5f+tex.y*.9f,0,1.3f);
 V vel=norm((V){-pos.z,0,pos.x});float v=1/root(maxf(2,r-2));float red=root(maxf(.01f,1-2/r));float dop=cl(red*root(1-v*v)/(1+v*dot(tangent,vel)),.38f,1.64f);float beam=dop*dop*dop;
 float hot=cl(temp*.86f+(dop-1)*.52f+tex.y*.17f,0,1);V cold={1,.235f,.047f},warm={1,.77f,.47f},white={1,.96f,.86f};V col=mixv(cold,warm,sm(0,.82f,hot));col=mixv(col,white,sm(.66f,1,hot));
 float emiss=edge*ratio*ratio*ratio*1.26f*(.07f+3.1f*sq(density)*density)*shear*beam*p[16];float tau=edge*(.38f+tex.x*.65f)/maxf(.42f,dy);*opacity=cl(tau,.0f,.97f);return scale(col,emiss);
}
static inline void hit(float phi,int x,float f,V radial,V tang,float end,float dy,V *color,float *trans){
 if(phi<=.001f||phi>=end||*trans<.025f)return;float u=orbit(phi,x,f);if(u<=.0001f)return;float r=1/u;if(r<5.4f||r>29)return;float co=cs(phi),si=sn(phi);V at=add(scale(radial,co),scale(tang,si));V across=add(scale(radial,-si),scale(tang,co));float u0=orbit(maxf(0,phi-.035f),x,f),u1=orbit(minf(end,phi+.035f),x,f);float v=(u1-u0)/.07f;V dir=norm(add(scale(at,-v/maxf(.001f,u)),scale(across,root(maxf(.001f,1-2*u)))));float op=0;V col=material(r,at,dir,phi,dy,&op);*color=add(*color,scale(col,*trans));*trans*=1-op;
}
static inline float tone(float x){x=maxf(0,x);return root(x/(1+x));}
static float bloomA[210000],bloomB[210000];
static void bloom(int w,int h,float intensity){
 int bw=(w+4)/5,bh=(h+4)/5;if(bw*bh*3>210000)return;
 for(int y=0;y<bh;y++)for(int x=0;x<bw;x++){float rr=0,gg=0,bb=0;int ct=0;for(int j=y*5;j<minf(h,y*5+5);j++)for(int i=x*5;i<minf(w,x*5+5);i++){int o=(j*w+i)*4;float r=pixels[o],g=pixels[o+1],b=pixels[o+2];float lum=.28f*r+.60f*g+.12f*b;float t=sm(138,223,lum);rr+=r*t;gg+=g*t;bb+=b*t;ct++;}int z=(y*bw+x)*3;bloomA[z]=rr/ct;bloomA[z+1]=gg/ct;bloomA[z+2]=bb/ct;}
 const float k[5]={.06136f,.24477f,.38774f,.24477f,.06136f};
 for(int y=0;y<bh;y++)for(int x=0;x<bw;x++)for(int c=0;c<3;c++){float v=0;for(int a=-2;a<=2;a++)v+=bloomA[(y*bw+(int)cl(x+a,0,bw-1))*3+c]*k[a+2];bloomB[(y*bw+x)*3+c]=v;}
 for(int y=0;y<bh;y++)for(int x=0;x<bw;x++)for(int c=0;c<3;c++){float v=0;for(int a=-2;a<=2;a++)v+=bloomB[((int)cl(y+a,0,bh-1)*bw+x)*3+c]*k[a+2];bloomA[(y*bw+x)*3+c]=v;}
 for(int y=0;y<h;y++){float fy=cl(y/5.f-.4f,0,bh-1);int y0=(int)fy,y1=minf(y0+1,bh-1);fy-=y0;for(int x=0;x<w;x++){float fx=cl(x/5.f-.4f,0,bw-1);int x0=(int)fx,x1=minf(x0+1,bw-1);fx-=x0;int o=(y*w+x)*4;for(int c=0;c<3;c++){float a=lerp(bloomA[(y0*bw+x0)*3+c],bloomA[(y0*bw+x1)*3+c],fx),b=lerp(bloomA[(y1*bw+x0)*3+c],bloomA[(y1*bw+x1)*3+c],fx);float glow=lerp(a,b,fy)*intensity;pixels[o+c]=(unsigned char)cl(pixels[o+c]+glow*(1-pixels[o+c]/255.f),0,255);}}}
}
__attribute__((export_name("render"))) int render(int w,int h){if(w*h>MAXPIX)return 0;V radial={p[0],p[1],p[2]},forward={p[3],p[4],p[5]},right={p[6],p[7],p[8]},up={p[9],p[10],p[11]};float crit=p[13],tan=p[12],aspect=p[14],fade=p[19],expo=p[20],sx=p[21],sy=p[22];
 for(int j=0;j<h;j++){float yy=(1-2*(j+.5f)/h-sy)*tan;for(int i=0;i<w;i++){float xx=(2*(i+.5f)/w-1-sx)*tan*aspect;V ray=norm(add(forward,add(scale(right,xx),scale(up,yy))));float c=cl(-dot(ray,radial),-1,1),s=root(1-c*c);V tang=s>.00001f?scale(add(ray,scale(radial,c)),1/s):right;float beta=p[24];float cstatic=cl((c-beta)/(1-beta*c),-1,1);float theta=at2(root(1-cstatic*cstatic),cstatic);float boost=cl(root(1-beta*beta)/(1-beta*c),.65f,1.7f);
 float uu=theta<crit?.5f*(1-root(maxf(0,1-theta/crit))):.5f*(1+root(maxf(0,(theta-crit)/(PI-crit))));float ix=cl(uu*(N-1),0,N-1.0001f);int x=(int)ix;float f=ix-x;float a=lut[x],b=lut[x+1];float e=a*b>0?lerp(a,b,f):(f<.5f?a:b),end=absf(e);
 V col={0,0,0};float trans=1;float phi=at2(-radial.y,tang.y);if(phi<0)phi+=PI;if(phi>=PI)phi-=PI;float dy=root(sq(radial.y)+sq(tang.y));
 // Disk is a stratified, finite-thickness emission layer. Sample central and
 // displaced intersections, with thickness increasing for grazing angles.
 float off=.023f/maxf(.24f,dy);for(int k=0;k<(p[23]>.5f?3:2);k++){float ph=phi+k*PI; if(ph>end+off)break;hit(ph,x,f,radial,tang,end,dy,&col,&trans);if(p[23]>.5f&&trans>.08f){V halo={0,0,0};float ht=1;hit(ph-off,x,f,radial,tang,end,dy,&halo,&ht);hit(ph+off,x,f,radial,tang,end,dy,&halo,&ht);col=add(col,scale(halo,.12f*trans));}}
 if(e>0&&trans>.001f){V dir=add(scale(radial,cs(end)),scale(tang,sn(end)));col=add(col,scale(skycol(dir),trans));}
 // unresolved higher-order photon images, restrained and modulated by the disk.
 float rd=absf(theta-crit)/maxf(.0001f,crit);float ring=1/(1+rd*rd*135000.f);ring*=.016f*p[16]*sm(.0f,.10f,dy);col=add(col,scale((V){1,.55f,.23f},ring));
 float vign=1-.18f*cl((xx*xx+yy*yy)/(.8f+tan*tan),0,1);expo=p[20]*boost;float k=fade*vign;int o=(j*w+i)*4;pixels[o]=(unsigned char)(cl(tone(col.x*expo)*k,0,1)*255+.5f);pixels[o+1]=(unsigned char)(cl(tone(col.y*expo)*k,0,1)*255+.5f);pixels[o+2]=(unsigned char)(cl(tone(col.z*expo)*k,0,1)*255+.5f);pixels[o+3]=255;
 }}if(p[23]>.5f&&fade>.001f)bloom(w,h,.18f);return w*h;}
