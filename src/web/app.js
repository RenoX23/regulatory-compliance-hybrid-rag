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
  'all': ['What is the cooling-off period for a digital loan?', 'What information belongs in the structured digital database?'],
  'rbi-nbfc-credit-2026': ['What is the cooling-off period for a digital loan?', 'What is the limit on a default loss guarantee?'],
  'rbi-commercial-bank-credit-2026': ['What is the minimum cooling-off period for a bank digital loan?', 'Which portal receives digital lending app reports?'],
  'sebi-surveillance-2026': ['When does the trading window restriction period end for financial results?', 'Who is restricted during a trading window closure?'],
  'sebi-pit-regulations-2025': ['What is unpublished price sensitive information?', 'When must the trading window be closed?'],
  'sebi-pit-faq-2026': ['What information should be maintained in a structured digital database?', 'Who must maintain a structured digital database?'],
  'rbi-nbfc-faq-2026': ['What is a non-banking financial company?', 'How can a borrower verify a digital lending app?'],
  'rbi-floating-loan-faq-2025': ['Which loans are covered by the floating interest rate reset guidance?', 'How should a borrower be informed of a rate reset?'],
  'rbi-financial-awareness-2024': ['What should a borrower review before taking a digital loan?', 'How can a borrower raise a grievance about digital lending?'],
  'demo-all': ['What is the notice period for cheque dishonour under Section 138?', 'When must the trading window be closed?'],
  'demo-RBI': ['What is the Net Owned Fund requirement for NBFC registration?', 'What is the cooling-off period for digital lending?'],
  'demo-SEBI': ['When must the trading window be closed?', 'What are the rules on unpublished price sensitive information?'],
  'demo-STATUTORY': ['What is the notice period for cheque dishonour under Section 138?', 'What are the penalties for cheque dishonour?']
};

