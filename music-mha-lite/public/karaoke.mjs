// Lightweight centre-band attenuation. Not source separation.
export class Karaoke {
  constructor(rate) {
    const a=hz=>1-Math.exp(-2*Math.PI*hz/Math.max(1,rate));
    this.aLow=a(180);this.aHigh=a(7000);this.aPower=a(4);this.aRamp=a(10);
    this.reset();
  }
  reset(){this.low=0;this.high=0;this.midPower=0;this.sidePower=0;this.amount=0}
  removal(l,r,on) {
    if(!on&&this.amount<.0001){this.reset();return 0}
    const mid=(l+r)*.5,side=(l-r)*.5;
    this.low+=this.aLow*(mid-this.low);this.high+=this.aHigh*(mid-this.high);
    this.midPower+=this.aPower*(mid*mid-this.midPower);
    this.sidePower+=this.aPower*(side*side-this.sidePower);
    const spatial=this.sidePower/(this.midPower+this.sidePower+1e-12);
    const target=on?Math.max(0,Math.min(1,(spatial-.0008)/.0092))*.90:0;
    this.amount+=this.aRamp*(target-this.amount);
    return this.amount*(this.high-this.low);
  }
}
