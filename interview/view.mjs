import {coachAnswer, coaching} from './coaching.mjs';
import {conversationPlan, opensBranch, request} from './conversation.mjs';
import {display, session} from './session.mjs';

const title = key => key[0].toUpperCase()+key.slice(1).replaceAll('_',' ');
const sections = {oath:'Practice oath', eligibility_language:'Understanding English', application_review:'Application changes'};
const privacy = 'Use fictional details only. Your answers stay in this tab until you leave. If you use the microphone, your browser may send audio to its speech service. You can always type.';

export function mount(root, bank, app) {
  const get = id => root.querySelector('#iv'+id);
  const status = message => { get('Status').textContent = message; };
  let run, profile, result, alternate, total, short;
  let slowerTurns, notes, model = '', previousText = '';
  // Clone Practice presentation only; never copy IDs or event handlers.
  function practiceButton(id, target) {
    const button = document.getElementById(id).cloneNode(true);
    button.id = 'iv'+target;
    button.querySelectorAll('[id]').forEach(node => node.removeAttribute('id'));
    button.disabled = false;
    button.classList.remove('recording');
    if (target === 'Listen') button.querySelector('.button-label').textContent = 'Listen to question';
    if (target === 'Slow') button.querySelector('.button-label').textContent = 'Slow playback';
    if (target === 'Finish') button.querySelector('.button-label').textContent = 'Finish speaking';
    return button.outerHTML;
  }
  function micButtons(busy = false) {
    if (!get('Mic')) return;
    get('Mic').disabled = busy || !get('Review').hidden;
    get('Mic').classList.toggle('recording', busy);
    get('Mic').querySelector('.button-label').textContent = busy ? 'Recording…' : 'Speak your answer';
    get('Finish').disabled = !busy;
    get('Cancel').disabled = !busy;
    for (const id of ['Listen','Slow','Rephrase','Confirm','Skip']) get(id).disabled = busy;
    get('Answer').readOnly = busy || !get('Review').hidden;
  }
  let recording, inputTrack, player, token = 0, timer, quiet;

  function stop() {
    token++;
    clearTimeout(timer);
    clearTimeout(quiet);
    const previous = recording;
    recording = null;
    inputTrack?.stop();
    inputTrack = null;
    if (previous) {
      try { previous.abort(); } catch {}
    }
    player?.pause();
    player = null;
    app.stopPlayback();
    if (get('Mic')) {
      micButtons();
    }
    if (get('Status')) status('');
  }

  function listen(slow, response = false) {
    if (recording) return;
    stop();
    const active = token;
    const step = run.step;
    const {rate,voice,choice,pack,bundledSrc} = app.speech();
    const speed = rate*(slow ? .78 : slowerTurns ? .88 : 1);
    const message = response ? model : step.item?.q || get('Prompt').textContent;
    const failed = () => {
      if (token === active) status('Audio unavailable. Try Listen again, read the visible text or skip this question.');
    };
    let speaking = false;
    function speak() {
      if (token !== active || speaking) return;
      speaking = true;
      if (!voice || !window.SpeechSynthesisUtterance) return failed();
      const u = new SpeechSynthesisUtterance(message);
      u.voice = voice;
      u.lang = voice.lang;
      u.rate = speed;
      u.onerror = failed;
      u.onend = () => { if (token === active) status(''); };
      status('Playing · '+voice.name);
      try { speechSynthesis.speak(u); } catch { failed(); }
    }
    if (response) return speak();
    if (choice.startsWith('browser:') || (!step.item && !pack)) return speak();
    const src = step.item ? bundledSrc(step.item.id)
      : 'interview/'+pack.toLowerCase()+'/'+step.id+(alternate ? '-alt' : '')+'.mp3';
    player = new Audio(src);
    player.playbackRate = speed;
    player.onerror = () => { if (token === active) speak(); };
    player.onended = () => { if (token === active) status(''); };
    status('Playing · '+(pack || 'recording'));
    player.play().catch(speak);
  }

  async function microphone() {
    if (recording) return;
    stop();
    const active = token;
    previousText = get('Answer').value;
    let rec, finishing = false, started = false;
    const done = message => {
      if (active !== token) return;
      stop();
      status(message || 'Review the text before confirming.');
      get('Answer').focus();
    };
    function finish() {
      if (active !== token || finishing) return;
      if (!started) return done('Microphone request canceled.');
      finishing = true;
      get('Finish').disabled = true;
      clearTimeout(timer);
      clearTimeout(quiet);
      status('Finishing transcription…');
      timer = setTimeout(() => done('Check the text. The browser did not finish transcribing.'), 4000);
      try { rec.stop(); } catch { done('Review the text or try again.'); }
    }
    try {
      rec = recording = new app.Recognition();
      rec.lang = 'en-US';
      rec.continuous = true;
      rec.interimResults = true;
      rec.maxAlternatives = 1;
      let heard = '';
      rec.onstart = () => {
        if (active !== token || finishing) return;
        status('Listening…');
        micButtons(true);
      };
      rec.onspeechstart = () => {
        if (active === token && !finishing) clearTimeout(quiet);
      };
      rec.onresult = event => {
        if (active !== token) return;
        // Each update contains all final segments and the current interim hypothesis.
        const text = Array.from(event.results, r => r[0]?.transcript.trim()).filter(Boolean).join(' ');
        if (!text) return;
        heard = text;
        get('Answer').value = text;
        if (!finishing) {
          clearTimeout(quiet);
          quiet = setTimeout(finish, app.pause());
        }
      };
      rec.onend = () => done(heard ? '' : 'No speech detected. Try again or type below.');
      rec.onerror = e => done(({
        'not-allowed':'Allow microphone access or type below.',
        'network':'Speech recognition could not connect. Check the text or type below.',
        'audio-capture':'Check your microphone in Practice or type below.'
      })[e.error] || 'Speech interrupted. Review the text or try again.');
      status('Starting microphone…');
      micButtons(true);
      get('Finish').onclick = finish;
      const track = await app.captureInput();
      if (active !== token) { track?.stop(); return; }
      inputTrack = track;
      track?.addEventListener('ended', () => done('Microphone disconnected. Check your answer.'));
      started = true;
      timer = setTimeout(finish, 60000);
      if (track) rec.start(track);
      else rec.start();
    } catch (e) {
      done(e.name === 'NotAllowedError' ? 'Allow microphone access or type below.' :
        'Check the microphone selected in Practice or type below.');
    }
  }

  function setup() {
    stop();
    run = profile = result = notes = null;
    root.innerHTML = `
      <div class="iv-kicker">Speaking practice · ${app.year} civics</div>
      <h2>Interview practice</h2>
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
        <p class="iv-note">Questions and model answers play automatically using your Practice voice and speed. The microphone only starts when you ask.</p>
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
      slowerTurns = 0;
      notes = new Set();
      const steps = conversationPlan(bank,profile,short,app.items(),app.limit,'realistic');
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
    if (value === false && run.step.profile_field)
      notes.add(title(run.step.profile_field)+' · '+display(profile[run.step.profile_field]));
    if (value === false && run.step.item)
      notes.add(run.step.id === 'writing' ? run.step.item.q : run.step.item.q+' '+app.answerSpeech(run.step.item));
    const words = value === 'skip' ? 0 : get('Answer').value.trim().split(/\s+/).length;
    run.advance(value, opensBranch(run.step,profile,value === true,words));
    if (slowerTurns) slowerTurns--;
    if (run.step) show();
    else summary();
  }

  function show() {
    const step = run.step;
    const writing = step.id === 'writing', reading = step.id === 'reading';
    alternate = !!step.alternate;
    model = '';
    if (step.id === 'oath-01') alternate = false;
    result = null;
    root.innerHTML = `
      <div class="iv-row iv-top">
        <span class="iv-kicker">Interview practice · ${step.parent ? 'Follow-up · ' : ''}${sections[step.category] || title(step.category)} · Step ${run.position} of up to ${total}</span>
        <button id="ivExit">Exit interview</button>
      </div>
      <progress aria-label="Interview progress" value="${run.position}" max="${total}"></progress>
      <details id="ivFacts"><summary></summary><div class="iv-fields"></div></details>
      <div class="question-stage"><p tabindex="-1" id="ivPrompt"></p></div>
      <div class="audio-controls">
        <div class="control-caption"><span class="step-number">1</span> LISTEN <span class="caption-detail">Audio playback</span></div>
        ${practiceButton('listen','Listen')}${practiceButton('slow','Slow')}
        <div class="iv-row"><button id="ivRephrase">Rephrase</button><button id="ivStop">Stop</button></div>
      </div>
      <details id="ivHelp"><summary>Hint</summary><div id="ivHint"></div></details>
      <div class="iv-voice" id="ivVoice">
        <div class="control-caption voice-caption"><span class="step-number">2</span> ANSWER <span class="caption-detail">Microphone input</span></div>
        <div class="row voice-actions">${practiceButton('micStart','Mic')}${practiceButton('micStop','Finish')}${practiceButton('micCancel','Cancel')}</div>
      </div>
      <p id="ivTips" class="iv-note">You can also say or type “Please repeat”, “Slower” or “What do you mean?”</p>
      <div id="ivStatus" role="status"></div>
      <div id="ivClarify" role="status"></div>
      <label for="ivAnswer">${reading ? 'Read aloud, then type what you read or use the microphone' : 'Your answer'}</label>
      <textarea id="ivAnswer" rows="2" autocomplete="off" spellcheck="false" maxlength="1500" aria-describedby="ivNotice"></textarea>
      <div class="iv-row" id="ivActions">
        <button class="primary" id="ivConfirm">Check answer</button>
        <button id="ivSkip">Skip</button>
      </div>
      <div id="ivReview" hidden>
        <div id="ivFeedback" tabindex="-1" role="status"></div><button id="ivModel">Listen to model answer</button>
        <div id="ivRating" hidden><label for="ivRead">How did reading feel?</label>
          <select id="ivRead"><option>Still practicing</option><option>Comfortable</option></select></div>
        <div class="iv-row"><button class="primary" id="ivNext">Next question →</button><button id="ivRetry">Edit or retry</button><button id="ivReviewSkip">Skip</button></div>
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
    prompt.textContent = writing ? 'Listen and write the sentence.' : step.item?.q || (alternate ? step.rephrase : step.prompt);
    get('Tips').hidden = !!step.item;
    get('Help').hidden = true;
    get('Rephrase').textContent = alternate ? 'Original wording' : 'Rephrase';
    get('Hint').textContent = step.coach || (writing ? 'Listen and write what you hear. You can skip if audio is unavailable.' :
      reading ? 'Read at a comfortable pace. Assess yourself after confirming.' :
      'Use the civics answers for your own test and confirmed location, even if the fictional applicant lives elsewhere.');
    get('Exit').onclick = exit;
    get('Listen').onclick = () => listen(false);
    get('Slow').onclick = () => {
      slowerTurns = 3;
      listen(true);
    };
    get('Stop').onclick = stop;
    get('Rephrase').hidden = !step.rephrase || step.id === 'oath-01';
    get('Rephrase').onclick = () => {
      stop();
      if (step.id === 'oath-01' || !step.rephrase) return listen(false);
      alternate = !alternate;
      prompt.textContent = alternate ? step.rephrase : step.prompt;
      get('Rephrase').textContent = alternate ? 'Original wording' : 'Rephrase';
      prompt.focus();
      listen(false);
    };
    get('Voice').hidden = !app.Recognition || writing;
    get('Mic').onclick = microphone;
    get('Cancel').onclick = () => { stop(); get('Answer').value = previousText; get('Answer').focus(); };
    get('Model').onclick = () => listen(false,true);
    micButtons();
    get('Answer').oninput = () => { if (recording) stop(); };
    get('Skip').onclick = get('ReviewSkip').onclick = () => advance('skip');
    get('Confirm').onclick = confirm;
    get('Next').onclick = () => advance(reading ? get('Read').value : result);
    get('Retry').onclick = () => {
      stop();
      get('Review').hidden = true;
      get('Actions').hidden = false;
      get('Answer').readOnly = false;
      micButtons();
      get('Answer').focus();
    };
    prompt.focus();
    if (!document.hidden) listen(false);
  }

  function confirm() {
    if (recording) return;
    stop();
    const step = run.step;
    const input = get('Answer').value.trim();
    if (!input) {
      status('Enter an answer or choose Skip.');
      get('Answer').focus();
      return;
    }
    const intent = !step.item && request(input);
    if (intent) {
      get('Answer').value = '';
      if (intent === 'rephrase') {
        get('Rephrase').click();
      }
      if (intent === 'slow') slowerTurns = 3;
      if (intent !== 'rephrase') listen(intent === 'slow');
      get('Answer').focus();
      return;
    }
    get('Clarify').textContent = '';
    const coach = coachAnswer(step,profile,input);
    let message = coach?.message || '';
    model = coach?.examples.join(' Or: ') || '';
    result = coach ? coach.status === 'matched' : null;
    if (coach) {
      message += ' Suggested response'+(coach.examples.length > 1 ? 's' : '')+': '+model;
      if (coaching[step.id]?.note) message += ' '+coaching[step.id].note;
    } else if (step.id === 'civics') {
      result = app.civGrade(step.item,input);
      model = app.answerSpeech(step.item);
      message = (result ? 'Correct. ' : 'Review this answer. ')+app.answerSpeech(step.item);
    } else if (step.id === 'writing') {
      result = app.normalize(step.item.q) === app.normalize(input);
      model = step.item.q;
      message = (result ? 'Sentence matched. ' : 'Compare your sentence. ')+step.item.q;
    } else if (step.id === 'reading') {
      model = step.item.q;
      message = 'Compare your reading with the sentence above. Speech recognition can miss words.';
      get('Rating').hidden = false;
    }
    get('Answer').readOnly = true;
    get('Actions').hidden = true;
    get('Review').hidden = false;
    get('Feedback').textContent = message;
    get('Feedback').focus();
    get('Next').disabled = coach?.status === 'retry';
    get('Model').hidden = !model;
    if (model && !document.hidden) listen(false,true);
  }

  function summary() {
    const c = run.counts;
    root.innerHTML = `
      <h2 tabindex="-1" id="ivSummary">Interview practice complete</h2>
      <div class="iv-card">
        <p><strong>Fictional facts</strong> · ${c.matched} matches from ${c.reviewed} reviewed. Other wording may also be valid.</p>
        <p><strong>Conversation</strong> · Compare suggested responses and practice asking for a question to be repeated when needed.</p>
        <p><strong>${app.year} civics${short ? ' sample' : ''}</strong> · ${c.right} correct from ${c.attempted} answered</p>
        <p><strong>Reading</strong> · ${c.read || 'Skipped'}</p>
        <p><strong>Writing</strong> · ${c.written} matched from ${c.tries} attempted</p>
      </div>
      <p>${c.skipped} skipped across all sections. This exercise does not predict a USCIS decision. No answers were saved to your progress.</p>
      <button class="primary" id="ivExit">New interview</button>`;
    get('Exit').onclick = exit;
    if (notes.size) {
      const review = document.createElement('details');
      const heading = document.createElement('summary');
      heading.textContent = 'Review facts and practice items ('+notes.size+')';
      review.append(heading);
      for (const note of notes) {
        const line = document.createElement('p');
        line.textContent = note;
        review.append(line);
      }
      get('Exit').before(review);
    }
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
    run = profile = notes = null;
  }};
}
