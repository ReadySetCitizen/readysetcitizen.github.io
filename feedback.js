// Leave empty until the owner approves Formspree and configures a public form ID.
(() => {
  const formId = '';
  const enabled = /^[a-zA-Z0-9]+$/.test(formId);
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
    <button id="feedbackOpen" aria-label="Feedback" title="Feedback" aria-haspopup="dialog">
      <svg width="20" height="20" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linejoin="round" aria-hidden="true">
        <path d="M6 4h12a3 3 0 0 1 3 3v8a3 3 0 0 1-3 3h-8l-6 4v-5a3 3 0 0 1-1-2V7a3 3 0 0 1 3-3Z M7 9h10M7 13h6"/>
      </svg><span>Feedback</span>
    </button>
    <dialog id="feedbackDialog" aria-labelledby="feedbackTitle">
      <form>
        <h2 id="feedbackTitle">Share feedback</h2>
        <p>Leave out immigration details, documents and other personal information.</p>
        <label>Category<select name="category">
          <option>General feedback</option><option>Bug report</option>
          <option>Incorrect question or answer</option><option>Feature request</option>
          <option>Speech recognition problem</option><option>Website design or usability issue</option>
        </select></label>
        <label>Description<textarea name="message" rows="4" required maxlength="2000"></textarea></label>
        ${enabled ? '<label>Email for a reply (optional)<input type="email" maxlength="254" name="email"></label>' : ''}
        <p id="feedbackNotice"></p>
        <p role="status"></p>
        <footer><button type="button">Close</button>
        <button class="primary" type="submit">${enabled ? 'Send feedback' : 'Copy draft'}</button></footer>
      </form>
    </dialog>`;
  document.body.append(dock);
  const open = dock.querySelector('#feedbackOpen');
  const dialog = dock.querySelector('dialog');
  const form = dialog.querySelector('form');
  const status = form.querySelector('[role=status]');
  const submit = form.querySelector('[type=submit]');
  const description = form.elements.message;
  let page;
  open.onclick = () => {
    page = document.querySelector('a[data-nav][aria-current]')?.dataset.nav || 'Website';
    form.querySelector('#feedbackNotice').textContent = enabled
      ? 'Formspree will process your feedback, optional email and current section (' + page + ') for private delivery.'
      : 'Private delivery is not connected yet. You can copy a draft for later. Nothing will be sent.';
    dialog.showModal();
  };
  form.querySelector('[type=button]').onclick = () => dialog.close();
  form.oninput = () => { status.textContent = ''; description.setCustomValidity(''); };
  form.onsubmit = async event => {
    event.preventDefault();
    if (submit.disabled) return;
    if (!description.value.trim()) {
      description.setCustomValidity('Describe your feedback first.');
      description.reportValidity();
      return;
    }
    const data = new FormData(form);
    data.set('section', page);
    if (!enabled) {
      try {
        await navigator.clipboard.writeText([...data].map(([k,v]) => k + ': ' + v).join('\n'));
        status.textContent = 'Draft copied. Nothing was sent.';
      } catch {
        description.select();
        status.textContent = 'Copy the selected description manually. Nothing was sent.';
      }
      return;
    }
    submit.disabled = true;
    form.querySelectorAll('input,textarea,select').forEach(field => field.disabled = true);
    status.textContent = 'Sending…';
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 15000);
    try {
      const response = await fetch('https://formspree.io/f/' + formId, {
        method: 'POST', body: data, headers: {Accept: 'application/json'},
        credentials: 'omit', redirect: 'error', referrerPolicy: 'no-referrer', signal: controller.signal
      });
      if (!response.ok || (await response.json()).ok !== true) throw Error();
      form.reset();
      status.textContent = 'Thank you. Formspree accepted your feedback.';
    } catch {
      status.textContent = 'Submission could not be confirmed. Check your connection and try again.';
    } finally {
      clearTimeout(timer);
      submit.disabled = false;
      form.querySelectorAll('input,textarea,select').forEach(field => field.disabled = false);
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
