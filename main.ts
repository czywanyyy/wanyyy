import { mkdirSync, writeFileSync } from 'fs';

const parts = [
  "hi. it's me, your mug.",
  "i've been empty since 2:47",
  "and i'm now just a ceramic paperweight with dreams.",
  "refill me and i'll pretend this meeting is interesting.",
];

mkdirSync('/output', { recursive: true });
writeFileSync('/output/entry.txt', parts.join(' ') + '\n');
