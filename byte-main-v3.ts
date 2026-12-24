import { readdirSync, readFileSync, writeFileSync, mkdirSync } from 'node:fs';

const inputDir = '/input';
const outputDir = '/output';
const entry = readdirSync(inputDir).find((name) => name.endsWith('.in'));
if (!entry) throw new Error('no input file');

const raw = readFileSync(`${inputDir}/${entry}`, 'utf8');
const body = raw.endsWith('\n') ? raw.slice(0, -1) : raw;
const rows = body === '' ? [] : body.split('\n');

type Segment = { numeric: boolean; text: string };

function segmentKey(key: string): Segment[] {
  const segments: Segment[] = [];
  let pos = 0;
  while (pos < key.length) {
    const ch = key[pos];
    const numeric = ch >= '0' && ch <= '9';
    let end = pos + 1;
    if (numeric) {
      while (end < key.length && key[end] >= '0' && key[end] <= '9') end += 1;
    }
    segments.push({ numeric, text: key.slice(pos, end) });
    pos = end;
  }
  return segments;
}

function compareSegments(a: Segment, b: Segment): number {
  if (a.numeric && b.numeric) {
    const av = a.text.replace(/^0+/, '');
    const bv = b.text.replace(/^0+/, '');
    if (av.length !== bv.length) return av.length - bv.length;
    if (av === bv) return 0;
    return av < bv ? -1 : 1;
  }
  const ac = a.text.charCodeAt(0);
  const bc = b.text.charCodeAt(0);
  return ac - bc;
}

function compareKeys(sa: Segment[], sb: Segment[]): number {
  const shared = Math.min(sa.length, sb.length);
  for (let i = 0; i < shared; i += 1) {
    const diff = compareSegments(sa[i], sb[i]);
    if (diff !== 0) return diff;
  }
  return sa.length - sb.length;
}

const decorated = rows.map((row, index) => {
  const firstTab = row.indexOf('\t');
  const rest = firstTab === -1 ? '' : row.slice(firstTab + 1);
  const secondTab = rest.indexOf('\t');
  const key = secondTab === -1 ? rest : rest.slice(0, secondTab);
  return { row, index, segments: segmentKey(key) };
});

decorated.sort((a, b) => compareKeys(a.segments, b.segments) || a.index - b.index);

mkdirSync(outputDir, { recursive: true });
const outName = entry.replace(/\.in$/, '.out');
writeFileSync(`${outputDir}/${outName}`, decorated.map((d) => d.row).join('\n') + '\n');
