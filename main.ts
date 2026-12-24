import { readdirSync, readFileSync, writeFileSync, mkdirSync } from 'fs';

const inputName = readdirSync('/input').find((name) => name.endsWith('.in'));
if (!inputName) throw new Error('no .in file in /input');

const raw = readFileSync('/input/' + inputName, 'utf8');
const rows = raw.length === 0 ? [] : raw.replace(/\n$/, '').split('\n');

type Token = { numeric: boolean; text: string };

function tokenize(key: string): Token[] {
  const tokens: Token[] = [];
  let i = 0;
  while (i < key.length) {
    const ch = key[i];
    if (ch >= '0' && ch <= '9') {
      let j = i + 1;
      while (j < key.length && key[j] >= '0' && key[j] <= '9') j++;
      tokens.push({ numeric: true, text: key.slice(i, j) });
      i = j;
    } else {
      tokens.push({ numeric: false, text: ch });
      i++;
    }
  }
  return tokens;
}

function compareKeys(ta: Token[], tb: Token[]): number {
  const shared = Math.min(ta.length, tb.length);
  for (let k = 0; k < shared; k++) {
    const x = ta[k];
    const y = tb[k];
    if (x.numeric && y.numeric) {
      const nx = x.text.replace(/^0+/, '');
      const ny = y.text.replace(/^0+/, '');
      if (nx.length !== ny.length) return nx.length - ny.length;
      if (nx !== ny) return nx < ny ? -1 : 1;
    } else if (x.text[0] !== y.text[0]) {
      return x.text.charCodeAt(0) - y.text.charCodeAt(0);
    }
  }
  return ta.length - tb.length;
}

const decorated = rows.map((row, index) => ({
  row,
  index,
  tokens: tokenize(row.split('\t')[1] ?? ''),
}));
decorated.sort((p, q) => compareKeys(p.tokens, q.tokens) || p.index - q.index);

mkdirSync('/output', { recursive: true });
const outputName = inputName.replace(/\.in$/, '.out');
writeFileSync('/output/' + outputName, decorated.map((d) => d.row).join('\n') + '\n');
