const $ = (selector) => document.querySelector(selector);
const scope = $('#scope');
const question = $('#question');
const themeToggle = $('#theme-toggle');

function updateThemeToggle() {
  const isDark = document.documentElement.dataset.theme === 'dark';
  themeToggle.setAttribute('aria-pressed', String(isDark));
  themeToggle.setAttribute('aria-label', isDark ? 'Switch to light mode' : 'Switch to dark mode');
  themeToggle.querySelector('.theme-icon').textContent = isDark ? '☀' : '☾';
  themeToggle.querySelector('.theme-label').textContent = isDark ? 'Light mode' : 'Dark mode';
  document.querySelector('meta[name="theme-color"]').setAttribute('content', isDark ? '#151d1a' : '#f5f4ed');
}
themeToggle.addEventListener('click', () => {
  const nextTheme = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  document.documentElement.dataset.theme = nextTheme;
  try { localStorage.setItem('indic-theme', nextTheme); } catch (_) { /* Theme still works for this page. */ }
  updateThemeToggle();
});
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', event => {
  let savedTheme = null;
  try { savedTheme = localStorage.getItem('indic-theme'); } catch (_) { /* Follow the system preference. */ }
  if (savedTheme === 'light' || savedTheme === 'dark') return;
  document.documentElement.dataset.theme = event.matches ? 'dark' : 'light';
  updateThemeToggle();
});
updateThemeToggle();
const examples = {
  'rbi-nbfc-credit-2026': ['What is the cooling-off period for a digital loan?', 'What is the limit on a default loss guarantee?'],
  'rbi-commercial-bank-credit-2026': ['What is the minimum cooling-off period for a bank digital loan?', 'Which portal receives digital lending app reports?'],
  'sebi-surveillance-2026': ['When does the trading window restriction period end for financial results?', 'Who is restricted during a trading window closure?'],
  'demo-all': ['What is the notice period for cheque dishonour under Section 138?', 'When must the trading window be closed?'],
  'demo-RBI': ['What is the Net Owned Fund requirement for NBFC registration?', 'What is the cooling-off period for digital lending?'],
  'demo-SEBI': ['When must the trading window be closed?', 'What are the rules on unpublished price sensitive information?'],
  'demo-STATUTORY': ['What is the notice period for cheque dishonour under Section 138?', 'What are the penalties for cheque dishonour?']
};

