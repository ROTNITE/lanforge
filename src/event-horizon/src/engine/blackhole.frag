#version 300 es
precision highp float;
precision highp sampler2D;
out vec4 frag;
uniform vec2 uSize;
uniform vec3 uRadial,uForward,uRight,uUp;
uniform float uTan,uCritical,uAspect,uTime,uDisk,uNebula,uSpin,uFade,uExposure,uDetail,uBeta,uHDR;
uniform vec2 uShift;
uniform sampler2D uOrbit,uSky,uDiskTexture;
const float PI=3.141592653589793,TAU=6.283185307179586,DP=.045;
const int N=768,ROWS=193;
float row(int y,int x,float f){return mix(texelFetch(uOrbit,ivec2(x,y),0).r,texelFetch(uOrbit,ivec2(x+1,y),0).r,f);}
float orbit(float phi,int x,float f){float z=clamp(phi/DP,0.,191.9999);int j=int(z);return mix(row(j+1,x,f),row(j+2,x,f),fract(z));}
vec3 skyColor(vec3 d){vec2 uv=vec2(atan(d.z,d.x)/TAU+.5,.5-asin(clamp(d.y,-1.,1.))/PI);vec3 c=texture(uSky,uv).rgb;float neb=mix(uNebula,1.,smoothstep(.025,.15,max(c.r,max(c.g,c.b))));return c*c*1.25*neb;}
vec3 material(float r,vec3 pos,vec3 tangent,float dy,out float op){
 float inner=6.,outer=26.;float edge=smoothstep(inner,inner+.8,r)*(1.-smoothstep(outer-9.,outer,r));op=0.;if(edge<=.0001)return vec3(0);
 float a=atan(pos.z,pos.x)/TAU+.5,ratio=8./r,spin=ratio*sqrt(ratio);
 vec3 tex=texture(uDiskTexture,vec2(a-uTime*.024*uSpin*spin,(r-inner)/(outer-inner))).rgb;
 float density=clamp(.08+tex.x*1.28,0.,1.),temp=clamp((12.8-r)/7.,0.,1.),shear=clamp(.5+tex.y*.9,0.,1.3);
 vec3 vel=normalize(vec3(-pos.z,0.,pos.x));float v=1./sqrt(max(2.,r-2.)),red=sqrt(max(.01,1.-2./r));float dop=clamp(red*sqrt(1.-v*v)/(1.+v*dot(tangent,vel)),.38,1.64),beam=dop*dop*dop;
 float hot=clamp(temp*.86+(dop-1.)*.52+tex.y*.17,0.,1.);vec3 col=mix(vec3(1.,.235,.047),vec3(1.,.77,.47),smoothstep(0.,.82,hot));col=mix(col,vec3(1.,.96,.86),smoothstep(.66,1.,hot));
 float emiss=edge*ratio*ratio*ratio*1.26*(.07+3.1*density*density*density)*shear*beam*uDisk;op=clamp(edge*(.38+tex.x*.65)/max(.42,dy),0.,.97);return col*emiss;
}
void hit(float phi,int x,float f,vec3 radial,vec3 tang,float end,float dy,inout vec3 col,inout float trans){
 if(phi<=.001||phi>=end||trans<.025)return;float u=orbit(phi,x,f);if(u<=.0001)return;float r=1./u;if(r<5.4||r>29.)return;
 float co=cos(phi),si=sin(phi);vec3 at=radial*co+tang*si,across=-radial*si+tang*co;
 float v=(orbit(min(end,phi+.035),x,f)-orbit(max(0.,phi-.035),x,f))/.07;vec3 dir=normalize(-at*v/max(.001,u)+across*sqrt(max(.001,1.-2.*u)));float op;vec3 c=material(r,at,dir,dy,op);col+=c*trans;trans*=1.-op;
}
void main(){
 vec2 uv=gl_FragCoord.xy/uSize*2.-1.-uShift;vec2 p=uv*vec2(uAspect,1.)*uTan;vec3 ray=normalize(uForward+uRight*p.x+uUp*p.y);
 float c=clamp(-dot(ray,uRadial),-1.,1.),s=sqrt(max(0.,1.-c*c));vec3 tang=s>.00001?(ray+uRadial*c)/s:uRight;float cs=clamp((c-uBeta)/(1.-uBeta*c),-1.,1.),theta=atan(sqrt(max(0.,1.-cs*cs)),cs),boost=clamp(sqrt(1.-uBeta*uBeta)/(1.-uBeta*c),.65,1.7);
 float uu=theta<uCritical?.5*(1.-sqrt(max(0.,1.-theta/uCritical))):.5*(1.+sqrt(max(0.,(theta-uCritical)/(PI-uCritical))));float ix=clamp(uu*float(N-1),0.,float(N)-1.0001);int x=int(ix);float f=fract(ix);float a=texelFetch(uOrbit,ivec2(x,0),0).r,b=texelFetch(uOrbit,ivec2(x+1,0),0).r;float e=a*b>0.?mix(a,b,f):(f<.5?a:b),end=abs(e);
 vec3 col=vec3(0);float trans=1.;float phi=mod(atan(-uRadial.y,tang.y),PI),dy=length(vec2(uRadial.y,tang.y));float off=.023/max(.24,dy);
 for(int k=0;k<3;k++){if(k==2&&uDetail<.5)break;float ph=phi+float(k)*PI;if(ph>end+off)break;hit(ph,x,f,uRadial,tang,end,dy,col,trans);if(uDetail>.5&&trans>.08){vec3 halo=vec3(0);float ht=1.;hit(ph-off,x,f,uRadial,tang,end,dy,halo,ht);hit(ph+off,x,f,uRadial,tang,end,dy,halo,ht);col+=halo*.12*trans;}}
 if(e>0.&&trans>.001){vec3 dir=uRadial*cos(end)+tang*sin(end);col+=skyColor(dir)*trans;}
 float rd=abs(theta-uCritical)/max(.0001,uCritical);float ring=.016*uDisk*smoothstep(0.,.10,dy)/(1.+rd*rd*135000.);col+=vec3(1.,.55,.23)*ring;
 float vign=1.-.18*clamp(dot(p,p)/(.8+uTan*uTan),0.,1.);col=max(vec3(0),col*uExposure*boost);frag=uHDR>.5?vec4(col*pow(uFade*vign,2.),1.):vec4(sqrt(col/(1.+col))*uFade*vign,1.);
}
