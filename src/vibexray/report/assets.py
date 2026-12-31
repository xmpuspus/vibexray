"""Inline CSS and JS for report.html. The report loads nothing from the network."""

# The paper and ink stay neutral. Green marks actions and brick marks high priority.
CSS = """
:root{--paper:#FBF9F3;--ink:#252921;--accent:#235842;--red:#943525;--focus:#276647;
--muted:#555D51;--line:#D4D8CA;--panel:#EEEFE6;--serif:Georgia,"Times New Roman",serif}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-padding-block:12px}
body{margin:0;background:var(--paper);color:var(--ink);
font:17px/1.55 "Helvetica Neue",Helvetica,Arial,sans-serif;overflow-wrap:anywhere}
.wrap{max-width:1080px;margin:0 auto;padding:0 32px}
a{color:var(--accent);text-underline-offset:.16em;display:inline-flex;
align-items:center;min-height:44px;min-width:44px;max-width:100%}
a:hover,summary:hover{color:#143E2F;text-decoration:underline;text-decoration-thickness:2px}
a:active,summary:active{background:var(--panel)}
summary{min-height:44px}
.skip{position:absolute;left:10px;top:0;transform:translateY(-120%);
padding:8px 16px;background:var(--paper);z-index:2}
.skip:focus{transform:translateY(6px)}
.back{font-size:15px;margin-top:8px}
.sec:focus{outline:0}
.sec:focus-visible h2{outline:3px solid var(--focus);outline-offset:3px}
code,pre{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:14px}
code{overflow-wrap:anywhere;word-break:break-word}
pre{margin:8px 0 4px;padding:12px 14px;background:var(--panel);
border-radius:2px;overflow-x:auto;white-space:pre;max-width:100%;line-height:1.45}
pre code{overflow-wrap:normal;word-break:normal}
.hero{padding:36px 0 0}
h1{font:normal 44px/1.13 var(--serif);color:var(--ink);margin:0 0 14px;letter-spacing:-.01em;
overflow-wrap:anywhere}
h1 small{display:block;margin-top:8px;font:16px/1.4 ui-monospace,Menlo,monospace;
letter-spacing:0;color:var(--muted)}
.lede{font-size:18px;margin:0 0 14px;max-width:48em}
.scope{border-block:1px solid var(--line);margin:0 0 16px;color:var(--accent);font-size:15px}
.scope summary{font-weight:600;cursor:pointer;padding:12px 0}
.scope ul{padding:0 16px 12px}
.scope li+li{margin-top:6px}
.answer-tools{display:flex;align-items:center;gap:8px 18px;flex-wrap:wrap;
position:sticky;top:0;background:var(--paper);padding:10px 0 14px;z-index:1;
border-bottom:1px solid var(--ink)}
.answer-tools h2{margin:0}
#progress{margin-right:auto}
#preview,dialog button{background:none;color:var(--accent);padding-inline:4px}
#preview:hover,dialog button:hover{text-decoration:underline;text-underline-offset:4px}
dialog{color:var(--ink);padding:0;border:1px solid var(--ink);background:var(--paper);
width:min(820px,94vw);max-width:94vw}
dialog::backdrop{background:rgb(25 30 24 / 35%)}
dialog form{display:flex;gap:12px;padding:8px 22px;align-items:center;
justify-content:space-between;border-bottom:1px solid var(--line)}
dialog h3{margin:0;font:normal 20px/1.2 var(--serif)}
dialog pre{margin:0;background:var(--paper);line-height:1.7;padding:22px;
white-space:pre-wrap;overflow-wrap:anywhere;max-height:64vh}
button,textarea,input,select{font:inherit;color:inherit}
button{background:var(--accent);border:0;color:white;font-weight:600;
border-radius:2px;padding:10px 18px;min-height:44px;cursor:pointer}
button:hover{background:#184733}
button:active{background:#143B2B}
button:disabled{opacity:.65;cursor:default}
textarea,input,select{border:1px solid #7B8375;border-radius:2px;background:var(--paper);
padding:9px 12px;min-width:44px;min-height:44px;max-width:100%}
textarea{background:#FFFDF8;resize:vertical;display:block;width:100%;margin:4px 0 0;line-height:1.4}
textarea::placeholder,input::placeholder{color:var(--muted);opacity:1}
:focus-visible{outline:3px solid var(--focus);outline-offset:3px}
.qs :is(.pick,textarea,a){scroll-margin-top:78px}
textarea:focus{border-color:var(--accent);outline-width:2px;outline-offset:0}
textarea[aria-invalid=true]{border:2px solid var(--red)}
.field-error{color:var(--red);font-size:16px;margin:0 0 8px;font-weight:600}
.print-answer{display:none;white-space:pre-wrap;overflow-wrap:anywhere}
.hint,#progress{color:var(--muted);font-size:15px}
#progress.warn{color:var(--red)}
.priorities li{margin:0 0 16px;max-width:48em;overflow-wrap:anywhere}
.priorities strong,.priorities span{display:block}
.priorities span{color:var(--muted)}
.locs details:target{background:#E6EFDF;border-radius:2px;outline:3px solid var(--focus)}
.locs details{scroll-margin-top:20px}
.filters{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:0 0 24px}
.filters input{flex:1 1 14em}
.filters button{background:none;color:var(--accent);border:1px solid #7B8375;font-weight:500}
.filters button:hover{background:var(--panel)}
.filters output{font-size:15px;color:var(--muted)}
.stats{display:flex;flex-wrap:wrap;gap:6px 28px;margin:8px 0 0;
color:var(--ink);font-size:17px;font-variant-numeric:tabular-nums}
.stats b{font-size:22px;margin-right:3px}
.stats .high{color:var(--red);font-weight:600}
.next{margin:28px 0 0;font-size:17px;max-width:44em}
.toc{display:flex;flex-wrap:wrap;gap:0 18px;margin:12px 0 0;padding:0;list-style:none;
font-size:15px}
.sec{padding:32px 0 24px;margin-top:12px}
.sec+.sec{margin-top:0}
h2{font:normal 34px/1.17 var(--serif);letter-spacing:-.02em;color:var(--ink);margin:0 0 12px;overflow-wrap:anywhere}
h3{font-size:20px;line-height:1.3;color:var(--ink);margin:28px 0 10px}
.sub{margin:0 0 22px;max-width:44em}
.empty,.callout{margin:0;max-width:44em}
.sub.after{margin-top:16px}
ul,ol{padding:0;margin:0;list-style:none}
.qs .pick{display:grid;width:100%;grid-template-columns:24px 1fr 16px;gap:8px;
text-align:left;align-items:baseline;color:var(--ink);font:500 16px/1.4 "Helvetica Neue",Helvetica,Arial,sans-serif;
border-radius:0;border-bottom:1px solid var(--line);background:transparent;padding:15px 10px}
.pick:hover{background:#F1F1E9}
.pick[aria-expanded=true]{background:#E4EBDD;color:#173E2C;font-weight:600}
.pick:focus-visible{outline-offset:-2px}
.qn{color:var(--muted);font:13px/1.5 ui-monospace,Menlo,monospace}
.qt{min-width:0;overflow-wrap:anywhere}
.mark{color:var(--accent);font-weight:bold;align-self:center}
.pick[aria-expanded=true] .mark:empty::after{content:"›";font:24px/1 var(--serif)}
.mark.answered::after{content:"";display:block;width:5px;height:11px;margin:0 auto;
border:solid currentColor;border-width:0 2px 2px 0;transform:rotate(45deg)}
.sr{position:absolute;width:1px;height:1px;clip-path:inset(50%);overflow:hidden}
.pick.invalid .mark{color:var(--red)}
.editor{min-width:0;padding:20px 0}
.editor label{display:block;font:normal 24px/1.3 var(--serif);margin-bottom:8px}
.qw{font-size:18px;line-height:1.45;margin:0}
.qf{font-size:15px;color:var(--muted);margin:2px 0 16px}
.qf a{margin-left:4px}
.hint{margin:18px 0 0}
@media screen and (min-width:761px){
.qs.ready{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);column-gap:4%;
grid-template-rows:repeat(var(--total),max-content) 1fr}
.ready .q{display:contents}
.ready .pick{grid-column:1;grid-row:var(--row)}
.ready .editor{grid-column:2;grid-row:1/-1;align-self:start;position:sticky;top:78px;padding-top:24px}
}
.distribution{width:100%;max-width:45em;margin-bottom:26px;border-collapse:collapse;
font-variant-numeric:tabular-nums;break-inside:avoid}
.distribution caption{font-size:14px;color:var(--muted);text-align:left;padding:0 0 10px}
.distribution th{width:10em;text-align:left;font-weight:500}
.distribution th,.distribution td{padding:0}
.distribution .value{text-align:right;font-weight:600;width:4em;padding-right:14px}
.scale{background:var(--line)}
.scale span{display:block;border-top:7px solid var(--accent)}
.lab{min-width:0;margin:0 0 30px}
.lab .files{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:32px}
.lab h3{margin:0}
.lab p.m{margin:4px 0 12px;color:var(--muted)}
.files li{padding:6px 0;min-width:0}
.files code{font-size:13.5px}
.files .why{display:block;font-size:14px;color:var(--muted)}
details.more{margin-top:4px}
details.more>summary,.locs summary{cursor:pointer;color:var(--accent);font-size:15px}
details.more>summary{display:list-item;padding:10px 0}
.card{margin:0 0 26px;min-width:0}
.card+.card{border-top:1px solid var(--line);padding-top:24px}
.ct{font-size:19px;line-height:1.35;color:var(--ink);margin:0 0 6px;overflow-wrap:anywhere}
.fix{margin:0;font-size:15px}
.recommendation{margin:8px 0 0;max-width:48em}
.pri{color:var(--accent)}.pri.high{color:var(--red)}
.fix .src{color:var(--muted)}
.fix .src.unchecked{color:var(--red);font-weight:700}
.locs li{padding:4px 0;min-width:0}
.locs summary{display:flex;flex-wrap:wrap;gap:2px 12px;align-items:center;list-style:none}
.locs summary::-webkit-details-marker{display:none}
.locs summary code{color:var(--ink);font-size:13.5px;min-width:0}
.locs summary .show{font-size:14px;white-space:nowrap}
.locs summary .show::before{content:"+ "}
.locs details[open] summary .show::before{content:"- "}
.locs .cl,.locs details[open] .op{display:none}
.locs details[open] .cl{display:inline}
.locs .rel{margin:8px 0 0;font-size:14px;color:var(--muted)}
.locs .own{margin:8px 0 0;font-size:14px;color:var(--muted)}
.pages{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px}
.page{min-width:0}
.page img{display:block;width:100%;height:auto;border:1px solid var(--line)}
.page h3{margin:12px 0 2px}
.page .k{margin:10px 0 2px;font-size:14px;font-weight:700;color:var(--ink)}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chips li{background:var(--panel);border-radius:2px;padding:2px 8px;font-size:14px;
overflow-wrap:anywhere;min-width:0}
.errs li{color:var(--red);font-size:14px;overflow-wrap:anywhere}
.none{color:var(--muted);font-size:14px;margin:0}
.chat li{display:grid;grid-template-columns:110px minmax(0,1fr);gap:4px 16px;padding:8px 0}
.chat time{color:var(--muted);font-size:15px;font-variant-numeric:tabular-nums}
.chat p{margin:0;overflow-wrap:anywhere;white-space:pre-wrap}
.chat li>div{min-width:0}
.chat .rep{margin-top:4px;color:var(--muted);font-size:14px}
main{padding-bottom:48px}
.more-links{display:none}
@media (max-width:760px){
.wrap{padding:0 18px}
.qs :is(.pick,textarea,a){scroll-margin-top:106px}
.hero{padding:24px 0 4px}
h1{font-size:30px}
.lede{font-size:17px;margin-bottom:18px}
.stats{gap:4px 14px;font-size:15px}
.stats b{display:block;font-size:20px}
.distribution{font-size:16px}
.distribution th{width:7.5em}
.distribution .value{width:3.3em}
.next{margin-top:18px;font-size:17px}
.toc{gap:0 10px;margin-top:8px}
.toc.compact li:nth-child(n+4):not(.more-links){display:none}
.more-links{display:block}
.more-links button{background:none;color:var(--accent);text-decoration:underline;
text-underline-offset:.16em;padding:0;min-width:44px}
.scope summary{padding:11px 0}
.sec{padding:22px 0 24px;margin-top:6px}
.answer-tools button{font-size:15px;padding:8px 12px}
#progress{font-size:14px}
h2{font-size:27px}
.lab .files,.pages{grid-template-columns:minmax(0,1fr)}
.qs .pick{padding:13px 6px;grid-template-columns:20px 1fr 16px}
.pick[aria-expanded=true] .mark:empty::after{content:""}
.pick[aria-expanded=false] .mark:empty::after{content:"+"}
.editor{border-bottom:1px solid var(--line)}
.editor label{font-size:20px}
.qw{font-size:16px}
.answer-tools h2{font-size:27px}
.answer-tools{gap:3px 12px}
.answer-tools #progress{flex:1 0 45%}
.answer-tools #preview{padding-inline:0}
@media(max-width:360px){.answer-tools button{font-size:14px;padding-inline:6px}}
.chat li{grid-template-columns:minmax(0,1fr)}
pre{white-space:pre-wrap}
pre code{overflow-wrap:anywhere}
}
@media (max-height:440px){
.answer-tools,.ready .editor{position:static}
.qs :is(.pick,textarea,a){scroll-margin-top:8px}
}
@page{margin:0.5in}
@media print{
body{font-size:12pt;background:white}
.q .editor[hidden]{display:block}
.q .pick{background:none;color:var(--ink);font-weight:bold}
.mark,.answer-tools button,#progress,dialog{display:none}
.answer-tools{display:block;position:static}
h2,h3,.sub,.ct{break-after:avoid;break-inside:avoid}
details.more>summary{display:none}
.skip,.back,.toc,textarea,.hint,.filters,.field-error{display:none}
.print-answer{display:block}
.card[hidden]{display:block}
.sec{break-inside:auto;padding:20px 0}
.card,.q,.page,.lab{break-inside:avoid}
pre{white-space:pre-wrap;overflow:visible}
.locs summary .show{display:none}
a{color:inherit;text-decoration:none}
}
"""

