import {display, matches, plan, session} from './session.mjs';

const title = key => key[0].toUpperCase()+key.slice(1).replaceAll('_',' ');
const sections = {oath:'Practice oath', eligibility_language:'Understanding English', application_review:'Application changes'};
const privacy = 'Use fictional details only. Your answers stay in this tab until you leave. If you use the microphone, your browser may send audio to its speech service. You can always type.';

export function mount(root, bank, app) {
  const get = id => root.querySelector('#iv'+id);
  const status = message => { get('Status').textContent = message; };
  let run, profile, result, alternate, total, short;
  let recording, player, token = 0, timer;

  function stop() {
    token++;
    clearTimeout(timer);
    const previous = recording;
    recording = null;
    previous?.abort();
    player?.pause();
    player = null;
    app.stopPlayback();
    if (get('Mic')) get('Mic').textContent = 'Use microphone';
    if (get('Status')) status('');
  }

  function listen(slow) {
    stop();
    const active = token;
    const step = run.step;
    const {rate,voice,choice,pack,bundledSrc} = app.speech();
    const speed = rate*(slow ? .78 : 1);
    const message = step.item?.q || get('Prompt').textContent;
    const failed = () => {
      if (token === active) status('Audio unavailable. Read the text or open the hint.');
    };
    function speak() {
      if (token !== active) return;
      if (!voice || !window.SpeechSynthesisUtterance) return failed();
      const u = new SpeechSynthesisUtterance(message);
      u.voice = voice;
      u.lang = voice.lang;
      u.rate = speed;
      u.onerror = failed;
      u.onend = () => { if (token === active) status(''); };
      status('Playing · '+voice.name);
      speechSynthesis.speak(u);
    }
    if (choice.startsWith('browser:') || (!step.item && !pack)) return speak();
    const src = step.item ? bundledSrc(step.item.id)
      : 'interview/'+pack.toLowerCase()+'/'+step.id+(alternate ? '-alt' : '')+'.mp3';
    player = new Audio(src);
    player.playbackRate = speed;
    player.onended = () => { if (token === active) status(''); };
    status('Playing · '+(pack || 'recording'));
    player.play().catch(speak);
  }

  function microphone() {
    const cancel = !!recording;
    stop();
    if (cancel) return;
    const active = token;
    const unavailable = () => {
      if (active !== token) return;
      stop();
      status('Could not hear an answer. Check microphone permission or type below.');
    };
    try {
      const rec = recording = new app.Recognition();
      rec.lang = 'en-US';
      rec.onresult = event => {
        if (active !== token) return;
        const text = event.results[event.resultIndex ?? 0]?.[0]?.transcript;
        if (!text) return unavailable();
        stop();
        get('Answer').value = text;
        status('Check what you said. Edit the text before confirming.');
        get('Answer').focus();
      };
      rec.onend = rec.onerror = unavailable;
      status('Listening…');
      get('Mic').textContent = 'Cancel microphone';
      timer = setTimeout(unavailable,30000);
      rec.start();
    } catch { unavailable(); }
  }

  function setup() {
    stop();
    run = profile = result = null;
    root.innerHTML = `
      <div class="iv-kicker">Speaking practice · ${app.year} civics</div>
      <h2>Guided interview</h2>
      <p>Play the part of a fictional applicant. Practice answering questions, asking for clarification and taking the civics and English exercises.</p>
      <div class="iv-card">
        <div class="iv-fields">
          <div><label for="ivProfile">Fictional applicant</label><select id="ivProfile"></select></div>
          <div><label for="ivLength">Interview length</label><select id="ivLength">
            <option value="short">Short · 3 civics questions</option>
            <option value="full">Full · up to ${app.limit} civics questions</option>
          </select></div>
        </div>
        <p id="ivBio" aria-live="polite"></p>
        <button class="primary" id="ivStart">Start interview →</button>
      </div>
      <p class="iv-note">Independent practice with illustrative wording. This exercise cannot determine eligibility or predict a USCIS decision.</p>
      <p class="iv-note">${privacy}</p>`;
    for (const p of bank.profiles) get('Profile').add(new Option(p.name,p.id));
    get('Profile').onchange = () => {
      profile = bank.profiles[get('Profile').selectedIndex];
      get('Bio').textContent = [profile.city_state,profile.occupation,profile.marital_status].join(' · ');
    };
    get('Profile').onchange();
    get('Start').onclick = () => {
      short = get('Length').value === 'short';
      const steps = plan(bank,profile,short,app.items(),app.limit);
      total = steps.length;
      run = session(steps,app.limit,app.target);
      show();
    };
  }

  function exit() {
    setup();
    get('Start').focus();
  }

  function advance(value) {
    stop();
    run.advance(value);
    if (run.step) show();
    else summary();
  }

  function show() {
    const step = run.step;
    const writing = step.id === 'writing', reading = step.id === 'reading';
    alternate = false;
    result = null;
    root.innerHTML = `
      <div class="iv-row iv-top">
        <span class="iv-kicker">${sections[step.category] || title(step.category)} · Step ${run.position} of up to ${total}</span>
        <button id="ivExit">Exit interview</button>
      </div>
      <progress aria-label="Interview progress" value="${run.position}" max="${total}"></progress>
      <details id="ivFacts"><summary></summary><div class="iv-fields"></div></details>
      <div class="iv-card">
        <h2 tabindex="-1" id="ivPrompt"></h2>
        <div class="iv-row">
          <button id="ivListen">▶ Listen</button><button id="ivSlow">Slower</button>
          <button id="ivRephrase">Rephrase</button><button id="ivStop">Stop</button>
        </div>
        <details><summary>Hint</summary><div id="ivHint"></div></details>
      </div>
      <div id="ivStatus" role="status"></div>
      <label for="ivAnswer">${reading ? 'Read aloud, then type what you read or use the microphone' : 'Your answer'}</label>
      <textarea id="ivAnswer" rows="2" autocomplete="off" spellcheck="false" maxlength="1500" aria-describedby="ivNotice"></textarea>
      <div class="iv-row" id="ivActions">
        <button class="primary" id="ivConfirm">Confirm answer</button>
        <button id="ivMic">Use microphone</button><button id="ivSkip">Skip</button>
      </div>
      <div id="ivReview" hidden>
        <p id="ivFeedback" tabindex="-1"></p>
        <div id="ivRating" hidden><label for="ivRead">How did reading feel?</label>
          <select id="ivRead"><option>Still practicing</option><option>Comfortable</option></select></div>
        <div class="iv-row"><button class="primary" id="ivNext">Next →</button><button id="ivRetry">Edit or retry</button></div>
      </div>
      <p id="ivNotice" class="iv-note">${privacy} Leaving clears this interview.</p>`;
    const facts = get('Facts');
    facts.querySelector('summary').textContent = 'Fictional profile · '+profile.name;
    for (const [key,value] of Object.entries(profile)) {
      if (key === 'id') continue;
      const line = document.createElement('div');
      line.textContent = title(key)+' · '+display(value);
      if (key === step.profile_field) line.style.fontWeight = '700';
      facts.lastElementChild.append(line);
    }
    const prompt = get('Prompt');
    prompt.dataset.id = step.id;
    prompt.textContent = writing ? 'Listen and write the sentence.' : step.item?.q || step.prompt;
    get('Hint').textContent = step.coach || (writing ? 'Read the sentence if audio is unavailable. '+step.item.q :
      reading ? 'Read at a comfortable pace. Assess yourself after confirming.' :
      'Use the civics answers for your own test and confirmed location, even if the fictional applicant lives elsewhere.');
    get('Exit').onclick = exit;
    get('Listen').onclick = () => { listen(false); get('Listen').textContent = '▶ Repeat'; };
    get('Slow').onclick = () => listen(true);
    get('Stop').onclick = stop;
    get('Rephrase').hidden = !step.rephrase;
    get('Rephrase').onclick = () => {
      stop();
      alternate = !alternate;
      prompt.textContent = alternate ? step.rephrase : step.prompt;
      get('Rephrase').textContent = alternate ? 'Original wording' : 'Rephrase';
      prompt.focus();
    };
    get('Mic').hidden = !app.Recognition || writing;
    get('Mic').onclick = microphone;
    get('Answer').oninput = () => { if (recording) stop(); };
    get('Skip').onclick = () => advance('skip');
    get('Confirm').onclick = confirm;
    get('Next').onclick = () => advance(reading ? get('Read').value : result);
    get('Retry').onclick = () => {
      stop();
      get('Review').hidden = true;
      get('Actions').hidden = false;
      get('Answer').readOnly = false;
      get('Answer').focus();
    };
    prompt.focus();
  }

  function confirm() {
    stop();
    const step = run.step;
    const input = get('Answer').value.trim();
    if (!input) {
      status('Enter an answer or choose Skip.');
      get('Answer').focus();
      return;
    }
    let message = step.coach;
    if (step.profile_field) {
      const value = profile[step.profile_field];
      result = matches(value,input);
      message = (result ? 'Matches the profile. ' : 'Check your wording against the fictional fact. ')+display(value);
    } else if (step.id === 'civics') {
      result = app.civGrade(step.item,input);
      message = (result ? 'Correct. ' : 'Review this answer. ')+app.answerSpeech(step.item);
    } else if (step.id === 'writing') {
      result = app.normalize(step.item.q) === app.normalize(input);
      message = (result ? 'Sentence matched. ' : 'Compare your sentence. ')+step.item.q;
    } else if (step.id === 'reading') {
      message = 'Compare your reading with the sentence above. Speech recognition can miss words.';
      get('Rating').hidden = false;
    }
    get('Answer').readOnly = true;
    get('Actions').hidden = true;
    get('Review').hidden = false;
    get('Feedback').textContent = message;
    get('Feedback').focus();
  }

  function summary() {
    const c = run.counts;
    root.innerHTML = `
      <h2 tabindex="-1" id="ivSummary">Interview practice complete</h2>
      <div class="iv-card">
        <p><strong>Fictional facts</strong> · ${c.matched} exact matches from ${c.reviewed} reviewed. Other wording may also be valid.</p>
        <p><strong>Conversation</strong> · Self-review only. Practice asking for a question to be repeated when needed.</p>
        <p><strong>${app.year} civics${short ? ' sample' : ''}</strong> · ${c.right} correct from ${c.attempted} answered</p>
        <p><strong>Reading</strong> · ${c.read || 'Skipped'}</p>
        <p><strong>Writing</strong> · ${c.written} matched from ${c.tries} attempted</p>
      </div>
      <p>${c.skipped} skipped across all sections. This exercise does not predict a USCIS decision. No answers were saved to your progress.</p>
      <button class="primary" id="ivExit">New interview</button>`;
    get('Exit').onclick = exit;
    get('Summary').focus();
    run = null;
  }

  setup();
  const pause = () => { if (document.hidden) stop(); };
  const feedback = document.querySelector('#feedbackOpen');
  feedback?.addEventListener('click',stop);
  document.addEventListener('visibilitychange',pause);
  return {destroy(){
    stop();
    feedback?.removeEventListener('click',stop);
    document.removeEventListener('visibilitychange',pause);
    run = profile = null;
  }};
}
