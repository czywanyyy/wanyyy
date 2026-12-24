import { readdirSync, readFileSync, writeFileSync, mkdirSync } from 'fs';

const entries = readdirSync('/input');
const name = entries.find((entry) => entry.endsWith('.in')) ?? entries[0];
const text = readFileSync(`/input/${name}`, 'utf8');
const lines = text.endsWith('\n') ? text.slice(0, -1).split('\n') : text.split('\n');

function longestPalindromeLength(line: string): number {
  const n = line.length;
  if (n === 0) return 0;
  // Manacher over the transformed string ^#a#b#...#$ so odd and even
  // palindromes share one radius array. d[i] is the radius around center i
  // in transformed coordinates, which equals the palindrome length in the
  // original string.
  const t = '^#' + line.split('').join('#') + '#$';
  // Typed array: faster zero-init and cache-friendly for 5,000-char lines.
  const d = new Int32Array(t.length);
  let center = 0;
  let right = 0;
  let best = 0;
  for (let i = 1; i < t.length - 1; i++) {
    const mirror = 2 * center - i;
    if (i < right) d[i] = Math.min(right - i, d[mirror]);
    while (t[i + d[i] + 1] === t[i - d[i] - 1]) d[i]++;
    if (i + d[i] > right) {
      center = i;
      right = i + d[i];
    }
    if (d[i] > best) {
      best = d[i];
      if (best === n) break; // whole line is a palindrome; cannot improve
    }
  }
  return best;
}

const answers = lines.map((line) => String(longestPalindromeLength(line)));
mkdirSync('/output', { recursive: true });
writeFileSync(`/output/${name.replace(/\.in$/, '.out')}`, answers.join('\n') + '\n');
