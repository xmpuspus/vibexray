"""Inline CSS and JS for report.html. The report loads nothing from the network."""

# One accent: crimson marks what is fake or risky. Navy is real code and structure. Steel
# and mist are context. Crimson #B3261E is 6.6:1 on white, so it also works as text.
CSS = """
:root{--navy:#0B2545;--red:#B3261E;--steel:#4A6FA5;--mist:#C9D3DF;
--ink:#1B1F24;--muted:#5B6470;--line:#DDE3EA;--panel:#F3F5F8}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:#fff;color:var(--ink);
font:17px/1.55 "Helvetica Neue",Helvetica,Arial,sans-serif}
.wrap{max-width:1080px;margin:0 auto;padding:0 32px}
a{color:var(--navy)}
code,pre{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:14px}
code{overflow-wrap:anywhere;word-break:break-word}
pre{margin:8px 0 4px;padding:12px 14px;background:var(--panel);
border-radius:4px;overflow-x:auto;white-space:pre;max-width:100%;line-height:1.45}
pre code{overflow-wrap:normal;word-break:normal}
.hero{padding:36px 0 0}
h1{font-size:44px;line-height:1.12;color:var(--navy);margin:0 0 14px;letter-spacing:-.01em;
overflow-wrap:anywhere}
.lede{font-size:18px;margin:0 0 14px;max-width:48em}
.scope{background:var(--panel);border-radius:8px;margin:0 0 22px;color:var(--navy);font-size:15px}
.scope summary{font-weight:600;cursor:pointer;padding:12px 16px}
.scope ul{padding:0 16px 12px}
.scope li+li{margin-top:6px}
.answer-tools{display:flex;align-items:center;gap:8px 18px;flex-wrap:wrap;
position:sticky;top:0;background:white;padding:8px 0;z-index:1}
button,textarea,input,select{font:inherit;color:inherit}
button{background:var(--navy);border:0;color:white;font-weight:600;
border-radius:7px;padding:10px 18px;min-height:44px;cursor:pointer}
button:hover{background:#1A4576}
button:disabled{opacity:.65;cursor:default}
textarea,input,select{border:1px solid #8494a6;border-radius:6px;background:white;
padding:9px 12px;min-width:0;max-width:100%}
textarea{resize:vertical;display:block;width:100%;margin:10px 0 0;line-height:1.4}
textarea::placeholder{color:var(--muted)}
textarea[aria-invalid=true],:focus-visible{outline:3px solid var(--steel);outline-offset:3px}
textarea[aria-invalid=true]{outline-color:var(--red)}
.print-answer{display:none;white-space:pre-wrap;overflow-wrap:anywhere}
.hint,#progress{color:var(--muted);font-size:15px;margin:0}
#progress.warn{color:var(--red)}
.priorities li{margin:0 0 16px;max-width:48em;overflow-wrap:anywhere}
.priorities strong,.priorities span{display:block}
.priorities span{color:var(--muted)}
.locs details:target{background:#f1f6fc;border-radius:6px;outline:3px solid var(--steel)}
.locs details{scroll-margin-top:20px}
.filters{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:0 0 24px}
.filters input{flex:1 1 14em}
.filters output{font-size:15px;color:var(--muted)}
.stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px;margin:8px 0 0}
.stat{min-width:0}
.stat .n{font-size:56px;line-height:1;font-weight:700;color:var(--navy);
font-variant-numeric:tabular-nums}
.stat .n.risk{color:var(--red)}
.stat .n.zero{color:var(--muted)}
.stat .l{font-size:17px;font-weight:700;color:var(--ink);margin-top:8px}
.stat .d{font-size:14px;color:var(--muted);margin-top:2px}
.next{margin:28px 0 0;font-size:19px;max-width:44em}
.toc{display:flex;flex-wrap:wrap;gap:6px 22px;margin:22px 0 0;padding:0;list-style:none;
font-size:15px}
.sec{padding:32px 0 24px;margin-top:12px}
.sec+.sec{margin-top:0}
h2{font-size:30px;line-height:1.2;color:var(--navy);margin:0 0 8px;overflow-wrap:anywhere}
h3{font-size:20px;line-height:1.3;color:var(--navy);margin:28px 0 10px}
.sub{margin:0 0 22px;max-width:44em}
.empty,.callout{margin:0;max-width:44em}
.sub.after{margin-top:16px}
ul,ol{padding:0;margin:0;list-style:none}
.qs .q{display:grid;grid-template-columns:44px minmax(0,1fr);gap:4px 14px;padding:12px 0}
.qn{font-size:26px;line-height:1.1;font-weight:700;color:var(--navy)}
.qt{display:block;margin:0;font-size:19px;font-weight:700;color:var(--ink);min-width:0;overflow-wrap:anywhere}
.qw{margin:4px 0 0;color:var(--ink)}
.qf{color:var(--muted)}
.q>div{min-width:0}
.bar{display:flex;height:16px;margin:4px 0 10px;border-radius:2px;overflow:hidden;
background:var(--line)}
.bar span{display:block;min-width:4px}
.b-keep{background:var(--navy)}.b-rewrite{background:var(--steel)}
.b-throwaway{background:var(--red)}.b-check{background:var(--mist)}
.legend{display:flex;flex-wrap:wrap;gap:4px 22px;margin:0 0 26px;font-size:15px}
.legend i{display:inline-block;width:10px;height:10px;margin-right:6px;border-radius:2px}
.lab{min-width:0;margin:0 0 30px}
.lab .files{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:32px}
.lab h3{margin:0;display:flex;align-items:baseline;gap:10px}
.lab h3 .c{font-size:30px;font-variant-numeric:tabular-nums}
.lab.keep h3 .c{color:var(--navy)}.lab.rewrite h3 .c{color:var(--steel)}
.lab.throwaway h3 .c{color:var(--red)}.lab.check h3 .c{color:var(--muted)}
.lab p.m{margin:4px 0 12px;color:var(--muted)}
.files li{padding:6px 0;min-width:0}
.files code{font-size:13.5px}
.files .why{display:block;font-size:14px;color:var(--muted)}
details.more{margin-top:4px}
details.more>summary,.locs summary{cursor:pointer;color:var(--navy);font-size:15px}
details.more>summary{padding:8px 0}
.card{margin:0 0 32px;min-width:0}
.ct{font-size:19px;line-height:1.35;color:var(--ink);margin:0 0 6px;overflow-wrap:anywhere}
.fix{margin:0 0 8px;max-width:48em}
.pri{color:var(--navy)}.pri.high{color:var(--red)}
.fix .src{color:var(--muted)}
.fix .src.unchecked{color:var(--red);font-weight:700}
.locs li{padding:4px 0;min-width:0}
.locs summary{display:flex;flex-wrap:wrap;gap:2px 12px;align-items:baseline;list-style:none}
.locs summary::-webkit-details-marker{display:none}
.locs summary code{color:var(--ink);font-size:13.5px;min-width:0}
.locs summary .show{font-size:14px;white-space:nowrap}
.locs summary .show::before{content:"+ "}
.locs details[open] summary .show::before{content:"- "}
.locs .cl,.locs details[open] .op{display:none}
.locs details[open] .cl{display:inline}
.nw{white-space:nowrap}
.locs .rel{margin:8px 0 0;font-size:14px;color:var(--muted)}
.locs .own{margin:8px 0 0;font-size:14px;color:var(--muted)}
.pages{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px}
.page{min-width:0}
.page img{display:block;width:100%;height:auto;border:1px solid var(--line)}
.page h3{margin:12px 0 2px}
.page .k{margin:10px 0 2px;font-size:14px;font-weight:700;color:var(--ink)}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chips li{background:var(--panel);border-radius:3px;padding:2px 8px;font-size:14px;
overflow-wrap:anywhere;min-width:0}
.errs li{color:var(--red);font-size:14px;overflow-wrap:anywhere}
.none{color:var(--muted);font-size:14px;margin:0}
.chat li{display:grid;grid-template-columns:110px minmax(0,1fr);gap:4px 16px;padding:8px 0}
.chat time{color:var(--muted);font-size:15px;font-variant-numeric:tabular-nums}
.chat p{margin:0;overflow-wrap:anywhere;white-space:pre-wrap}
.chat li>div{min-width:0}
.chat .rep{margin-top:4px;color:var(--muted);font-size:14px}
.todo li{padding:4px 0}
.todo b{font-variant-numeric:tabular-nums;color:var(--navy)}
main{padding-bottom:48px}
.more-links{display:none}
@media (max-width:760px){
.wrap{padding:0 18px}
.hero{padding:24px 0 4px}
h1{font-size:30px}
.lede{font-size:17px;margin-bottom:18px}
.stats{gap:12px}
.stat .n{font-size:38px}
.stat .l{font-size:14px;line-height:1.3}
.stat .d{display:none}
.next{margin-top:18px;font-size:17px}
.toc{gap:0 14px;margin-top:12px}
.toc a{display:block;padding:10px 0}
.toc.compact li:nth-child(n+4):not(.more-links){display:none}
.more-links{display:block}
.more-links button{background:none;color:var(--navy);text-decoration:underline;padding:0}
.scope summary{padding:11px 12px}
.sec{padding:22px 0 24px;margin-top:6px}
.answer-tools{gap:8px}
.answer-tools button{font-size:15px;padding:8px 12px}
#progress{font-size:14px}
h2{font-size:24px}
.lab .files,.pages{grid-template-columns:minmax(0,1fr)}
.qs .q{grid-template-columns:30px minmax(0,1fr);gap:2px 10px}
.qn{font-size:21px}
.qt{font-size:17px}
.chat li{grid-template-columns:minmax(0,1fr)}
.locs summary,details.more>summary{min-height:44px;align-items:center;display:flex}
pre{white-space:pre-wrap}
pre code{overflow-wrap:anywhere}
}
@page{margin:0.5in}
@media print{
body{font-size:12pt}
h2,h3,.sub,.ct{break-after:avoid;break-inside:avoid}
.bar{break-inside:avoid;break-after:avoid}
.todo,.legend{break-inside:avoid}
details.more>summary{display:none}
.toc,.answer-tools,textarea,.hint,.filters{display:none}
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
nav.append(more);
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
  const tools = document.createElement('form');
  tools.className = 'filters';
  tools.innerHTML = '<input type="search" aria-label="Find by file or text" placeholder="Find by file or text">' +
    '<select aria-label="Priority"><option value="">All priorities</option>' +
    '<option value="high">High</option><option value="medium">Medium</option>' +
    '<option value="low">Low</option></select><button type="reset">Clear</button><output></output>';
  const [search, priority] = tools.querySelectorAll('input,select');
  const index = cards.map(card => card.textContent.toLowerCase());
  function apply(text, level) {
    let shown = 0;
    cards.forEach((card, i) => {
      card.hidden = !index[i].includes(text) || (level && !card.classList.contains(level));
      if (!card.hidden) shown++;
    });
    tools.querySelector('output').textContent = shown ? shown + ' of ' + cards.length + ' cards' : 'No matches. Clear the filters to show all cards.';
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
  const progress = document.querySelector('#progress');
  function refresh() {
    let answered = 0;
    const flagged = [];
    answers.forEach((field, i) => {
      const text = field.value.trim();
      const invalid = checks.some(re => re.test(text));
      if (invalid) flagged.push(i + 1);
      if (text) answered++;
      field.setAttribute('aria-invalid', String(invalid));
      field.nextElementSibling.textContent = invalid ? 'Remove private text.' : text || 'Open';
    });
    download.disabled = flagged.length > 0;
    progress.classList.toggle('warn', download.disabled);
    progress.textContent = download.disabled ? 'Remove possible private values from answer ' + flagged.join(', ')
      : answered + ' of ' + answers.length + ' answered';
  }
  answers.forEach(field => field.addEventListener('input', refresh));
  refresh();
  download.onclick = () => {
    refresh();
    if (download.disabled) return;
    const [before, after] = payload.sections;
    const rows = ['## PM decisions', ''];
    answers.forEach((field, i) => {
      const row = field.closest('.q');
      const text = field.value.trim();
      rows.push('### ' + (i + 1) + '. ' + (text ? 'Answered' : 'Open'), '');
      // Indented code keeps pasted Markdown, HTML and backticks literal.
      for (const value of [row.querySelector('label').textContent, row.querySelector('.qw').textContent, text]) {
        if (value) rows.push(...value.split(/\r?\n/).map(line => '    ' + line), '');
      }
    });
    const blob = new Blob([before, rows.join('\n'), '\n', after], {type:'text/markdown;charset=utf-8'});
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = 'handoff-with-decisions.md';
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  };
}
"""
