import { readdirSync, readFileSync, writeFileSync } from "node:fs";
const inDir = process.env.MAKEFUN_INPUT_DIR || "/input";
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const name = readdirSync(inDir)[0];
const buf = readFileSync(inDir + "/" + name);
let w = 0;
let pending = false;
let lineStart = true;
const len = buf.length;
for (let r = 0; r < len; r++) {
  const b = buf[r];
  if (b === 10) {
    pending = false;
    lineStart = true;
    buf[w++] = 10;
  } else if (b === 32 || b === 9) {
    if (!lineStart) pending = true;
  } else {
    if (pending) buf[w++] = 32;
    pending = false;
    lineStart = false;
    buf[w++] = b;
  }
}
writeFileSync(outDir + "/" + name.replace(/\.in$/, ".out"), buf.subarray(0, w));
