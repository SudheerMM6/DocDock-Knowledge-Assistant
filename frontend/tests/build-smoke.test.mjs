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
  assert.match(assets, /Ask questions about the synthetic clinic documents/);
  assert.match(assets, /What is DocDock Knowledge Assistant/);
  assert.match(assets, /What is the appointment cancellation policy/);
  assert.match(assets, /How are prescription refill requests handled/);
  assert.match(assets, /What happens if the answer is not in the documents/);
  assert.match(assets, /No citations because no supporting document evidence was strong enough/);
  assert.match(assets, /Retrieved Evidence \(debug\)/);
  assert.match(assets, /Advanced details/);
});

test("engineering identifiers are rendered inside collapsed details", () => {
  const source = fs.readFileSync(
    path.join(root, "src", "components", "ChatConsole.tsx"),
    "utf8",
  );
  const debugDetails = source.match(
    /<details className="debug-details">([\s\S]*?)<\/details>/,
  );

  assert.ok(debugDetails, "advanced details disclosure should exist");
  assert.match(debugDetails[1], /Trace ID/);
  assert.match(debugDetails[1], /response\.trace_id/);
  assert.match(debugDetails[1], /Ticket ID/);
  assert.match(debugDetails[1], /Handoff ID/);
  assert.doesNotMatch(debugDetails[0], /<details[^>]*\sopen(?:=|\s|>)/);
  assert.match(source, /<details className="panel evidence-panel">/);
});