function isDemo() { return scope.value.startsWith('demo-'); }
function safeUrl(value) {
  try { const url = new URL(value); return ['https:', 'http:'].includes(url.protocol) ? url.href : null; }
  catch { return null; }
}
function refreshScope() {
  $('#provider').hidden = !isDemo();
  $('#official-provider').hidden = isDemo();
  $('#scope-note').textContent = isDemo()
    ? 'Project-generated demonstration collection'
    : scope.value === 'all'
      ? 'Eight official snapshots · Up to 10 passages can improve cross-document coverage and increase model usage.'
      : 'Official source snapshot';
  const container = $('#examples');
  container.replaceChildren();
  for (const item of examples[scope.value]) {
    const button = document.createElement('button');
    button.type = 'button'; button.className = 'example'; button.textContent = item;
    button.addEventListener('click', () => {
      $('.nav-link[data-view="research"]').click();
      question.value = item;
      question.setCustomValidity('');
      question.focus();
    });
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

function catalogTable(title, headings, rows, filterable = false) {
  const section = document.createElement('section');
  section.className = 'panel catalog';
  const heading = document.createElement('h2');
  heading.textContent = title;
  section.append(heading);
  const wrapper = document.createElement('div');
  wrapper.className = 'table-wrap';
  wrapper.tabIndex = 0;
  wrapper.setAttribute('role', 'region');
  wrapper.setAttribute('aria-label', title);
  const table = document.createElement('table');
  const header = table.createTHead().insertRow();
  headings.forEach(label => {
    const cell = document.createElement('th');
    cell.scope = 'col';
    cell.textContent = label;
    header.append(cell);
  });
  const body = table.createTBody();
  const entries = rows.map(values => {
    const row = body.insertRow();
    values.forEach(value => {
      const cell = row.insertCell();
      if (value instanceof Node) cell.append(value);
      else cell.textContent = value ?? '—';
    });
    return {row, text: row.textContent.toLowerCase()};
  });
  if (filterable) {
    const filter = document.createElement('input');
    filter.type = 'search';
    filter.className = 'filter-input';
    filter.placeholder = 'Search by title, regulator or reference';
    filter.setAttribute('aria-label', 'Filter demonstration documents');
    const count = document.createElement('p');
    count.setAttribute('role', 'status');
    const update = () => {
      const term = filter.value.trim().toLowerCase();
      let visible = 0;
      for (const {row, text} of entries) {
        row.hidden = !text.includes(term);
        if (!row.hidden) visible += 1;
      }
      count.textContent = `${visible} of ${entries.length} documents`;
    };
    filter.addEventListener('input', update);
    update();
    section.append(filter, count);
  }
  wrapper.append(table);
  section.append(wrapper);
  return section;
}

$('#engine-link').addEventListener('click', () => {
  $('.nav-link[data-view="architecture"]').click();
  $('#architecture-title').focus();
});

async function loadSources() {
  const list = $('#source-list');
  if (list.dataset.state) return;
  list.dataset.state = 'loading';
  try {
    const [official, demo] = await Promise.all(['/experimental/sources', '/corpus/demo'].map(async path => {
      const response = await fetch(path);
      if (!response.ok) throw new Error('The source catalog is temporarily unavailable.');
      return response.json();
    }));
    const officialRows = official.sources.map(source => {
      const url = safeUrl(source.source_url);
      const link = document.createElement(url ? 'a' : 'span');
      link.textContent = source.title;
      if (url) { link.href = url; link.target = '_blank'; link.rel = 'noopener noreferrer'; }
      return [link, source.issuer, source.document_updated, source.pages, source.status_note];
    });
    const demoRows = demo.documents.map(doc => [doc.regulator, doc.title, doc.circular_number, doc.issue_date, doc.subject]);
    list.replaceChildren(
      catalogTable('Official snapshots', ['Document', 'Issuer', 'Updated', 'Pages', 'Version notes'], officialRows),
      catalogTable('Demonstration documents · generated summaries', ['Regulator', 'Title', 'Reference', 'Date', 'Subject'], demoRows, true)
    );
    list.dataset.state = 'loaded';
  } catch (error) {
    list.textContent = error.message;
    delete list.dataset.state;
  }
}

function addEvidence(passages, demo) {
  const container = $('#evidence'); container.replaceChildren();
  if (!passages.length) { container.textContent = 'No passages were returned.'; return; }
  passages.forEach((passage, i) => {
    const metadata = demo ? passage.metadata : passage;
    const details = document.createElement('details'); details.className = 'passage';
    details.open = i === 0;
    const summary = document.createElement('summary');
    const reference = demo ? String(i + 1).padStart(2, '0') : `S${i + 1}`;
    summary.textContent = `${reference} · ${metadata.title || 'Source passage'} · page ${metadata.page_number}`;
    const body = document.createElement('p'); body.textContent = demo ? passage.content : passage.text;
    const context = document.createElement('p');
    context.className = 'metadata';
    context.textContent = demo
      ? [metadata.section_number, metadata.clause_number, metadata.circular_number].filter(Boolean).join(' · ')
      : [metadata.source_id, metadata.version_status].filter(Boolean).join(' · ');
    details.append(summary, context, body);
    const url = !demo && safeUrl(passage.source_page_url);
    if (url) { const link = document.createElement('a'); link.href = url; link.target = '_blank'; link.rel = 'noopener noreferrer'; link.textContent = 'Open original page ↗'; details.append(link); }
    container.append(details);
  });
}

function displayAnswer(data, demo, selectedScope, started, reranked, searchOnly) {
  const answer = $('#answer'); answer.replaceChildren();
  let text = searchOnly ? 'Browse the retrieved passages for this question.' :
    data.answer?.replace(/^INSUFFICIENT_(?:REGULATORY_)?EVIDENCE.*$/s, 'The selected passages did not support an answer.') || 'No answer was returned.';
  text = text.split('\n').map(line => {
    if (!line.trim().startsWith('|')) return line;
    if (/^\s*\|[\s|:-]+\|\s*$/.test(line)) return '';
    return line.trim().replace(/^\||\|$/g, '').split('|').map(cell => cell.trim()).join(' · ');
  }).join('\n');
  text.replace(/^#{1,3}\s+/gm, '').split(/(\*\*[^*]+\*\*|\*[^*\n]+\*)/g).forEach((part, index) => {
    if (index % 2 === 0) {
      answer.append(document.createTextNode(part));
      return;
    }
    const bold = part.startsWith('**');
    const emphasis = document.createElement(bold ? 'strong' : 'em');
    emphasis.textContent = bold ? part.slice(2, -2) : part.slice(1, -1);
    answer.append(emphasis);
  });
  $('#result-source').textContent = selectedScope;
  const latency = demo ? data.latency_breakdown_ms?.total_pipeline_ms : data.latency_ms?.total;
  $('#result-time').textContent = `${((latency ?? (performance.now() - started)) / 1000).toFixed(1)}s`;
  const count = data.citations?.length ?? 0;
  $('#result-state').textContent = searchOnly ? 'Passages only' : count ? `Citations matched: ${count}` : 'Review required';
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
  const passages = demo ? data.retrieved_chunks : searchOnly ? data.results : data.retrieved_passages;
  addEvidence(passages || [], demo);
  const details = $('#retrieval-details');
  details.replaceChildren();
  const timing = data.latency_breakdown_ms || data.latency_ms || {};
  const rows = [
    ['Method', reranked ? 'Hybrid + reranking' : 'Hybrid'],
    ['Passages returned', passages?.length || 0],
    ['Dense search', timing.dense_retrieval_ms],
    ['BM25', timing.sparse_retrieval_ms],
    ['Rank fusion', timing.rrf_fusion_ms],
    ['Retrieval', timing.retrieval],
    ['Reranking', reranked ? timing.reranking_ms : undefined],
    ['Generation', timing.generation_ms ?? timing.generation]
  ];
  if (demo && reranked && passages?.length) rows.push(['Top reranker score', data.confidence_score?.toFixed(3)]);
  for (const [label, value] of rows) {
    if (value === undefined) continue;
    const item = document.createElement('div');
    const term = document.createElement('dt');
    const description = document.createElement('dd');
    term.textContent = label;
    description.textContent = typeof value === 'number' && label !== 'Passages returned' ? `${value.toFixed(1)} ms` : value;
    item.append(term, description);
    details.append(item);
  }
  $('#result').hidden = false;
}

$('#query-form').addEventListener('submit', async event => {
  event.preventDefault();
  const query = question.value.trim();
  if (query.length < 3) { question.setCustomValidity('Please enter at least three characters.'); question.reportValidity(); return; }
  question.setCustomValidity('');
  const demo = isDemo();
  const searchOnly = !demo && $('#official-provider').value === 'search';
  const reranked = $('#rerank').checked;
  const collection = scope.selectedOptions[0].textContent;
  const selectedScope = demo ? `Demo · ${collection}` : collection;
  const payload = demo
    ? {query, top_k: Number($('#top-k').value), enable_reranking: reranked, provider: $('#provider').value || null, regulator_filter: scope.value === 'demo-all' ? null : scope.value.slice(5)}
    : {query, top_k: Number($('#top-k').value), rerank: reranked, source_id: scope.value};
  const started = performance.now();
  $('#empty-state').hidden = true; $('#result').hidden = true; $('#error').hidden = true; $('#loading').hidden = false;
  $('#submit').disabled = true; $('#result-state').textContent = 'SEARCHING';
  try {
    const path = demo ? '/query' : searchOnly ? '/experimental/source-search' : '/experimental/source-answer';
    const response = await fetch(path, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload)});
    const data = await response.json();
    if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'The request could not be completed.');
    displayAnswer(data, demo, selectedScope, started, reranked, searchOnly);
  } catch (error) {
    $('#error').textContent = error.message || 'Unable to connect to the service.';
    $('#error').hidden = false; $('#result-state').textContent = 'UNAVAILABLE';
  } finally { $('#loading').hidden = true; $('#submit').disabled = false; }
});
question.addEventListener('input', () => question.setCustomValidity(''));
