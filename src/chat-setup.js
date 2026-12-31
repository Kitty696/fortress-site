// The guided chat on every page: its questions, look and where enquiries go. How the chat works is in lead-chat.js.
// build.py fills in __DATA__: the answers (from FAQ_GROUPS in content.py), the lending types and the business details.
// Enquiries go the same way as the form on the contact page, so they reach the same inbox and CRM.
(function () {
  var D = __DATA__;
  if (!window.LeadChat) return;
  LeadChat({
    name: 'Fortress Finances', phone: D.phone, email: D.email, privacy: D.privacy, button: 'Chat with us',
    colours: { ink: '#0E1A35', paper: '#FAF7EE', tint: '#EFE8D8', main: '#0E1A35', on: '#F5F1E8', focus: '#7B5D16', r: '14px', font: 'Inter,system-ui,sans-serif' },
    avoid: ['.floatbar.is-on'],
    hello: 'Hello. I can answer common questions about working with us, or ask a few quick ones and pass your enquiry to a broker.\nWhat I say here is general information, not credit advice.',
    start: 'Start an enquiry',
    topics: D.topics,
    steps: [
      { key: 'type', label: 'Finance for', ask: 'What would you like finance for?', options: D.types.concat(['Something else']) },
      { key: 'stage', label: 'Stage', ask: function (p) { return p.type === 'Refinancing and restructure' ? 'What has prompted the review?' : 'Where are you up to?'; },
        options: function (p) { return p.type === 'Refinancing and restructure' ? ['I want to compare my rate', 'My fixed or interest-only term is ending', 'I want to release equity', 'I want to change the structure'] : ['Just exploring', 'I would like to know what I could borrow', 'I have found what I want to buy', 'I have signed a contract']; } },
      { key: 'amount', label: 'Amount', ask: 'Roughly how much would you like to borrow, or have you borrowed already?', options: ['Under $500,000', '$500,000 to $1 million', '$1 million to $2 million', '$2 million to $5 million', 'Over $5 million', 'Not sure yet'] },
      { key: 'when', label: 'Timing', ask: 'When would you like this in place?', options: ['As soon as possible', 'In the next three months', 'Later than that', 'No set date'] }
    ],
    detailsAsk: 'Thank you. Who should the broker ask for, and how can we reach you?',
    needEmail: true, noteLabel: 'Anything else the broker should know? (optional)',
    consent: 'I agree to be contacted about this enquiry and have read the collection notice below.',
    notice: D.notice + ' Please leave out ID, tax file and account numbers.',
    thanks: 'Your enquiry has been sent. We reply within one business day.\nIf you would rather pick a time now, you can book a 30-minute consultation.',
    thanksLinks: [{ t: 'Book a time', href: D.book }],
    unsure: 'I only have set answers, and none of them covers that. Start an enquiry and I will add your question to it so a broker can answer, or call us.',
    foot: [{ t: 'Call ' + D.phone, href: 'tel:' + D.tel }, { t: 'Book a time', href: D.book }],
    deliver: function (e) {
      var live = /(^|\.)fortressfinances\.com$/.test(location.hostname), type = e.picks.type;
      // The CRM reads these names, and "consent" has to come after "message".
      return fetch(D.action, { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify({
        access_key: D.key, from_name: 'Fortress Finances website', subject: (live ? '' : '[TEST] ') + 'Website enquiry: ' + type,
        name: e.name, phone: e.phone, email: e.email, lending_type: type, approximate_amount: e.picks.amount,
        message: 'From the website chat.\n' + e.summary, consent: 'Agreed'
      }) }).then(function (r) { return r.json().then(function (o) { if (!r.ok || !o.success) throw new Error('not accepted'); }); });
    }
  });
})();
