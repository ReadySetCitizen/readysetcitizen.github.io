import {matches, plan} from './session.mjs';

export const modes = {
  guided: ['Guided', 'Get hints and feedback after each answer.'],
  realistic: ['Realistic', 'Answer follow-up questions with fewer interruptions. Review feedback at the end.'],
  challenging: ['Challenging', 'Try different wording and extra follow-ups. Review feedback at the end.'],
  application: ['N-400 practice', 'Practice a fictional application review without a civics or literacy test.'],
  english: ['English conversation', 'Practice greetings, everyday questions and explaining words in English.']
};

// A child needs both an applicable fictional scenario and a confirmed parent answer.
const branches = {
  'eligibility_language-05': ['clarification-02'],
  'identity-07': ['identity-08'],
  'residence-04': ['residence-05'],
  'employment-05': ['employment-06','employment-07'],
  'travel-01': ['travel-02','travel-03','travel-04','travel-05','travel-07','travel-06'],
  'travel-06': ['travel-08'],
  'family-01': ['family-05','family-06'],
  'family-02': ['family-03','family-07']
};
const children = new Set(Object.values(branches).flat());
const brief = new Set([
  'greeting-01','oath-01','identity-01','identity-07','residence-01','residence-04',
  'employment-01','travel-01','family-01','family-02','application_review-01',
  'eligibility_language-05','clarification-03','closing-02'
]);
const english = new Set([
  'greeting-01','greeting-02','greeting-03','residence-01','residence-02',
  'employment-01','employment-02','employment-04','travel-01','travel-02','travel-05',
  'eligibility_language-05','eligibility_language-06','eligibility_language-07',
  'eligibility_language-08','eligibility_language-10','clarification-02','clarification-03','closing-02'
]);

export function conversationPlan(bank, profile, short, items, limit, mode) {
  if (mode === 'guided') return plan(bank,profile,short,items,limit);
  const available = plan(bank,profile,false,items,limit);
  const choice = new Map(available.map(p=>[p.id,p]));
  const steps = [];
  function append(p, parent) {
    if (!p || (mode === 'english' && !english.has(p.id))) return;
    steps.push({...p, parent, alternate:mode === 'challenging' && steps.length%2 === 0 && !!p.rephrase});
    const follow = branches[p.id] || [];
    for (const id of short && mode !== 'challenging' ? follow.slice(0,1) : follow) {
      append(choice.get(id), p.id);
    }
  }
  for (const p of available) {
    if (p.item || children.has(p.id) || p.category === 'closing') continue;
    if (short && !brief.has(p.id) && !(mode === 'english' && p.id === 'employment-04')) continue;
    if (p.category === 'clarification' && p.id !== 'clarification-03') continue;
    if (p.id === 'residence-03' && profile.moved_since_filing) continue;
    append(p);
  }
  if (mode === 'realistic' || mode === 'challenging') {
    steps.push(...plan(bank,profile,short,items,limit).filter(p=>p.item));
  }
  append(choice.get('closing-02'));
  return steps;
}

const clean = text => text.trim().toLowerCase().replace(/[’']/g,'').replace(/[.,!?]/g,'').replace(/\s+/g,' ');

export function request(text) {
  const s = clean(text).replace(/^(sorry |excuse me )/,'').replace(/^(can|could|would) you /,'')
    .replace(/^please /,'').replace(/ please$/,'');
  if (/^(slow down|(?:a little )?slower|(?:speak )?more slowly|(?:repeat|say)(?: that| it| the question)?(?: again)? (?:more )?slowly)$/.test(s)) return 'slow';
  if (/^(one more time|i missed that(?: last part)?|repeat|repeat (that|it|the question)|say (that|it) again|i (didnt|did not) hear you|pardon|pardon me)$/.test(s)) return 'repeat';
  if (/^(use simpler words|explain that|rephrase( that| it| the question)?|say (that|it) (another way|differently)|what do you mean|i (dont|do not) understand)$/.test(s)) return 'rephrase';
  return null;
}

const prefixes = {
  name: /^(my (full )?name is|i am|im) /,
  city_state: /^i live in /,
  marital_status: /^(i am|im) /,
  birth_country: /^i was born in /,
  birth_date: /^i was born on /,
  last_trip_country: /^(i went to|i visited) /,
  organization: /^(i work at|i study at) /,
  resident_since: /^since /, moved_in: /^since /, work_since: /^since /
};

// Match bounded forms only. Never interpret a prefix like "yes, but no".
export function fact(value, text, field) {
  if (matches(value,text)) return true;
  const s = clean(text);
  if (typeof value === 'boolean') {
    return value ? /^(yes )?i (have|did|do|am|would)$/.test(s)
      : /^(no )?i (havent|have not|didnt|did not|dont|do not|am not|wouldnt|would not)$/.test(s);
  }
  if (typeof value !== 'string') return false;
  const prefix = prefixes[field];
  if (!prefix) return false;
  const rest = s.replace(prefix,'');
  return rest !== s && matches(value,rest);
}

export function opensBranch(step, profile, matched, wordCount) {
  if (step.id === 'eligibility_language-05') return wordCount > 0 && wordCount < 4;
  if (!matched || !branches[step.id]) return false;
  const value = profile[step.profile_field];
  return value === true || value === 'Married';
}