function isDemo() { return scope.value.startsWith('demo-'); }
function escapeHtml(value) { return String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
function safeUrl(value) {
  try { const url = new URL(value); return ['https:', 'http:'].includes(url.protocol) ? url.href : null; }
  catch { return null; }
}
function refreshScope() {
  $('#provider-field').hidden = !isDemo();
  $('#scope-note').textContent = isDemo()
    ? 'Demonstration corpus · Project-generated summaries, not official source documents. Without reranking, unrelated questions may return passages.'
    : 'Official dated snapshot · AI answers require a configured Groq key. Check the source and later amendments.';
  const container = $('#examples');
  container.replaceChildren();
  for (const item of examples[scope.value]) {
    const button = document.createElement('button');
    button.type = 'button'; button.className = 'example'; button.textContent = item;
    button.addEventListener('click', () => { question.value = item; question.focus(); });
    container.append(button);
  }
}
scope.addEventListener('change', refreshScope);
refreshScope();

document.querySelectorAll('.nav-link').forEach(button => button.addEventListener('click', () => {
  document.querySelectorAll('.nav-link').forEach(item => { item.classList.remove('active'); item.removeAttribute('aria-current'); });
  document.querySelectorAll('.view').forEach(view => view.classList.remove('active'));
  button.classList.add('active'); button.setAttribute('aria-current', 'page');
  document.getElementById(button.dataset.view).classList.add('active');
  if (button.dataset.view === 'sources') loadSources();
}));

async function loadSources() {
  const list = $('#source-list');
  if (list.dataset.loaded) return;
  try {
    const response = await fetch('/experimental/sources');
    if (!response.ok) throw new Error('The source catalog is temporarily unavailable.');
    const data = await response.json();
    list.replaceChildren();
    data.sources.forEach((source, index) => {
      const row = document.createElement('article'); row.className = 'source-row';
      const url = safeUrl(source.source_url);
      row.innerHTML = `<span class="num">0${index + 1}</span><h2>${escapeHtml(source.title)}</h2><p>${escapeHtml(source.issuer)}<br>${escapeHtml(source.status_note)}</p>`;
      if (url) { const a = document.createElement('a'); a.href = url; a.target = '_blank'; a.rel = 'noopener noreferrer'; a.textContent = 'OPEN SOURCE ↗'; row.append(a); }
      list.append(row);
    });
    list.dataset.loaded = 'true';
  } catch (error) { list.textContent = error.message; }
}

function addEvidence(passages, demo) {
  const container = $('#evidence'); container.replaceChildren();
  if (!passages.length) return;
  const title = document.createElement('div'); title.className = 'evidence-title'; title.textContent = `RETRIEVED PASSAGES / ${passages.length}`; container.append(title);
  passages.forEach((passage, i) => {
    const metadata = demo ? passage.metadata : passage;
    const details = document.createElement('details'); details.className = 'passage';
    const summary = document.createElement('summary');
    summary.textContent = `${String(i + 1).padStart(2, '0')}  ${metadata.title || 'Source passage'} · page ${demo ? metadata.page_number : passage.page_number}`;
    const body = document.createElement('p'); body.textContent = demo ? passage.content : passage.text;
    details.append(summary, body);
    const url = !demo && safeUrl(passage.source_page_url);
    if (url) { const link = document.createElement('a'); link.href = url; link.target = '_blank'; link.rel = 'noopener noreferrer'; link.textContent = 'Open original page ↗'; details.append(link); }
    container.append(details);
  });
}

function displayAnswer(data, demo, selectedScope, started) {
  const answer = $('#answer'); answer.replaceChildren();
  const text = data.answer || 'No answer was returned.';
  text.split(/(\*\*[^*]+\*\*)/g).forEach(part => {
    if (part.startsWith('**') && part.endsWith('**')) { const strong = document.createElement('strong'); strong.textContent = part.slice(2, -2); answer.append(strong); }
    else answer.append(document.createTextNode(part.replace(/^#{1,3}\s+/gm, '')));
  });
  $('#result-source').textContent = selectedScope;
  const latency = demo ? data.latency_breakdown_ms?.total_pipeline_ms : data.latency_ms?.total;
  $('#result-time').textContent = `${((latency ?? (performance.now() - started)) / 1000).toFixed(1)}s`;
  $('#result-state').textContent = demo ? (data.grounded ? 'CITATION MATCH' : 'REVIEW') : (data.status === 'answer' ? 'ANSWER READY' : 'REVIEW');
  const citations = $('#citations'); citations.replaceChildren();
  (data.citations || []).forEach(citation => {
    const element = document.createElement('span'); element.className = 'citation';
    if (typeof citation === 'string') { element.textContent = citation; }
    else {
      const url = safeUrl(citation.source_url);
      if (url) { const link = document.createElement('a'); link.href = `${url}#page=${encodeURIComponent(citation.page)}`; link.target = '_blank'; link.rel = 'noopener noreferrer'; link.textContent = `[${citation.id}] Page ${citation.page} ↗`; element.append(link); }
      else element.textContent = `[${citation.id}] Page ${citation.page}`;
    }
    citations.append(element);
  });
  addEvidence(demo ? (data.retrieved_chunks || []) : (data.retrieved_passages || []), demo);
  $('#result').hidden = false;
}

$('#query-form').addEventListener('submit', async event => {
  event.preventDefault();
  const query = question.value.trim();
  if (query.length < 3) { question.setCustomValidity('Please enter at least three characters.'); question.reportValidity(); return; }
  question.setCustomValidity('');
  const demo = isDemo();
  const selectedScope = scope.selectedOptions[0].textContent;
  const payload = demo
    ? {query, top_k: Number($('#top-k').value), enable_reranking: $('#rerank').checked, provider: $('#provider').value, regulator_filter: scope.value === 'demo-all' ? null : scope.value.slice(5)}
    : {query, top_k: Number($('#top-k').value), rerank: $('#rerank').checked, source_id: scope.value};
  const started = performance.now();
  $('#empty-state').hidden = true; $('#result').hidden = true; $('#error').hidden = true; $('#loading').hidden = false;
  $('#submit').disabled = true; $('#result-state').textContent = 'SEARCHING';
  try {
    const response = await fetch(demo ? '/query' : '/experimental/source-answer', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload)});
    const data = await response.json();
    if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'The request could not be completed.');
    displayAnswer(data, demo, selectedScope, started);
  } catch (error) {
    $('#error').textContent = error.message || 'Unable to connect to the service.';
    $('#error').hidden = false; $('#result-state').textContent = 'UNAVAILABLE';
  } finally { $('#loading').hidden = true; $('#submit').disabled = false; }
});
question.addEventListener('input', () => question.setCustomValidity(''));
