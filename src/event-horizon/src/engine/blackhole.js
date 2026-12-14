// Schwarzschild null geodesics in geometrized units G=M=c=1.
// Integrate d2u/dphi2 = 3u^2-u, u=1/r, via velocity Verlet. A ray lies in a plane
// through the centre. The dense table resolves directions near the critical impact b=3sqrt(3).
const RAYS=768, ORBIT_ROWS=193, DPHI=.045, MAX_PHI=(ORBIT_ROWS-1)*DPHI, CRIT_B=3*Math.sqrt(3);
function criticalAngle(r){let a=Math.asin(clamp(CRIT_B*Math.sqrt(1-2/r)/r));return r>=3?a:PI-a;}
class OrbitTable{
 constructor(){this.data=new Float32Array(RAYS*(ORBIT_ROWS+1));this.radius=0;this.version=0;this.crit=0;this.ms=0;}
 update(r,quality=1){if(r===this.radius&&quality===this.quality)return false;this.quality=quality;const start=performance.now();this.radius=r;this.crit=criticalAngle(r);const d=this.data, root=Math.sqrt(1-2/r),sub=quality===0?3:quality>=3?5:4,step=DPHI/sub;
 for(let x=0;x<RAYS;x++){
  const s=x/(RAYS-1),q=2*s-1;let theta=q<0?this.crit*(1-q*q):this.crit+(PI-this.crit)*q*q;
  theta=clamp(theta,.00006,PI-.00006);const b=r*Math.sin(theta)/root;let u=1/r,v=root*Math.cos(theta)/(r*Math.sin(theta));
  // Inward rays have increasing inverse radius. Outward rays start decreasing.
  let acc=3*u*u-u,stop=0;d[RAYS+x]=u;
  for(let j=1;j<ORBIT_ROWS;j++){
   if(!stop){for(let k=0;k<sub;k++){
    const old=u;u+=v*step+.5*acc*step*step;const aa=3*u*u-u;v+=(acc+aa)*.5*step;acc=aa;
    if(u<=0||u>=.5){let bound=u<=0?0:.5;const fraction=clamp((bound-old)/(u-old));let phi=((j-1)*sub+k+fraction)*step;stop=bound===0?phi:-phi;u=bound;break;}
   }}d[(j+1)*RAYS+x]=u;
  }
  // A ray remaining close to the unstable photon sphere beyond our finite orbit budget.
  if(!stop)stop=-MAX_PHI;
  d[x]=stop;
 }
 this.ms=performance.now()-start;this.version++;return true;
 }
}
