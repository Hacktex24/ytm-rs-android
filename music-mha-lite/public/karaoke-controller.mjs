// The media URLs are same-origin or local Blob URLs. Do not fetch audio again.
export function karaokeController(elements,report) {
  let ctx=null,nodes=[],available=false,enabled=false,normalizing=false,loading=null,broken=false;
  const publish=on=>{enabled=on;for(const {node} of nodes)node.port.postMessage({karaoke:on,normalize:normalizing})};
  const disable=()=>publish(false);
  async function prepare(){
    if(broken)throw Error("Karaoke no disponible en este navegador");
    if(available){await ctx.resume();return}
    if(loading)return loading;
    loading=(async()=>{
      if(!globalThis.AudioContext||!globalThis.AudioWorkletNode)throw Error("Karaoke no disponible en este navegador");
      ctx=new AudioContext();
      await ctx.resume();
      await ctx.audioWorklet.addModule("/karaoke-worklet.mjs");
      // Prepare worklets before rerouting any element, so a module failure never mutes playback.
      const prepared=elements.map(()=>new AudioWorkletNode(ctx,"mha-karaoke",{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[2]}));
      for(let i=0;i<elements.length;i++){
        const source=ctx.createMediaElementSource(elements[i]),node=prepared[i];
        nodes.push({source,node});
        source.connect(node);node.connect(ctx.destination);
        node.onprocessorerror=()=>{
          broken=true;disable();source.disconnect();node.disconnect();source.connect(ctx.destination);
          report("Karaoke no disponible; continúa el audio normal");
        };
      }
      available=true;
    })().catch(e=>{
      broken=true;disable();
      if(nodes.length){for(const {source,node} of nodes){try{source.disconnect();node.disconnect();source.connect(ctx.destination)}catch{}}}
      else if(ctx)void ctx.close().catch(()=>{});
      throw e;
    });
    return loading;
  }
  for(const el of elements)el.addEventListener("play",()=>{if(ctx?.state==="suspended"&&available)void ctx.resume().catch(()=>{})});
  return {get enabled(){return enabled},get normalizing(){return normalizing},disable,async setNormalization(on){if(on)await prepare();if(broken&&on)throw Error("Normalización no disponible");normalizing=!!on;publish(enabled);return normalizing},async toggle(stillVisible){
    if(enabled){disable();return false}
    await prepare();
    if(broken||!stillVisible())return false;
    publish(true);return true;
  }};
}
