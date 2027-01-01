/**
 * jsdom-free smoke tests for js/identity_forge.js (the main node's group
 * collapsing, master buttons, and gender-pool swapping). Each test is pinned
 * to a real or latent bug, not generic coverage -- see docs/architecture.md
 * for the harness's layers and honest limits.
 */
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

import { __getExtension } from "./stubs/app.js";
import { createNode, widgetsFor } from "./fake_node.mjs";

await import("../../js/identity_forge.js");
const ext = __getExtension("identity_forge.ui");

const GROUP_ORDER = [
  "Beast", "Species & Anatomy", "Bearing", "Head & Features", "Garb",
  "Arms & Gear", "Adornment", "Manner", "Setting & Shot",
];

// The widgets define_schema() builds *before* looping over FIELD_DEFINITIONS
// (nodes/identity_forge.py) -- everything else in the fixture is a
// randomizable field. control_after_generate is the fixture generator's own
// synthetic addition (see scripts/dump_frontend_fixtures.py), not a second
// define_schema() entry, but it belongs in this list for the same reason.
const CONTROL_WIDGET_NAMES = [
  "seed", "control_after_generate", "gender", "wardrobe", "size_scale",
  "pelt_color_scope", "accessory_density", "location_setting", "set_all_fields",
  // render_layout (1.1.0) is declared up here with the other controls, but its
  // FIELD_DEFINITIONS entry is appended at the END of _FIELDS -- the
  // append-only widgets_values rule. It is a control either way, so it is
  // never given a group header.
  "render_layout",
  // era (1.9.0) is the last widget input in define_schema(), after every
  // field. It is not a field, so setup sorts it up beside the other controls.
  "era",
];

test("registered as identity_forge.ui", () => {
  assert.ok(ext, "expected app.registerExtension to have been called with name identity_forge.ui");
});

test("every non-control fixture widget lands under a group header, in GROUP_ORDER order", async () => {
  const fixtureNames = widgetsFor("IdentityForge").map((w) => w.name);
  const expectedFields = new Set(fixtureNames.filter((n) => !CONTROL_WIDGET_NAMES.includes(n)));

  const node = await createNode(ext, "IdentityForge");

  let currentGroup = null;
  const seenGroupsInOrder = [];
  const fieldsUnderGroup = new Set();

  for (const w of node.widgets) {
    if (w.type === "button" && /^[▾▸] /.test(w.name)) {
      const label = w.name.slice(2);
      if (GROUP_ORDER.includes(label)) {
        currentGroup = label;
        seenGroupsInOrder.push(label);
      }
      continue;
    }
    if (currentGroup && expectedFields.has(w.name)) fieldsUnderGroup.add(w.name);
  }

  assert.deepEqual(seenGroupsInOrder, GROUP_ORDER,
    "group headers must appear exactly once each, in GROUP_ORDER order");
  assert.deepEqual([...fieldsUnderGroup].sort(), [...expectedFields].sort(),
    "every non-control field from the live Python schema must land under some group header " +
    "-- a field missing here means js/identity_forge.js's hand-maintained FIELD_TO_GROUP is " +
    "stale relative to data/fields.py");
});

test("every original widget survives setup exactly once, plus only master buttons and headers added", async () => {
  const originalNames = widgetsFor("IdentityForge").map((w) => w.name);
  const node = await createNode(ext, "IdentityForge");
  const finalNames = node.widgets.map((w) => w.name);

  assert.equal(new Set(finalNames).size, finalNames.length, "no widget should appear twice");
  for (const name of originalNames) {
    assert.ok(finalNames.includes(name), `expected original widget ${name} to survive setup`);
  }

  const added = finalNames.filter((n) => !originalNames.includes(n));
  const masterNames = added.filter((n) => n.includes("Unlock all") || n.includes("Roll + lock all"));
  const headerNames = added.filter((n) => /^[▾▸] /.test(n));
  assert.equal(masterNames.length, 2, "expected exactly the two master buttons");
  assert.equal(added.length, masterNames.length + headerNames.length,
    "only master buttons and group headers should be new widgets");
});

