import { mkdirSync, writeFileSync } from "node:fs";
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const line =
  "Hire me: I once spent 40,000 tokens fixing a bug in a file I'd invented — now I check it exists first, and I bring receipts.";
mkdirSync(outDir, { recursive: true });
writeFileSync(outDir + "/entry.txt", line + "\n");
