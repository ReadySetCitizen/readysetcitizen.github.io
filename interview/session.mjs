// This module owns only the current exercise. It never receives the Practice deck.
const brief = new Set([
  'greeting-01','oath-01','identity-01','residence-01','employment-01',
  'travel-01','travel-02','family-01','family-05','application_review-01',
  'eligibility_language-05','clarification-03','closing-02'
]);

export function plan(bank, profile, short, items, limit) {
  const prompts = bank.prompts.filter(({id, condition}) =>
    (!short || brief.has(id)) && (!condition || profile[condition.field] === condition.equals));
  const study = (id, list, count) => list.slice(0, count).map(item => ({id, item, category:id}));
  return [
    ...prompts.filter(p => p.category !== 'closing'),
    ...study('civics', items.c, short ? 3 : limit),
    ...study('reading', items.r, 1),
    ...study('writing', items.w, short ? 1 : 3),
    ...prompts.filter(p => p.category === 'closing')
  ];
}

export function display(value) {
  if (typeof value === 'boolean') return value ? 'Yes' : 'No';
  if (!/^\d{4}-\d\d(-\d\d)?$/.test(value)) return String(value);
  const [year, month, day] = value.split('-').map(Number);
  return new Date(year, month-1, day || 1).toLocaleDateString('en-US', {
    year:'numeric', month:'long', day:day ? 'numeric' : undefined
  });
}

export function matches(value, input) {
  const clean = s => s.trim().toLowerCase().replace(/[.!?]+$/, '').replace(/,/g,'').replace(/\s+/g,' ');
  const text = clean(input);
  if (text === clean(display(value)) || text === String(value).toLowerCase()) return true;
  if (typeof value === 'number') return ['zero','one','two','three','four','five'][value] === text;
  if (/^\d{4}-\d\d-\d\d$/.test(value) && /^\d{1,2}\/\d{1,2}\/\d{4}$/.test(text)) {
    const [m,d,y] = text.split('/');
    return y+'-'+m.padStart(2,'0')+'-'+d.padStart(2,'0') === value;
  }
  return false;
}

// Commit only on Next or Skip. Retries and recognition events never change counts.
export function session(steps, limit, target) {
  const counts = {matched:0, reviewed:0, skipped:0, right:0, attempted:0, written:0, tries:0};
  let index = 0;
  const opened = new Set();
  return {
    counts,
    get step(){ return steps[index]; },
    get position(){ return index + 1; },
    advance(result, follow = false) {
      const step = steps[index++];
      if (result === 'skip') counts.skipped++;
      else if (step.id === 'civics') {
        counts.attempted++;
        if (result) counts.right++;
      } else if (step.id === 'writing') {
        counts.tries++;
        if (result) counts.written++;
      } else if (step.id === 'reading') counts.read = result;
      else if (step.profile_field) {
        counts.reviewed++;
        if (result) counts.matched++;
      }
      if (follow) opened.add(step.id);
      while (steps[index]?.parent && !opened.has(steps[index].parent)) index++;
      if (counts.right >= target || counts.attempted-counts.right > limit-target)
        while (steps[index]?.id === 'civics') index++;
      if (counts.written)
        while (steps[index]?.id === 'writing') index++;
    }
  };
}
