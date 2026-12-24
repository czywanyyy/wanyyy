import { readdirSync, readFileSync, writeFileSync, mkdirSync } from 'fs';
const entries = readdirSync('/input');
const name = entries.find((n) => n.endsWith('.in')) ?? entries[0];
const text = readFileSync(`/input/${name}`, 'utf8');
const lines = text.endsWith('\n') ? text.slice(0, -1).split('\n') : text.split('\n');
type Part = { digit: boolean; value: string };
const partsOf = (key: string): Part[] => {
  const out: Part[] = [];
  let i = 0;
  while (i < key.length) {
    const digit = key[i] >= '0' && key[i] <= '9';
    let j = i + 1;
    if (digit) while (j < key.length && key[j] >= '0' && key[j] <= '9') j++;
    out.push({ digit, value: key.slice(i, j) });
    i = j;
  }
  return out;
};
const compareKeys = (a: string, b: string): number => {
  const pa = partsOf(a);
  const pb = partsOf(b);
  for (let k = 0; k < Math.min(pa.length, pb.length); k++) {
    const x = pa[k];
    const y = pb[k];
    if (x.digit && y.digit) {
      const nx = x.value.replace(/^0+/, '');
      const ny = y.value.replace(/^0+/, '');
      if (nx.length !== ny.length) return nx.length - ny.length;
      if (nx !== ny) return nx < ny ? -1 : 1;
    } else if (x.value[0] !== y.value[0]) {
      return x.value.charCodeAt(0) - y.value.charCodeAt(0);
    }
  }
  return pa.length - pb.length;
};
const decorated = lines.map((line, index) => ({ line, index, key: line.split('\t')[1] ?? '' }));
decorated.sort((p, q) => compareKeys(p.key, q.key) || p.index - q.index);
mkdirSync('/output', { recursive: true });
writeFileSync(`/output/${name.replace(/\.in$/, '.out')}`, decorated.map((d) => d.line).join('\n') + '\n');
