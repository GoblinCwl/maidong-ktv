(() => {
  const secure = location.protocol === 'https:';
  const endpoint = 'https://' + location.hostname + ':18766';
  const root = document.createElement('section');
  root.innerHTML = `
  <style>
  .mic-hw{display:none!important}
  #deckVoice,#voiceGuide{background:#14232b;color:#f4fbff;padding:16px;margin:12px 0;line-height:1.55;text-align:left;border:0}
  #deckVoice button,#voiceGuide button,#voiceGuide a{display:inline-block;background:#25404a;color:white;border:0;border-radius:0;padding:11px 14px;font:inherit;font-size:15px;text-decoration:none;text-align:center}
  #deckVoice .rowV{display:flex;align-items:center;justify-content:space-between;gap:10px}
  #deckVoice small,#voiceGuide small{color:#b3c9d2;font-size:13px;display:block}
  #deckVoice [hidden],#voiceGuide:not([open]){display:none!important}
  #deckVoice input{width:100%;accent-color:#71f4ca;margin:15px 0}
  #deckVoice .bright,#voiceGuide .bright{background:#70f1cb;color:#0a2021;font-weight:600}
  #voiceGuide{position:fixed;inset:0;width:min(90vw,440px);max-height:88vh;overflow:auto;margin:auto;font-size:14px;box-sizing:border-box}
  #voiceGuide::backdrop{background:#000b}
  #voiceGuide p,#voiceGuide details{margin:12px 0}
  #voiceGuide summary{color:#7cf4d1;padding:6px 0}
  #voiceGuide code{display:block;word-break:break-all;color:#fff;font:13px monospace;margin:8px 0}
  </style>
  <div id="deckVoice">
    <div class="rowV"><div><b>手机麦克风</b><small id="voiceStatus">最多 4 人同时合唱</small></div><button id="voiceStart" class="bright">开启麦克风</button></div>
    <div hidden id="voicePanel">
      <div class="rowV" style="margin-top:14px"><label for="voiceLevel">人声音量　<span id="voicePercent">25%</span></label><button id="voiceMute">静音</button></div>
      <input type="range" id="voiceLevel" min="0" max="100" value="25">
      <small>请远离音箱，先用低音量试唱。离开此网页或锁屏会断开。</small>
    </div>
  </div>
  <dialog id="voiceGuide">
    <h2>首次使用手机麦克风</h2>
    <p>浏览器需要受信任的 HTTPS 连接。普通点歌无需证书。</p>
    <p>仅在自己的设备和可信网络使用。根证书会改变系统信任，请与 Deck 上独立保存的 SHA-256 指纹核对，无法确认就不要安装。</p>
    <code id="voicePrint"></code>
    <a href="/deck.crt" download="MaidongDeck.crt">下载证书</a>
    <details><summary>安卓安装与移除</summary>下载后在设置搜索「安装证书」，选 CA 证书，选择 MaidongDeck.crt 并确认。移除时进入「受信任的凭据 → 用户」，删除 Maidong Deck Local Microphone。</details>
    <details><summary>iPhone 安装与移除</summary>用 Safari 下载，在设置 → 已下载描述文件中安装。再到通用 → 关于本机 → 证书信任设置，启用该根证书的完全信任。移除时到通用 → VPN 与设备管理删除此描述文件。</details>
    <p>完成后回到浏览器重新检测。请用系统浏览器，避免微信内置浏览器。</p>
    <small id="voiceResult"></small>
    <button class="bright" id="voiceRetry">已安装，重新检测</button> <button id="voiceCancel">仅点歌</button>
  </dialog>`;
  document.querySelector('.audio-panel').before(root);
  const el = id => root.querySelector('#voice' + id);
  const guide = el('Guide'), start = el('Start'), status = el('Status');
  const level = el('Level'), mute = el('Mute');
  function probe() {
    start.disabled = true;
    status.textContent = '检测安全连接…';
    const img = new Image();
    const end = ok => {
      img.onerror = img.onload = null;
      clearTimeout(timer);
      start.disabled = false;
      if (ok) { location.assign(endpoint + '/mobile#voice'); return; }
      status.textContent = '需要安全连接';
      if (!guide.open) guide.showModal();
      else el('Result').textContent = '仍无法建立安全连接，请核对证书、网络和浏览器。';
      fetch('/fingerprint').then(r=>r.ok?r.text():Promise.reject()).then(hash=>{
        el('Print').textContent = hash.match(/.{1,8}/g).join(' ');
      }).catch(()=>{el('Result').textContent='会话已失效，请重新扫码';});
    };
    const timer=setTimeout(()=>end(false),4500);
    img.onload=()=>end(true);
    img.onerror=()=>end(false);
    img.src=endpoint+'/ready.svg';
  }
  el('Cancel').onclick=()=>guide.close();
  el('Retry').onclick=probe;
  if (!secure) { start.onclick=probe; return; }
  if (location.hash==='#voice') {
    status.textContent='安全连接已就绪，请点开启';
    root.scrollIntoView({block:'center'});
  }
  let session=null;
  const post = body => fetch('/mic',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body),keepalive:true});
  function stop(message='已关闭') {
    const s=session;
    if(!s) return;
    session=null;
    clearTimeout(s.timer);
    s.stream?.getTracks().forEach(t=>t.stop());
    s.pc?.close();
    s.ctx?.close();
    if(s.sent) post({id:s.id,stop:true}).catch(()=>{});
    status.textContent=message;
    start.textContent='开启麦克风';
    el('Panel').hidden=true;
  }
  function volume(){
    el('Percent').textContent=level.value+'%';
    if(session?.gain) session.gain.gain.value=Number(level.value)/100;
  }
  level.oninput=volume;
  mute.onclick=()=>{
    const t=session.stream.getAudioTracks()[0];
    t.enabled=!t.enabled;
    mute.textContent=t.enabled?'静音':'取消静音';
    status.textContent=t.enabled?session.label:'已静音';
  };
  start.onclick=async()=>{
    if(session) {stop();return;}
    if(!window.isSecureContext || !navigator.mediaDevices?.getUserMedia || !window.RTCPeerConnection){
      status.textContent='请用支持麦克风的 Chrome 或 Safari 打开';return;
    }
    const s=session={id:Array.from(crypto.getRandomValues(new Uint8Array(16)),b=>b.toString(16).padStart(2,'0')).join('')};
    start.textContent='关闭麦克风';
    status.textContent='等待录音授权';
    try {
      s.ctx=new AudioContext();
      const resumed=s.ctx.resume();
      const stream=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,autoGainControl:false,noiseSuppression:false},video:false});
      if(session!==s){stream.getTracks().forEach(t=>t.stop());return;}
      s.stream=stream;
      await resumed;
      if(session!==s)return;
      status.textContent='连接 Deck…';
      s.timer=setTimeout(()=>{if(session===s)stop('连接超时，请检查局域网');},15000);
      stream.getAudioTracks()[0].onended=()=>{if(session===s)stop();};
      const dest=s.ctx.createMediaStreamDestination();
      s.gain=s.ctx.createGain();
      volume();
      s.ctx.createMediaStreamSource(stream).connect(s.gain).connect(dest);
      const pc=s.pc=new RTCPeerConnection({iceServers:[]});
      pc.addTransceiver(dest.stream.getAudioTracks()[0],{direction:'sendonly'});
      pc.onconnectionstatechange=()=>{
        if(session!==s)return;
        if(pc.connectionState==='connected'){
          clearTimeout(s.timer);
          status.textContent=s.label;
          el('Panel').hidden=false;
          mute.textContent='静音';
        }else if(['disconnected','failed','closed'].includes(pc.connectionState))stop('连接已断开');
      };
      await pc.setLocalDescription(await pc.createOffer());
      if(pc.iceGatheringState!=='complete') await new Promise(resolve=>{
        pc.onicegatheringstatechange=()=>{if(pc.iceGatheringState==='complete')resolve();};
        setTimeout(resolve,1800);
      });
      if(session!==s)return;
      s.sent=true;
      const r=await post({id:s.id,sdp:pc.localDescription.sdp});
      if(session!==s)return;
      if(r.status===409){stop('4 支麦克风均在使用，请稍后重试');return;}
      if(!r.ok){stop('连接失败，请重新扫码');return;}
      const answer=await r.json();
      s.label='麦克风 '+answer.slot+' · 正在传输';
      await pc.setRemoteDescription({type:answer.type,sdp:answer.sdp});
    }catch(e){if(session===s)stop(e.name==='NotAllowedError'?'请在浏览器允许麦克风权限':'无法连接，请检查设备和浏览器');}
  };
  window.addEventListener('pagehide',()=>stop());
  document.addEventListener('visibilitychange',()=>{if(document.hidden && session?.stream)stop();});
})();
