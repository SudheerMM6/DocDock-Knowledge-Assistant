import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import test from "node:test";

const root = path.resolve(import.meta.dirname, "..");
const dist = path.join(root, "dist");

test("production bundle contains DocDock workflows", () => {
  const index = fs.readFileSync(path.join(dist, "index.html"), "utf8");
  assert.match(index, /DocDock Knowledge Assistant/);

  const assets = fs
    .readdirSync(path.join(dist, "assets"))
    .filter((filename) => filename.endsWith(".js"))
    .map((filename) => fs.readFileSync(path.join(dist, "assets", filename), "utf8"))
    .join("\n");

  assert.match(assets, /DocDock Knowledge Assistant/);
  assert.match(assets, /Human handoffs/);
  assert.match(assets, /\/api\/handoffs/);
  assert.match(assets, /Unsent draft/);
  assert.match(assets, /No-key mode ready/);
});
