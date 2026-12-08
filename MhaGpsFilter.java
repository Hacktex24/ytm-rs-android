package com.stradaos.launcher;
final class MhaGpsFilter{
  static final class Fix{final double lat,lon;final float kmh,bearing;final boolean moving;Fix(double a,double b,float s,float r,boolean m){lat=a;lon=b;kmh=s;bearing=r;moving=m;}}
  private boolean ready,moving;private double lat,lon;private long at;private int starts,stops;
  boolean hasFix(){return ready;}
  private static double dist(double a,double b,double c,double d){return Math.hypot((d-b)*111320*Math.cos(Math.toRadians((a+c)/2)),(c-a)*111320);}
  Fix apply(double a,double b,float accuracy,float speed,float bearing,long ms){
    if(Double.isNaN(a)||Double.isNaN(b)||Math.abs(a)>90||Math.abs(b)>180)return null;
    if(Float.isNaN(accuracy)||accuracy<=0)accuracy=35;
    if(accuracy>65)return null;
    boolean known=!Float.isNaN(speed)&&!Float.isInfinite(speed)&&speed>=0;
    if(ready&&ms<=at)return null;
    if(!ready||ms-at>20000){ready=true;lat=a;lon=b;at=ms;starts=stops=0;moving=known&&speed>=3.5f;return new Fix(lat,lon,known?(moving?speed:0):Float.NaN,moving?bearing:Float.NaN,moving);}
    double delta=dist(lat,lon,a,b);double elapsed=Math.max(1,(ms-at)/1000.0);
    if(delta>Math.max(75,(known?speed/3.6:20)*elapsed+accuracy*2+20)&&accuracy>12)return null;at=ms;
    if(!moving){boolean plausible=known?speed>=3.2f:delta>Math.max(12,accuracy*1.4);starts=plausible?starts+1:0;if(starts>=2){moving=true;starts=stops=0;lat=a;lon=b;}}
    else{boolean stop=known?speed<1.6f:delta<Math.max(3,accuracy*.55);stops=stop?stops+1:0;
      if(stops>=3){moving=false;stops=starts=0;}else if(!stop||delta>Math.max(6,accuracy)){double k=accuracy<12?.9:.72;lat+=k*(a-lat);lon+=k*(b-lon);}}
    return new Fix(lat,lon,known?(moving?speed:0):Float.NaN,moving?bearing:Float.NaN,moving);
  }
}
