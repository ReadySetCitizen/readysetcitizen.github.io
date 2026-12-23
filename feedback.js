// Public configuration only. The secret is stored exclusively in the Worker.
(() => {
  const endpoint = 'https://readysetcitizen-bugs.alexandervidev.workers.dev/report';
  const siteKey = '0x4AAAAAAGtI1NpYSs4Po25A';
  const enabled = location.origin === 'https://readysetcitizen.github.io' && /^https:\/\/[a-z0-9.-]+\.workers\.dev\/report$/.test(endpoint) && Boolean(siteKey);
  const style = document.createElement('style');
  style.textContent = `
    #feedbackDock{height:78px;display:flex;align-items:center;justify-content:flex-end;padding-right:16px}
    #feedbackOpen{min-height:44px;display:flex;align-items:center;gap:8px;border-radius:24px;background:var(--paper);color:var(--blue);border:1px solid var(--line);box-shadow:0 3px 14px #07142a20}
    #feedbackOpen.floating{position:fixed;bottom:max(14px,env(safe-area-inset-bottom));right:14px;z-index:30}
    #feedbackDialog{color:var(--ink);background:var(--paper);width:min(420px,calc(100% - 24px));max-height:90dvh;padding:20px;border:1px solid var(--line);border-radius:16px;overflow:auto;margin:auto}
    #feedbackDialog::backdrop{background:#05182b99}
    #feedbackDialog form,#feedbackDialog label{display:grid;gap:8px;min-width:0}
    #feedbackDialog form{gap:14px}
    #feedbackDialog h2,#feedbackDialog p{margin:0}
    #feedbackDialog p{font-size:14px}
    #feedbackDialog [role=status]:empty{display:none}
    #feedbackDialog [role=status][data-state=success]{padding:12px;border:1px solid currentColor;border-radius:10px;color:#166534;background:#f0fdf4;font-weight:650}
    [data-theme=dark] #feedbackDialog [role=status][data-state=success]{color:#bbf7d0;background:#143425}
    #feedbackDialog [role=status][data-state=error]{color:var(--ink);font-weight:600}
    #feedbackDialog :is(textarea,select,input){width:100%;min-width:0;background:var(--soft);color:var(--ink);font:inherit;font-size:16px;padding:10px;border-radius:8px;border:1px solid var(--muted)}
    #feedbackDialog textarea{resize:vertical}
    #feedbackDialog button{min-height:44px}
    #feedbackDialog footer{display:flex;justify-content:flex-end;gap:8px;flex-wrap:wrap}
    @media(max-width:680px){#feedbackOpen span{display:none}#feedbackOpen{width:44px;justify-content:center;padding:0}}
  `;
  document.head.append(style);
  const dock = document.createElement('div');
  dock.id = 'feedbackDock';
  dock.innerHTML = `
    <button id="feedbackOpen" aria-label="Report a bug" title="Report a bug" aria-haspopup="dialog">
      <svg width="20" height="20" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linejoin="round" aria-hidden="true">
        <path d="M6 4h12a3 3 0 0 1 3 3v8a3 3 0 0 1-3 3h-8l-6 4v-5a3 3 0 0 1-3-3V7a3 3 0 0 1 3-3Z M7 9h10M7 13h6"/>
      </svg><span>Report a bug</span>
    </button>
    <dialog id="feedbackDialog" aria-labelledby="feedbackTitle">
      <form>
        <h2 id="feedbackTitle">Report a bug</h2>
        <label>What went wrong?<textarea name="message" rows="4" required minlength="3" maxlength="2000" placeholder="For example, the microphone stops recording…"></textarea></label>
        <p id="feedbackNotice"></p><p>For privacy or accessibility requests, describe the issue here. <a href="guides/privacy.html#contact" target="_blank" rel="noopener">Report privacy</a></p>
        <div id="bugVerification"></div>
        <p role="status"></p>
        <footer><button type="button">Cancel</button><button class="primary" type="submit">${enabled?'Send report':'Copy report'}</button></footer>
      </form>
    </dialog>`;
  document.body.append(dock);
  const open=dock.querySelector('#feedbackOpen'), dialog=dock.querySelector('dialog'), form=dialog.querySelector('form');
  const status=form.querySelector('[role=status]'), submit=form.querySelector('[type=submit]'), description=form.elements.message;
  const challenge=form.querySelector('#bugVerification'), close=form.querySelector('[type=button]');
  let section='Website', token='', widget=null, loading=null, verificationWait=null, verificationError='';
  function showStatus(message,state=''){status.textContent=message;status.dataset.state=state;}
  function settleVerification(value){if(verificationWait)verificationWait(value);}
  function waitForVerification(){
    if(token)return Promise.resolve(token);
    return new Promise(resolve=>{
      const timer=setTimeout(()=>finish(''),25000);
      function finish(value){clearTimeout(timer);verificationWait=null;resolve(value);}
      verificationWait=finish;
      loadVerification().catch(()=>finish(''));
    });
  }
  const known=new Set(['homePanel','practicePanel','questionsPanel','notebook','progressPanel','settingsPanel','aboutPanel']);
  function loadVerification(){
    if(!enabled||widget!==null)return Promise.resolve();
    if(loading)return loading;
    loading=new Promise((resolve,reject)=>{
      const render=()=>{
        try{
          widget=window.turnstile.render(challenge,{sitekey:siteKey,action:'bug_report',size:challenge.clientWidth<300?'compact':'flexible',theme:document.documentElement.dataset.theme==='dark'?'dark':'light',appearance:'always',
            callback:value=>{token=value;verificationError='';settleVerification(value);},
            'expired-callback':()=>{token='';},
            'error-callback':code=>{token='';verificationError='Security verification failed'+(/^\d{6}$/.test(String(code))?' (code '+code+')':'')+'. Try again or use a different browser.';settleVerification('');if(status.dataset.state!=='success')showStatus(verificationError,'error');},
            'timeout-callback':()=>{token='';verificationError='Security check timed out. Try again.';settleVerification('');if(status.dataset.state!=='success')showStatus(verificationError,'error');}});
          resolve();
        }catch(e){reject(e);}
      };
      if(typeof window.turnstile?.render==='function'){render();return;}
      // Cloudflare's explicit onload callback is compatible with asynchronous
      // scripts; turnstile.ready() is not. Register before loading the script.
      const script=document.createElement('script');
      const callbackName='readySetCitizenTurnstileLoaded';
      let finished=false;
      const cleanup=()=>{clearTimeout(timer);delete window[callbackName];};
      const fail=()=>{if(finished)return;finished=true;cleanup();script.remove();reject(Error('Verification unavailable'));};
      const timer=setTimeout(fail,20000);
      window[callbackName]=()=>{
        if(finished)return;
        if(typeof window.turnstile?.render!=='function'){fail();return;}
        finished=true;cleanup();render();
      };
      script.src='https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload='+callbackName;
      script.async=true;
      script.onerror=fail;
      document.head.append(script);
    }).catch(e=>{verificationError='Security verification could not load. Check whether your browser blocks challenges.cloudflare.com.';showStatus(verificationError,'error');throw e;}).finally(()=>{loading=null;});
    return loading;
  }
  open.onclick=()=>{
    const current=document.querySelector('.side-nav [data-nav][aria-current]')?.dataset.nav;
    section=known.has(current)?current:'Website';
    form.querySelector('#feedbackNotice').textContent=enabled
      ? 'Do not include personal or immigration information.'
      : 'Reporting is not connected yet. You can copy your report, but nothing will be sent.';
    showStatus('');
    dialog.showModal();
    loadVerification().catch(()=>{});
  };
  close.onclick=()=>dialog.close();
  dialog.addEventListener('cancel',e=>{if(submit.disabled)e.preventDefault();});
  description.addEventListener('input',()=>{description.setCustomValidity('');if(status.dataset.state==='success')showStatus('');});
  form.onsubmit=async event=>{
    event.preventDefault();
    if(submit.disabled)return;
    const message=description.value.trim();
    if(message.length<3){description.setCustomValidity('Describe the bug first.');description.reportValidity();return;}
    if(!enabled){
      try{await navigator.clipboard.writeText(section+': '+message);status.textContent='Report copied. Nothing was sent.';}
      catch{description.select();status.textContent='Copy your description manually. Nothing was sent.';}
      return;
    }
    submit.disabled=close.disabled=description.disabled=true;
    if(!token){
      verificationError='';showStatus('Verifying…');
      const verified=await waitForVerification();
      if(!verified){
        showStatus(verificationError||'Security verification could not be completed. Your report is still here. Try again.','error');
        submit.disabled=close.disabled=description.disabled=false;
        if(widget!==null){try{window.turnstile.reset(widget);}catch{widget=null;challenge.replaceChildren();}}
        return;
      }
    }
    showStatus('Sending…');
    const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),15000);
    try{
      const result=await fetch(endpoint,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message,section,token}),credentials:'omit',redirect:'error',referrerPolicy:'no-referrer',signal:controller.signal});
      if(result.status===429){showStatus('Too many or repeated reports. Your report is still here. Wait at least 2 minutes before trying again.','error');return;}
      if(!result.ok)throw Error();
      const receipt=await result.json();
      if(receipt.ok!==true)throw Error();
      const reference=/^[0-9a-f-]{36}$/i.test(receipt.id||'')?' Keep this report ID for deletion requests: '+receipt.id:'';
      form.reset();showStatus('✓ Report sent successfully. Thank you!'+reference,'success');
    }catch{showStatus('We could not confirm delivery. Your report is still here. Try again.','error');}
    finally{
      clearTimeout(timer);token='';
      submit.disabled=close.disabled=description.disabled=false;
      if(widget!==null){try{window.turnstile.reset(widget);}catch{widget=null;challenge.replaceChildren();}}
    }
  };
  // Dock below the page whenever floating would cover an interactive control.
  let frame;
  function position() {
    frame = null;
    open.classList.add('floating');
    const box = open.getBoundingClientRect();
    for (const control of document.querySelectorAll('a, button, input, textarea, select, summary, [tabindex]')) {
      if (dock.contains(control)) continue;
      const r = control.getBoundingClientRect();
      if (r.width && r.height && r.right > box.left && r.left < box.right &&
          r.bottom > box.top && r.top < box.bottom) {
        open.classList.remove('floating');
        break;
      }
    }
  }
  function schedule() { if (!frame) frame = requestAnimationFrame(position); }
  window.addEventListener('scroll', schedule, {passive:true});
  window.addEventListener('resize', schedule);
  new ResizeObserver(schedule).observe(document.body);
  schedule();
})();
