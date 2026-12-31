/**
 * jsdom tests for js/identity_forge_picker.js and the button that opens it.
 *
 * Two claims matter most. The picker only ever sets the `character` widget, so
 * it cannot change what a workflow saves. And the button that opens it is one
 * more entry in `node.widgets`, which is exactly the thing that shifted saved
 * values in the past -- so a workflow saved before the button must still load.
 */
import { test } from "node:test";
import assert from "node:assert/strict";

import { installDom, resetDom } from "./dom.mjs";
import { __getExtension } from "./stubs/app.js";
import { createNode } from "./fake_node.mjs";

installDom();

await import("../../js/identity_forge_cosplayer.js");
const { filterRoster, openPicker, selectBeast } =
  await import("../../js/identity_forge_picker.js");
const ext = __getExtension("identity_forge.cosplayer.ui");

const BUTTON = "Browse canon beasts…";
const widgetNamed = (node, name) => node.widgets.find((w) => w.name === name);
const names = (beasts) => beasts.map((b) => b.name);
const cards = () => [...document.querySelectorAll(".if-picker-card")];
const type = (input, text) => {
  input.value = text;
  input.oninput();
};
const press = (key, target = document.body) =>
  target.dispatchEvent(new window.KeyboardEvent("keydown", { key, bubbles: true }));

test("search matches whole-word starts across name, species, book and garb", () => {
  assert.equal(filterRoster("").length, 158);
  assert.deepEqual(names(filterRoster("matthias")), ["Matthias"]);
  assert.ok(names(filterRoster("badger")).includes("Constance"));
  assert.ok(filterRoster("habit").length > 3, "costume text is searchable");
  // "rat" must not find a beast only because some word contains it.
  for (const beast of filterRoster("rat")) {
    assert.match(Object.values(beast).join(" ").toLowerCase(), /(^|[^a-z0-9])rat/);
  }
  assert.ok(filterRoster("rat").length < filterRoster("a").length);
  assert.deepEqual(filterRoster("zzzz"), []);
});

test("filters combine with the search", () => {
  const mice = filterRoster("", { species: "mouse" });
  assert.ok(mice.length > 5 && mice.every((b) => b.species === "mouse"));
  const narrowed = filterRoster("", { species: "mouse", book: "Redwall", gender: "Male" });
  assert.ok(names(narrowed).includes("Matthias"));
  assert.ok(narrowed.every((b) => b.book === "Redwall" && b.gender === "Male"));
});

test("the button is the last widget and does not serialize", async () => {
  const node = await createNode(ext, "IdentityForgeCosplayer");
  const last = node.widgets.at(-1);
  assert.equal(last.name, BUTTON);
  assert.equal(last.type, "button");
  assert.equal(last.options.serialize, false);
});

test("a workflow saved before the button keeps every value", async () => {
  // LiteGraph's own configure, standing in: record what it would be handed.
  let seen = null;
  class FakeType { configure(info) { seen = info.widgets_values; } }
  await ext.beforeRegisterNodeDef(FakeType, { name: "IdentityForgeCosplayer" });
  const node = await createNode(ext, "IdentityForgeCosplayer");
  const before = node.widgets.filter((w) => w.name !== BUTTON);
  const saved = before.map((w, i) => `saved-${i}`);
  FakeType.prototype.configure.call(node, { widgets_values: saved });
  assert.equal(seen.length, node.widgets.length);
  assert.deepEqual(seen.slice(0, saved.length), saved, "no saved value may move");
  assert.equal(seen.at(-1), null, "the button's slot is padded with null");
});

test("opening lists every beast and marks the current one", async () => {
  resetDom();
  const node = await createNode(ext, "IdentityForgeCosplayer");
  widgetNamed(node, "character").value = "Constance";
  widgetNamed(node, BUTTON).callback();
  assert.equal(cards().length, 158);
  assert.equal(document.querySelector('[aria-current="true"]').dataset.name, "Constance");
  assert.equal(document.querySelector(".if-picker-count").textContent, "158 of 158");
  press("Escape");
  assert.equal(document.querySelector(".if-picker"), null);
});

test("clicking a card selects the beast and closes", async () => {
  resetDom();
  const node = await createNode(ext, "IdentityForgeCosplayer");
  const character = widgetNamed(node, "character");
  let called = null;
  character.callback = (value) => { called = value; };
  const dialog = openPicker(node);
  type(dialog.querySelector("input"), "cluny");
  assert.deepEqual(cards().map((c) => c.dataset.name), ["Cluny the Scourge"]);
  cards()[0].click();
  assert.equal(character.value, "Cluny the Scourge");
  assert.equal(called, "Cluny the Scourge", "the widget's own callback must run");
  assert.equal(document.querySelector(".if-picker"), null);
});

test("Enter in the search box picks the first match", async () => {
  resetDom();
  const node = await createNode(ext, "IdentityForgeCosplayer");
  const search = openPicker(node).querySelector("input");
  type(search, "martin warrior");
  press("Enter", search);
  // Other beasts mention Martin in their garb; the one NAMED so comes first.
  assert.equal(widgetNamed(node, "character").value, "Martin the Warrior");
});

test("no match says so instead of showing an empty box", async () => {
  resetDom();
  const node = await createNode(ext, "IdentityForgeCosplayer");
  const dialog = openPicker(node);
  type(dialog.querySelector("input"), "zzzz");
  assert.equal(cards().length, 0);
  assert.ok(dialog.querySelector(".if-picker-empty"));
  press("Escape");
});

test("picking a beast outside the book filter clears the filter", async () => {
  resetDom();
  const node = await createNode(ext, "IdentityForgeCosplayer");
  const filter = widgetNamed(node, "franchise_filter");
  const character = widgetNamed(node, "character");
  filter.value = "Mossflower";
  filter.callback("Mossflower");
  assert.ok(!character.options.values.includes("Matthias"));
  selectBeast(node, "Matthias");
  assert.equal(filter.value, "Any");
  assert.ok(character.options.values.includes("Matthias"));
  assert.equal(character.value, "Matthias");
  // A beast inside the filter leaves it alone.
  filter.value = "Redwall";
  filter.callback("Redwall");
  selectBeast(node, "Constance");
  assert.equal(filter.value, "Redwall");
});

test("keys typed in the picker do not reach the canvas", async () => {
  resetDom();
  const node = await createNode(ext, "IdentityForgeCosplayer");
  const search = openPicker(node).querySelector("input");
  let leaked = 0;
  const listener = () => { leaked += 1; };
  document.body.addEventListener("keydown", listener);
  press("Delete", search);
  document.body.removeEventListener("keydown", listener);
  assert.equal(leaked, 0);
  press("Escape");
});
