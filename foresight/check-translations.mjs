// Usage: node check-translations.mjs [source-directory] [translation-file]
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = fileURLToPath(new URL('.', import.meta.url));
const src = process.argv[2] ?? here;
const file = process.argv[3] ?? join(here, 'translations.json');
const ids = Array.from({ length: 24 }, (_, i) => `c${String(i + 1).padStart(2, '0')}`);
function byId(name) {
  const rows = JSON.parse(readFileSync(join(src, `${name}.json`), 'utf8'));
  assert.deepEqual(rows.map(row => row.id).sort(), ids, `${name}: unexpected source IDs`);
  return new Map(rows.map(row => [row.id, row]));
}

const [cases, a, b, truth] = ['cases', 'wish', 'context', 'truth'].map(byId);
const translations = JSON.parse(readFileSync(file, 'utf8'));
assert.deepEqual(Object.keys(translations).sort(), ids, 'Unexpected translation IDs');
const seen = new Map();
const counts = { zh: 0, en: 0 };
const han = /\p{Script=Han}/u;
let repeated = 0;
for (const id of ids) {
  const { wish, context } = cases.get(id);
  const source = { wish, context, a: a.get(id).idea, b: b.get(id).idea, followup: truth.get(id).followup };
  const row = translations[id];
  assert.deepEqual(Object.keys(row).sort(), ['a', 'b', 'context', 'followup', 'lang', 'wish'], id);
  assert.equal(row.lang, han.test(wish) ? 'en' : 'zh', `${id}.lang`);
  counts[row.lang]++;
  assert.notEqual(row.a, row.b, `${id}: identical alternatives`);
  for (const [key, original] of Object.entries(source)) {
    const label = `${id}.${key}`;
    const text = row[key];
    assert.ok(typeof text === 'string' && text.trim() && text.trim() === text, label);
    assert.ok(!/[\u0000-\u001f\ufffd]/u.test(text), label);
    assert.equal(han.test(text), row.lang === 'zh', `${label}: wrong script`);
    if (row.lang === 'en') assert.match(text, /[A-Za-z]/, label);
    for (const token of original.match(/\d+/g) ?? []) assert.ok(text.includes(token), `${label}: missing ${token}`);
    if (seen.has(original)) {
      assert.equal(text, seen.get(original), `${label}: inconsistent repeated translation`);
      repeated++;
    }
    seen.set(original, text);
  }
}
const html = readFileSync(join(src, 'index.html'), 'utf8');
const embedded = JSON.parse(html.split('const rows=')[1].split(', byId=')[0]);
assert.deepEqual(embedded.map(row => row.id), ids);
for (const item of embedded) {
  const id = item.id;
  const { wish, context } = cases.get(id);
  const { lang, ...translation } = translations[id];
  assert.deepEqual(item[lang], translation, id);
  assert.deepEqual(item[lang === 'zh' ? 'en' : 'zh'], {
    wish, context, a: a.get(id).idea, b: b.get(id).idea, followup: truth.get(id).followup
  }, id);
  assert.deepEqual([item.a, item.b, item.answer], [a.get(id).next, b.get(id).next, truth.get(id).next]);
}
console.log(`PASS ${ids.length} IDs, zh=${counts.zh}, en=${counts.en}, ${seen.size + repeated} fields, ${repeated} repeats`);
