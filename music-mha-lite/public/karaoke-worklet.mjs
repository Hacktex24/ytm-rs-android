import {Karaoke} from "./karaoke.mjs";
class MhaKaraokeProcessor extends AudioWorkletProcessor {
  constructor(){super();this.dsp=new Karaoke(sampleRate);this.enabled=false;this.normalize=false;this.power=0;this.gain=1;
    this.powerAlpha=1-Math.exp(-1/(sampleRate*2));this.gainAlpha=1-Math.exp(-1/(sampleRate*4));
    this.port.onmessage=e=>{this.enabled=e.data?.karaoke===true;this.normalize=e.data?.normalize===true}}
  process(inputs,outputs){
    const input=inputs[0],out=outputs[0];
    if(!input?.length||!out?.length)return true;
    for(let c=0;c<out.length;c++){let src=input[c]||input[0];out[c].set(src)}
    if(input.length===2&&out.length===2){
      if(this.enabled||this.dsp.amount>=.0001){
        for(let i=0;i<out[0].length;i++){
          const k=this.dsp.removal(input[0][i],input[1][i],this.enabled);
          out[0][i]-=k;out[1][i]-=k;
        }
      } else this.dsp.reset();
    }else this.dsp.reset();
    // Slow loudness levelling, attenuation-only; preserve headroom and stereo image.
    if(this.normalize||this.gain<.9999){
      for(let i=0;i<out[0].length;i++){
        let p=0;for(let c=0;c<out.length;c++)p+=out[c][i]*out[c][i]/out.length;
        this.power+=this.powerAlpha*(p-this.power);
        let target=this.normalize?Math.min(1,0.16/Math.sqrt(Math.max(this.power,1e-9))):1;
        this.gain+=this.gainAlpha*(target-this.gain);
        for(let c=0;c<out.length;c++)out[c][i]*=this.gain
      }
    }else{this.power=0;this.gain=1}
    return true;
  }
}
registerProcessor("mha-karaoke",MhaKaraokeProcessor);
