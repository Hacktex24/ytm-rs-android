package com.stradaos.launcher;
public class MhaGpsFilterTest{
 public static void main(String[] args){
  MhaGpsFilter g=new MhaGpsFilter();MhaGpsFilter.Fix a=g.apply(20.5,-100.8,6,0,0,1000);
  for(int i=2;i<20;i++){MhaGpsFilter.Fix f=g.apply(20.5+(i%2==0?.00004:-.00004),-100.8,9,1.1f,80,i*1000);if(f.lat!=a.lat||f.lon!=a.lon||f.moving||f.kmh!=0)throw new AssertionError("stationary drift");}
  g.apply(20.5001,-100.8,5,15,0,20000);MhaGpsFilter.Fix m=g.apply(20.5002,-100.8,5,15,0,21000);
  if(!m.moving||m.kmh!=15||m.lat<=a.lat)throw new AssertionError("movement");
  if(g.apply(22,-99,120,0,0,22000)!=null)throw new AssertionError("coarse fix");
  for(int i=23;i<=25;i++)g.apply(20.5002,-100.8,6,0,0,i*1000);
  MhaGpsFilter.Fix s=g.apply(20.50024,-100.8,7,0,100,26000);if(s.moving||s.kmh!=0||!Float.isNaN(s.bearing))throw new AssertionError("stop");
  System.out.println("GPS stationary/moving/coarse/stop passed");
 }
}
