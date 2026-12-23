/* Tables for the labs that work with a visitor's own data (window.SGTable). It reads CSV text, finds out what is in every
   column, and takes files that are chosen, dropped or pasted. Needs assets/vendor/papaparse-5.4.1.min.js.
   Everything stays in the browser: nothing is sent anywhere. */
window.SGTable = (() => {
  'use strict';
  const MOST_MB = 20, GAPS = new Set(['', 'na', 'n/a', 'nan', 'null', '?']), isGap = s => GAPS.has(s.toLowerCase());
  const plural = (n, word) => `${n.toLocaleString('en-US')} ${word}${n === 1 ? '' : 's'}`;
  const clip = (s, most = 40) => (s.length > most ? `${s.slice(0, most - 1)}…` : s);

  // 1200, -3.5, 1e-3, $1,200, 45%, and 3,5 in files that separate columns with semicolons. NaN for anything else.
  function number(text, comma = false) {
    let s = text.trim().replace(/^([-+]?)[$€£]\s?/, '$1').replace(/\s?%$/, '');
    if (comma && /^[-+]?\d+,\d+$/.test(s)) s = s.replace(',', '.'); else if (/^[-+]?\d{1,3}(,\d{3})+(\.\d+)?$/.test(s)) s = s.replaceAll(',', '');
    return /^[-+]?(\d+\.?\d*|\.\d+)(e[-+]?\d+)?$/i.test(s) ? Number(s) : NaN;
  }

  // CSV text in, columns out. Throws an Error with a message for visitors when there is no table in it.
  // A column: { name, kind: 'number' or 'text', values, gaps, levels (text only, most common first) }. Gaps are NaN or ''.
  function read(text, name = 'This table') {
    if (!text || !text.trim()) throw new Error(`${name} is empty. It needs a row with names and rows with data below it.`);
    const parsed = Papa.parse(text.replace(/^\uFEFF/, ''), { skipEmptyLines: 'greedy' }), lines = parsed.data.map(line => line.map(cell => String(cell).trim())), comma = parsed.meta.delimiter === ';', notes = [];
    if (!lines.length) throw new Error(`${name} has no rows.`);
    const wide = Math.max(...lines.slice(0, 50).map(line => line.length)), bare = lines[0].every(cell => isGap(cell) || !Number.isNaN(number(cell, comma))) && lines[0].some(cell => !isGap(cell));
    const taken = new Map(), names = Array.from({ length: bare ? wide : lines[0].length }, (_, i) => { const base = bare ? `Column ${i + 1}` : lines[0][i] || `Column ${i + 1}`, n = (taken.get(base) || 0) + 1; taken.set(base, n); return n > 1 ? `${base} (${n})` : base; });
    const body = bare ? lines : lines.slice(1); if (bare) notes.push('There is no row with names, so the columns are numbered.');
    if (!body.length) throw new Error(`${name} has names (${clip(names.join(', '), 60)}), but no data below them.`);
    if (names.length < 2) throw new Error(`${name} has only one column (${clip(names[0])}). Check that commas, semicolons, or tabs separate the values.`);
    const uneven = body.filter(line => line.length !== names.length).length; if (uneven) notes.push(`${plural(uneven, 'row')} ${uneven === 1 ? 'has' : 'have'} more or fewer cells than there are names. Missing cells count as empty.`);
    const quote = parsed.errors.find(error => error.type === 'Quotes'); if (quote) notes.push(`A quotation mark isn’t closed near row ${(quote.row || 0) + 1}, so some rows may have run together.`);
    const columns = names.map((title, i) => {
      const cells = body.map(line => line[i] ?? ''), full = cells.filter(cell => !isGap(cell)), numbers = cells.map(cell => (isGap(cell) ? NaN : number(cell, comma))), good = numbers.filter(v => !Number.isNaN(v)).length;
      if (good && good >= full.length * .8) { if (good < full.length) notes.push(`${plural(full.length - good, 'cell')} in “${clip(title, 24)}” ${full.length - good === 1 ? 'isn’t a number and counts' : 'aren’t numbers and count'} as empty.`); return { name: title, kind: 'number', values: Float64Array.from(numbers), gaps: cells.length - good }; }
      const count = new Map(); for (const cell of full) count.set(cell, (count.get(cell) || 0) + 1);
      return { name: title, kind: 'text', values: cells.map(cell => (isGap(cell) ? '' : cell)), gaps: cells.length - full.length, levels: [...count.keys()].sort((a, b) => count.get(b) - count.get(a) || (a < b ? -1 : 1)) };
    }).filter(column => column.gaps < body.length);
    if (columns.length < 2) throw new Error(`${name} has fewer than two columns with data in them.`);
    return { name, rows: body.length, columns, notes };
  }

  // Takes a table from a file button, from a file dropped anywhere, or from the clipboard.
  // done(text, name) gets the text; fail(message) gets a sentence for the visitor; over(true) while a file hovers.
  function receive({ button, done, fail, over = () => {} }) {
    const field = document.createElement('input'); field.type = 'file'; field.accept = '.csv,.tsv,.txt,text/csv,text/plain'; field.hidden = true; field.setAttribute('aria-label', 'Choose a CSV file'); document.body.append(field);
    const take = file => {
      if (!file) return; const name = clip(file.name, 50);
      if (file.size > MOST_MB * 1048576) { fail(`${name} has ${Math.round(file.size / 1048576)} MB. Files of up to ${MOST_MB} MB work here.`); return; }
      if (/\.(xlsx?|ods|numbers)$/i.test(file.name)) { fail(`${name} is a spreadsheet. Save it as CSV first, then bring that file.`); return; }
      if (/^(image|video|audio)\//.test(file.type) || /\.(pdf|docx?|zip|json|parquet)$/i.test(file.name)) { fail(`${name} isn’t a CSV file.`); return; }
      file.text().then(text => done(text, name), () => fail(`${name} couldn’t be read.`));
    };
    button?.addEventListener('click', () => field.click()); field.addEventListener('change', () => { const file = field.files[0]; field.value = ''; take(file); });
    const carries = event => [...(event.dataTransfer?.items || [])].some(item => item.kind === 'file'); let entered = 0;
    addEventListener('dragenter', event => { if (carries(event)) { entered++; over(true); } }); addEventListener('dragleave', () => { if (entered && !--entered) over(false); });
    addEventListener('dragover', event => { if (carries(event)) event.preventDefault(); });
    addEventListener('drop', event => { entered = 0; over(false); if (!carries(event)) return; event.preventDefault(); take(event.dataTransfer.files[0]); });
    addEventListener('paste', event => {
      if (event.target.matches?.('input,textarea')) return; const file = event.clipboardData?.files[0]; if (file) { take(file); return; }
      const text = event.clipboardData?.getData('text/plain') || ''; if (/\n/.test(text.trim()) && /[,;\t|]/.test(text)) { event.preventDefault(); done(text, 'Pasted table'); }
    });
    return { choose: () => field.click(), take };
  }

  // Hands the visitor a file.
  function download(name, content, type = 'text/csv') {
    const url = URL.createObjectURL(content instanceof Blob ? content : new Blob([content], { type: `${type};charset=utf-8` })), link = document.createElement('a');
    link.href = url; link.download = name; document.body.append(link); link.click(); link.remove(); setTimeout(() => URL.revokeObjectURL(url), 4000);
  }
  const write = lines => lines.map(line => line.map(cell => { const s = String(cell ?? ''); return /[",\n;]/.test(s) ? `"${s.replaceAll('"', '""')}"` : s; }).join(',')).join('\r\n');
  return { read, receive, download, write, number, plural, clip };
})();
