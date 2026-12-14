// Offline interview-language coaching. Examples are illustrative, not official USCIS answers.
// Never feed learner text to speech synthesis or persist it. UI owns the temporary transcript.
import {fact} from './conversation.mjs';
import {display} from './session.mjs';

export const coaching = {
  "greeting-01": {
    "kind": "conversation",
    "examples": [
      "Good morning. I'm doing well, thank you.",
      "I'm fine, thank you.",
      "I'm a little nervous, but I'm doing okay."
    ],
    "pattern": "^(?:good morning )?(?:(?:im|i am|i feel|im doing|i am doing|doing) )?(?:fine|good|well|great|okay|ok|pretty good|very well|not bad|a little nervous|nervous|tired|a bit nervous)(?: but (?:im|i am) (?:doing )?(?:fine|okay|ok))?(?: thanks| thank you)?(?: and you)?$"
  },
  "greeting-02": {
    "kind": "conversation",
    "examples": [
      "No, I found the office easily.",
      "Yes, I had a little trouble finding parking."
    ],
    "pattern": "^(?:no|yes)(?: i (?:did|didnt|did not|had no trouble|had a little trouble|had some trouble|found the office easily|got here easily|had trouble finding parking|had a little trouble finding parking))?$"
  },
  "greeting-03": {
    "kind": "conversation",
    "examples": [
      "Yes, I'm ready.",
      "Yes, let's begin.",
      "Could you give me a moment, please?"
    ],
    "pattern": "^(?:yes(?: im ready| i am ready| lets begin)?|im ready|i am ready|sure|lets begin|of course|could you give me a moment please)$"
  },
  "oath-01": {
    "kind": "fixed",
    "examples": [
      "Yes, I do."
    ],
    "pattern": "^yes i do$",
    "note": "This is the required response for this fictional practice prompt, not a claim that an actual USCIS officer requires these exact words."
  },
  "oath-02": {
    "kind": "meaning",
    "examples": [
      "It means giving truthful and accurate answers.",
      "It means not lying."
    ],
    "pattern": "^(?:(?:it means|i should|we should) )?(?:telling the truth|tell the truth|answering honestly|answer honestly|giving truthful(?: and accurate)? answers|give truthful(?: and accurate)? answers|not lying|not to lie|being honest|be honest|yes i do)$"
  },
  "application_review-02": {
    "kind": "personal",
    "examples": [
      "No, I completed it myself.",
      "Yes, someone helped me prepare it."
    ]
  },
  "application_review-03": {
    "kind": "personal",
    "examples": [
      "Yes, to the best of my knowledge.",
      "No, I need to correct some information."
    ]
  },
  "eligibility_language-01": {
    "kind": "personal",
    "examples": [
      "No, I have not.",
      "Yes, I have. I can explain the fictional circumstances."
    ]
  },
  "eligibility_language-02": {
    "kind": "personal",
    "examples": [
      "No, I have not.",
      "Yes, I have."
    ]
  },
  "eligibility_language-03": {
    "kind": "personal",
    "examples": [
      "No, I have not.",
      "Yes, I have."
    ]
  },
  "eligibility_language-04": {
    "kind": "personal",
    "examples": [
      "No, I do not.",
      "Yes, I do."
    ]
  },
  "eligibility_language-05": {
    "kind": "meaning",
    "examples": [
      "It means following the law.",
      "It means following the rules and laws."
    ],
    "pattern": "^(?:(?:it means|we must|you must|i must|people must) )?(?:following|follow|obeying|obey|respecting|respect|abiding by|abide by) (?:the |all |our )?(?:law|laws|rules(?: and laws)?)$"
  },
  "eligibility_language-06": {
    "kind": "meaning",
    "examples": [
      "It means respecting and defending the Constitution.",
      "It means following the principles of the Constitution."
    ],
    "pattern": "^(?:it means )?(?:respecting|defending|supporting|upholding|protecting|following|respect|defend|support|uphold|protect|follow)(?: and (?:respecting|defending|supporting|upholding|protecting|following|respect|defend|support|uphold|protect|follow))? (?:the )?(?:principles of the )?(?:us )?constitution$"
  },
  "eligibility_language-07": {
    "kind": "meaning",
    "examples": [
      "A permanent resident is someone allowed to live permanently in the United States.",
      "A person with a green card can live permanently in the U.S."
    ],
    "pattern": "^(?:(?:a permanent resident|a person with a green card|someone with a green card) (?:is|can) )?(?:someone |a person )?(?:allowed to|authorized to|has permission to|live|living|can live)(?: live)? permanently in (?:the )?(?:us|united states)$"
  },
  "eligibility_language-08": {
    "kind": "meaning",
    "examples": [
      "It is a payment that has not been made by the due date.",
      "It means a payment is late."
    ],
    "pattern": "^(?:(?:it means|it is) )?(?:a )?(?:late payment|payment (?:is late|that is late|that has not been made by the due date|past its due date|that is past its due date))$"
  },
  "eligibility_language-09": {
    "kind": "meaning",
    "examples": [
      "It means a court has found someone guilty of a crime.",
      "It means being found guilty of a crime."
    ],
    "pattern": "^(?:it means )?(?:a court has found someone guilty of a crime|being found guilty(?: of a crime)?|found guilty(?: of a crime)?|a court found you guilty(?: of a crime)?)$"
  },
  "eligibility_language-10": {
    "kind": "meaning",
    "examples": [
      "It is a statement that gives a false impression.",
      "It means information that misleads someone."
    ],
    "pattern": "^(?:(?:it is|it means) )?(?:a )?(?:statement that gives a false impression|information that misleads someone|false or misleading information|information that gives a false impression)$"
  },
  "eligibility_language-11": {
    "kind": "meaning",
    "examples": [
      "It means being required to leave a country by its government."
    ],
    "pattern": "^(?:it means )?(?:being required to leave a country by its government|being ordered to leave a country|being removed from a country by the government)$"
  },
  "eligibility_language-12": {
    "kind": "conversation",
    "examples": [
      "Yes, I understand the promise.",
      "It is a promise of allegiance to the United States.",
      "Could you explain the promise, please?"
    ],
    "pattern": "^(?:yes(?: i do| i understand(?: the promise)?)?|(?:it is )?a promise of allegiance to (?:the )?(?:us|united states)|could you explain the promise please)$"
  },
  "eligibility_language-13": {
    "kind": "meaning",
    "examples": [
      "Military service that does not involve fighting.",
      "Serving in the military in a non-fighting role."
    ],
    "pattern": "^(?:it means )?(?:military service that does not involve fighting|military service without fighting|serving in the military in a non fighting role|military service without combat)$"
  },
  "eligibility_language-14": {
    "kind": "meaning",
    "examples": [
      "Civilian work that helps the country.",
      "Work for the country that is not military service."
    ],
    "pattern": "^(?:it means )?(?:civilian work that helps the country|work for the country that is not military service|non military work that helps the country|civilian work for the country)$"
  },
  "eligibility_language-15": {
    "kind": "personal",
    "examples": [
      "No, I have not.",
      "Yes, I have."
    ]
  },
  "clarification-01": {
    "kind": "open",
    "examples": [
      "Of course. I'll repeat my answer more slowly."
    ]
  },
  "clarification-02": {
    "kind": "open",
    "examples": [
      "Sure. Let me explain what I meant."
    ]
  },
  "clarification-03": {
    "kind": "conversation",
    "examples": [
      "Yes, I understood.",
      "No, could you repeat the question, please?"
    ],
    "pattern": "^(?:yes(?: i (?:did|understood|understand))?|no(?: i (?:didnt|did not|dont|do not) understand)?|no could you repeat the question please|could you repeat the question please)$"
  },
  "clarification-04": {
    "kind": "conversation",
    "examples": [
      "Yes, that's clearer. Thank you.",
      "No, could you explain it again?"
    ],
    "pattern": "^(?:yes(?: thats clearer| i understand now| thank you)?(?: thank you)?|no(?: could you explain it again)?)$"
  },
  "closing-01": {
    "kind": "open",
    "examples": [
      "No, thank you.",
      "Yes, I would like to add something about the fictional application."
    ]
  },
  "closing-02": {
    "kind": "open",
    "examples": [
      "No, thank you.",
      "Yes, what are the next steps?"
    ]
  },
  "closing-03": {
    "kind": "open",
    "examples": [
      "No, everything is correct.",
      "Yes, I would like to correct my earlier answer."
    ]
  }
};
const normalize = s => String(s).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[’']/g,'').replace(/\bu\s*\.\s*s\.?/g,'us').replace(/[^a-z0-9]+/g,' ').trim();
const yesNo = new RegExp("^(?:yes|no)(?: i (?:do|dont|do not|have|havent|have not|did|didnt|did not|am|am not))?(?: to the best of my knowledge| i completed it myself| someone helped me prepare it| i need to correct some information)?$");

// A result is bounded language feedback, not an assessment of immigration eligibility.
// 'review' means unknown or not matched: not necessarily incorrect.
export function coachAnswer(step, profile, input) {
  const text = normalize(input);
  if (step.item) return null; // Existing civics/reading/writing assessment stays separate.
  if (step.profile_field) {
    const value = profile[step.profile_field], example = display(value);
    if (step.profile_field === 'name') {
      const name = text.replace(/^(?:my (?:full )?name is|i am|im) /,'');
      const expected = normalize(example);
      const matched = name === expected || name === expected.split(' ')[0];
      return {status:matched?'matched':'review',examples:['My name is '+example+'.'],message:matched?'Good response.':'Try introducing yourself using the fictional profile. Other names are not graded as real identity facts.'};
    }
    const matched = fact(value,input,step.profile_field);
    return {status:matched?'matched':'review',examples:[example],message:matched?'Matches the fictional profile.':'Compare with the fictional profile. Different wording may be valid.'};
  }
  const rule = coaching[step.id];
  if (!rule) return {status:'review',examples:[],message:'Review this response for relevance and clarity.'};
  const {kind, examples, pattern} = rule;
  const matched = !!text && (pattern ? new RegExp(pattern).test(text) : kind==='personal' ? yesNo.test(text) : examples.some(v=>normalize(v)===text));
  const status = matched ? 'matched' : kind==='fixed' ? 'retry' : 'review';
  const message = matched ? (kind==='personal'?'Clear response format. Answer truthfully for the fictional scenario.':'Good response.') :
    kind==='fixed'?'For this simulated promise, practice saying the full phrase shown below.' :
    kind==='personal'?'Use a clear yes or no and explain if needed. Neither answer is considered favorable for eligibility.' :
    'Here are suggested responses. Your wording may also be appropriate; compare meaning and try again if needed.';
  return {status,examples:[...examples],message};
}
