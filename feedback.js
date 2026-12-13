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
        <p id="feedbackNotice"></p>
        <div id="bugVerification"></div>
        <p role="status"></p>
        <footer><button type="button">Cancel</button><button class="primary" type="submit">${enabled?'Send report':'Copy report'}</button></footer>
      </form>
    </dialog>`;
  document.body.append(dock);
  const open=dock.querySelector('#feedbackOpen'), dialog=dock.querySelector('dialog'), form=dialog.querySelector('form');
  const status=form.querySelector('[role=status]'), submit=form.querySelector('[type=submit]'), description=form.elements.message;
  const challenge=form.querySelector('#bugVerification'), close=form.querySelector('[type=button]');
  let section='Website', token='', widget=null, loading=null;
  const known=new Set(['homePanel','practicePanel','questionsPanel','notebook','progressPanel','settingsPanel','aboutPanel']);
  function loadVerification(){
    if(!enabled||widget!==null)return Promise.resolve();
    if(loading)return loading;
    loading=new Promise((resolve,reject)=>{
      const render=()=>{
        try{
          widget=window.turnstile.render(challenge,{sitekey:siteKey,action:'bug_report',size:challenge.clientWidth<300?'compact':'flexible',theme:document.documentElement.dataset.theme==='dark'?'dark':'light',appearance:'interaction-only',
            callback:value=>{token=value;if(status.textContent==='Complete the security check first.'||status.textContent.startsWith('Verification'))status.textContent='';},
            'expired-callback':()=>{token='';},
            'error-callback':()=>{token='';status.textContent='Verification unavailable. Please try again.';}});
          resolve();
        }catch(e){reject(e);}
      };
      if(window.turnstile){render();return;}
      const script=document.createElement('script');
      script.src='https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';
      script.async=true;
      script.onload=()=>window.turnstile.ready(render);
      script.onerror=()=>{script.remove();reject(Error('Verification unavailable'));};
      document.head.append(script);
    }).catch(e=>{status.textContent='Verification could not load. Reopen this window to retry.';throw e;}).finally(()=>{loading=null;});
    return loading;
  }
  open.onclick=()=>{
    const current=document.querySelector('.side-nav [data-nav][aria-current]')?.dataset.nav;
    section=known.has(current)?current:'Website';
    form.querySelector('#feedbackNotice').textContent=enabled
      ? 'Your report and current website section go to our private bug inbox via Cloudflare. Do not include personal or immigration information.'
      : 'Reporting is not connected yet. You can copy your report, but nothing will be sent.';
    status.textContent='';
    dialog.showModal();
    loadVerification().catch(()=>{});
  };
  close.onclick=()=>dialog.close();
  dialog.addEventListener('cancel',e=>{if(submit.disabled)e.preventDefault();});
  form.oninput=()=>description.setCustomValidity('');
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
    if(!token){status.textContent='Complete the security check first.';loadVerification().catch(()=>{});return;}
    submit.disabled=close.disabled=description.disabled=true;
    status.textContent='Sending…';
    const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),15000);
    try{
      const result=await fetch(endpoint,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message,section,token}),credentials:'omit',redirect:'error',referrerPolicy:'no-referrer',signal:controller.signal});
      if(!result.ok||(await result.json()).ok!==true)throw Error();
      form.reset();status.textContent='Thanks! Your bug report was received.';
    }catch{status.textContent='We could not confirm delivery. Your report is still here. Try again.';}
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
