/* 專用動畫：g 是這一場的畫布，c 是提示時間（秒，從這一場的 0 起算）；建好元件，回傳每一格呼叫的 t=>{} */
Object.assign(scenes,{
hook(g,c){
  const box=G(g);card(box,660,220,600,360,C.hw);const lamp=led(box,960,400,190);const q=G(g);T(q,960,740,46,'程式 → ？ → 燈',{...mid,'font-weight':600,style:'fill:'+C.cop});
  return t=>{show(box,t,0);lamp(Math.floor((t-c.a)*2+100)%2===0);show(q,t,c.q)}
}});
