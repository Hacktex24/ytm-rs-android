import assert from "node:assert/strict";
import {Karaoke} from "./public/karaoke.mjs";
for(const rate of [44100,48000,96000]){
  let dsp=new Karaoke(rate),squared=0,result=0,bassSquared=0,bassResult=0;
  for(let i=0;i<rate;i++){
    const l=Math.sin(i*.13),r=Math.sin(i*.07);
    assert.equal(dsp.removal(l,r,false),0);
    assert.ok(dsp.removal(l,l,true)===0);
  }
  dsp=new Karaoke(rate);
  for(let i=0;i<rate;i++){
    const mid=Math.sin(2*Math.PI*1000*i/rate)*.5,side=Math.sin(2*Math.PI*510*i/rate)*.3;
    const l=mid+side,r=mid-side,rk=dsp.removal(l,r,true);
    assert.ok(Math.abs(((l-rk)-(r-rk))*.5-side)<1e-10);
    if(i>=rate/2){squared+=mid*mid;result+=(mid-rk)**2}
  }
  const voiceDb=10*Math.log10(result/squared);assert.ok(voiceDb<-8);
  dsp=new Karaoke(rate);
  for(let i=0;i<rate;i++){
    const mid=Math.sin(2*Math.PI*50*i/rate)*.5,side=Math.sin(2*Math.PI*510*i/rate)*.3;
    const k=dsp.removal(mid+side,mid-side,true);
    if(i>=rate/2){bassSquared+=mid*mid;bassResult+=(mid-k)**2}
  }
  const bassDb=10*Math.log10(bassResult/bassSquared);assert.ok(bassDb>-2);
  for(let i=0;i<rate;i++)dsp.removal(.25,-.25,false);
  assert.equal(dsp.removal(.25,-.25,false),0);
  console.log(rate+" Hz: central 1 kHz "+voiceDb.toFixed(2)+" dB; central 50 Hz "+bassDb.toFixed(2)+" dB; side unchanged, mono bypass, inactive bypass");
}