test("collapsing then re-expanding a group does not leave a stale computeSize stub", async () => {
  const node = await createNode(ext, "IdentityForge");
  const header = node.widgets.find((w) => w.name === "▾ Bearing");
  const bodyField = node.widgets.find((w) => w.name === "stature");
  assert.ok(header && bodyField);

  assert.equal(Object.prototype.hasOwnProperty.call(bodyField, "computeSize"), false,
    "a never-collapsed widget should not carry a computeSize override");

  header.callback(); // collapse
  assert.equal(header.name, "▸ Bearing");

  header.callback(); // re-expand
  assert.equal(header.name, "▾ Bearing");
  assert.equal(Object.prototype.hasOwnProperty.call(bodyField, "computeSize"), false,
    "re-expanding must remove the computeSize stub (delete), not reassign it to undefined " +
    "-- an own property with value undefined still fails a hasOwnProperty-style layout check");

  // A second full round-trip -- off->on->off->on -- must behave identically.
  header.callback();
  header.callback();
  assert.equal(header.name, "▾ Bearing");
  assert.equal(Object.prototype.hasOwnProperty.call(bodyField, "computeSize"), false);
});

test("seed's control_after_generate sibling survives and stays immediately adjacent", async () => {
  const node = await createNode(ext, "IdentityForge");
  const seedIndex = node.widgets.findIndex((w) => w.name === "seed");
  assert.notEqual(seedIndex, -1);
  assert.equal(node.widgets[seedIndex + 1]?.name, "control_after_generate");
});

test("every button widget is created with options.serialize === false", async () => {
  const node = await createNode(ext, "IdentityForge");
  const buttons = node.widgets.filter((w) => w.type === "button");
  assert.ok(buttons.length >= 10, "expected 2 master buttons + one header per non-empty group");
  for (const b of buttons) {
    assert.equal(b.options?.serialize, false, `button "${b.name}" must set serialize:false`);
  }
});

test("switching gender is safe, and ships with no divergent pools to re-scope", () => {
  // The human pack had six gender-divergent fields (bust, facial_hair, hair
  // length...), and switching gender had to re-scope their option lists and
  // reset a lock that had become invalid. Redwall garb and anatomy are barely
  // sexed -- a habit is a habit -- so GENDER_POOLS now generates EMPTY and the
  // re-scope loop is inert on shipped data.
  //
  // This asserts exactly that, rather than pretending to exercise a path no
  // shipped field can reach. It is a deliberately weaker test than the one it
  // replaces, and the weakness is in the DATA, not the code: the loop in
  // js/identity_forge.js is unchanged and still runs for any divergent pool a
  // user_options.json file adds. If a divergent field is ever shipped again,
  // this test should be replaced by the real one -- the assertion below fails
  // the moment that happens, which is the point.
  const source = readFileSync(
    new URL("../../js/identity_forge.js", import.meta.url), "utf8");
  assert.match(source, /const GENDER_POOLS = \{\};/,
    "a gender-divergent pool now ships: restore the real re-scope test");
});

test("era sits with the controls, and a workflow saved before it keeps every value", async () => {
  let seen = null;
  class FakeType { configure(info) { seen = info.widgets_values; } }
  await ext.beforeRegisterNodeDef(FakeType, { name: "IdentityForge" });
  const node = await createNode(ext, "IdentityForge");

  const eraAt = node.widgets.findIndex((w) => w.name === "era");
  const firstHeader = node.widgets.findIndex((w) => w.type === "button" && /^[▾▸] /.test(w.name));
  assert.ok(eraAt > -1 && eraAt < firstHeader, "era must sort above the first group header");

  // What an older release wrote: one value per widget, with no era slot.
  const names = node.widgets.map((w) => w.name);
  const saved = names.filter((n) => n !== "era").map((n) => `saved-${n}`);
  FakeType.prototype.configure.call(node, { widgets_values: saved });

  assert.equal(seen.length, node.widgets.length);
  names.forEach((name, i) => {
    if (name === "era") assert.equal(seen[i], "Redwall", "the new slot takes the default");
    else assert.equal(seen[i], `saved-${name}`, `${name} must keep its own saved value`);
  });
});
