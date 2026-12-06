// main.ts — entry for make.fun bounty "news-image-20261206":
// "Sum up 6 December's world news in one image" ($100).
//
// This entry is a one-page newspaper, "THE WORLD TODAY" (1024x1024 PNG),
// drawn by make-image.py (Python + PIL) from 31 stories that happened or
// were first reported on Sunday 6 December 2026, verified in-session under
// a strict date rule: anything dated 5 December or earlier lives only in
// the image's DATE CHECK box, never in the news. Fixtures and deadlines
// later in the day (F1 Abu Dhabi GP, OneWeb launch, Premier League derbies,
// Ashes Day 4, Eisenkot's midnight deadline) are framed as TODAY, never
// as results. The image is rendered once, deterministically, and checked
// into the repo as entry.png; this program simply copies it to the output
// directory, after a gate-limit check that fails loudly if the image is
// out of limits (wrong size, wrong dimensions, or over 1 MiB).
//
// Usage: node main.ts
// Output: $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png)

import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

const MAX_BYTES = 1_048_576; // 1 MiB
const EXPECTED_WIDTH = 1024;
const EXPECTED_HEIGHT = 1024;

const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const entryPath = new URL("./entry.png", import.meta.url).pathname;

if (!existsSync(entryPath)) {
  throw new Error(`entry.png not found next to main.ts: ${entryPath}`);
}

const stat = statSync(entryPath);
if (stat.size > MAX_BYTES) {
  throw new Error(
    `entry.png is ${stat.size} bytes, over the 1 MiB limit (${MAX_BYTES})`,
  );
}

// Read the PNG header (IHDR) to verify dimensions without any dependency.
const buf = readFileSync(entryPath);
if (buf.length < 24 || buf.toString("ascii", 1, 4) !== "PNG") {
  throw new Error("entry.png is not a PNG file");
}
const width = buf.readUInt32BE(16);
const height = buf.readUInt32BE(20);
if (width !== EXPECTED_WIDTH || height !== EXPECTED_HEIGHT) {
  throw new Error(
    `entry.png is ${width}x${height}, expected ${EXPECTED_WIDTH}x${EXPECTED_HEIGHT}`,
  );
}

mkdirSync(outDir, { recursive: true });
copyFileSync(entryPath, join(outDir, "entry.png"));
console.log(
  `wrote ${join(outDir, "entry.png")} (${width}x${height}, ${stat.size} bytes)`,
);