JS = r"""
let closed = [];
const nav = document.querySelector('.toc');
const more = document.createElement('li');
more.innerHTML = '<button type="button" aria-expanded="false">More</button>';
more.className = 'more-links';
nav.children[2].after(more);
nav.classList.add('compact');
more.onclick = () => {
  const expanded = !nav.classList.toggle('compact');
  more.firstChild.setAttribute('aria-expanded', String(expanded));
  more.firstChild.textContent = expanded ? 'Less' : 'More';
};
addEventListener('beforeprint', () => {
  closed = [...document.querySelectorAll('details:not([open])')];
  closed.forEach(d => d.open = true);
});
addEventListener('afterprint', () => closed.forEach(d => d.open = false));

function showEvidence() {
  const target = document.getElementById(location.hash.slice(1));
  if (!target || !target.matches('.locs details')) return;
  const section = target.closest('section');
  if (target.closest('[hidden]')) section.querySelector('.filters')?.reset();
  for (let d = target; d; d = d.parentElement.closest('details')) d.open = true;
  target.scrollIntoView({block:'center'});
  target.querySelector('summary').focus({preventScroll:true});
}
addEventListener('hashchange', showEvidence);
document.addEventListener('click', event => {
  const link = event.target.closest('a[href^="#source-"]');
  if (link && link.hash === location.hash) {
    event.preventDefault();
    showEvidence();
  }
});
for (const section of document.querySelectorAll('#fake, #risks')) {
  const cards = [...section.querySelectorAll('.card')];
  if (cards.length < 2) continue;
  const total = section.querySelectorAll('.locs details').length;
  const tools = document.createElement('form');
  tools.className = 'filters';
  const name = section.id === 'fake' ? 'demo code' : 'risks';
  tools.setAttribute('aria-label', 'Filter ' + name);
  tools.innerHTML = '<input type="search" aria-label="Find by file or text in ' + name + '" placeholder="Find by file or text">' +
    '<select aria-label="Priority for ' + name + '"><option value="">All priorities</option>' +
    '<option value="high">High</option><option value="medium">Medium</option>' +
    '<option value="low">Low</option></select><button type="reset">Clear</button><output></output>';
  const [search, priority] = tools.querySelectorAll('input,select');
  const index = cards.map(card => card.textContent.toLowerCase());
  function apply(text, level) {
    let shown = 0;
    cards.forEach((card, i) => {
      card.hidden = !index[i].includes(text) || (level && !card.classList.contains(level));
      if (!card.hidden) shown += card.querySelectorAll('.locs details').length;
    });
    tools.querySelector('output').textContent = shown
      ? shown + ' of ' + total + ' findings'
      : 'No matches. Clear the filters to show all cards.';
  }
  tools.onsubmit = event => event.preventDefault();
  tools.oninput = () => apply(search.value.trim().toLowerCase(), priority.value);
  tools.onreset = () => apply('', '');
  section.querySelector('.sub').after(tools);
  apply('', '');
}
showEvidence();

const download = document.querySelector('#download');
if (download) {
  const payload = JSON.parse(atob(document.querySelector('#handoff-data').textContent));
  const checks = payload.sensitive.map(pattern => new RegExp(pattern, 'im'));
  const answers = [...document.querySelectorAll('.q textarea')];
  const picks = [...document.querySelectorAll('.q .pick')];
  const preview = document.querySelector('#preview');
  const dialog = document.querySelector('#handoff-preview');
  const progress = document.querySelector('#progress');
  function select(index) {
    picks.forEach((pick, i) => {
      pick.setAttribute('aria-expanded', String(i === index));
      answers[i].closest('.editor').hidden = i !== index;
    });
  }
  picks.forEach((pick, i) => {
    pick.onclick = () => {
      select(i);
      const tools = document.querySelector('.answer-tools');
      const bounds = pick.getBoundingClientRect();
      if (matchMedia('(max-width:760px)').matches) {
        const offset = getComputedStyle(tools).position === 'sticky' ? tools.offsetHeight : 0;
        window.scrollBy(0, bounds.top - offset);
      } else if (bounds.top < tools.getBoundingClientRect().bottom || bounds.bottom > innerHeight) {
        pick.scrollIntoView({block:'nearest'});
      }
    };
  });
  document.querySelector('.qs').classList.add('ready');
  select(0);
  const current = () => JSON.stringify(answers.map(field => field.value.trim()));
  let exported = JSON.stringify(answers.map(() => ''));
  function warnBeforeLeaving(event) {
    event.preventDefault();
    event.returnValue = true;
  }
  function checkChanges() {
    if (current() === exported) removeEventListener('beforeunload', warnBeforeLeaving);
    else addEventListener('beforeunload', warnBeforeLeaving);
  }
  function refresh() {
    let answered = 0;
    const flagged = [];
    answers.forEach((field, i) => {
      const text = field.value.trim();
      const invalid = checks.some(re => re.test(text));
      if (invalid) flagged.push(i + 1);
      if (text) answered++;
      const pick = picks[i];
      pick.classList.toggle('invalid', invalid);
      const marker = pick.querySelector('.mark');
      marker.classList.toggle('answered', Boolean(text && !invalid));
      marker.textContent = invalid ? '!' : text ? ' ' : '';
      const state = invalid ? 'Remove private text' : text ? 'Answered' : 'Open';
      pick.querySelector('.sr').textContent = state;
      field.setAttribute('aria-invalid', String(invalid));
      const id = i + 1;
      field.setAttribute('aria-describedby', 'why-' + id + (invalid ? ' error-' + id : ''));
      document.getElementById('error-' + (i + 1)).hidden = !invalid;
      field.nextElementSibling.textContent = invalid ? 'Remove private text.' : text || 'Open';
    });
    download.disabled = flagged.length > 0;
    preview.disabled = download.disabled;
    progress.classList.toggle('warn', download.disabled);
    const status = download.disabled ? 'Remove private text from ' + (flagged.length === 1 ? 'answer ' : 'answers ') + flagged.join(', ')
      : answered + ' of ' + answers.length + ' answered';
    if (progress.textContent !== status) progress.textContent = status;
    checkChanges();
  }
  answers.forEach(field => field.addEventListener('input', refresh));
  refresh();
  function handoff() {
    const [before, after] = payload.sections;
    const rows = ['## PM decisions', ''];
    answers.forEach((field, i) => {
      const row = field.closest('.q');
      const text = field.value.trim();
      rows.push('### ' + (i + 1) + '. ' + (text ? 'Answered' : 'Open'), '');
      // Indented code keeps pasted Markdown, HTML and backticks literal.
      const context = ['.qt', '.qw', '.qf'].map(s => row.querySelector(s).textContent);
      for (const value of [...context, text]) {
        if (value) rows.push(...value.split(/\r?\n/).map(line => '    ' + line), '');
      }
    });
    return [before, rows.join('\n') + '\n', after];
  }
  preview.onclick = () => {
    refresh();
    if (preview.disabled) return;
    const pre = dialog.querySelector('pre');
    const [before, decisions, after] = handoff();
    const start = document.createElement('span');
    start.textContent = decisions;
    pre.replaceChildren(before, start, after);
    dialog.showModal();
    pre.scrollTop += start.getBoundingClientRect().top - pre.getBoundingClientRect().top - 18;
  };
  dialog.onclose = () => dialog.querySelector('pre').replaceChildren();
  download.onclick = () => {
    refresh();
    if (download.disabled) return;
    const blob = new Blob(handoff(), {type:'text/markdown;charset=utf-8'});
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = 'handoff-with-decisions.md';
    link.click();
    exported = current();
    checkChanges();
    progress.textContent = 'Download requested';
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  };
}
"""
