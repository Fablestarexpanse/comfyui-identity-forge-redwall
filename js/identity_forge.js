import { app } from "../../scripts/app.js";

/*
 * IdentityForge frontend extension.
 *
 * Data (GROUP_ORDER / FIELD_TO_GROUP / GENDER_POOLS) is generated from
 * data/fields.py by scripts/generate_js_data.py — do not edit the block between
 * the GENERATED DATA markers by hand; rerun that script after changing the fields
 * (CI runs it with --check, and tests/test_js_sync.py guards the same invariant).
 *
 * Features (all degrade gracefully; any failure is caught so the node still
 * works headless):
 *   - Master buttons: set every field to "Random", or lock every field to a
 *     concrete random value.
 *   - Collapsible group sections so the many widgets stay manageable.
 *   - Gender pool-swapping: changing the gender toggle restricts the
 *     gender-divergent dropdowns and resets any now-invalid lock to "Random".
 *
 * Per-field locking needs no JS: selecting a concrete value locks a field,
 * selecting "Random" unlocks it. "Random"/"None" persist through ComfyUI's
 * native widget serialization, so saved workflows round-trip unchanged.
 */

// >>> GENERATED DATA — do not edit by hand. Regenerate: python scripts/generate_js_data.py >>>
const GROUP_ORDER = ["Beast", "Species & Anatomy", "Bearing", "Head & Features", "Garb", "Arms & Gear", "Adornment", "Manner", "Setting & Shot"];
const FIELD_TO_GROUP = {
  "species": "Beast",
  "life_stage": "Beast",
  "age_seasons": "Beast",
  "allegiance": "Beast",
  "homeland": "Beast",
  "pelt_color": "Species & Anatomy",
  "pelt_pattern": "Species & Anatomy",
  "pelt_condition": "Species & Anatomy",
  "markings": "Species & Anatomy",
  "tail": "Species & Anatomy",
  "ears": "Species & Anatomy",
  "paws_claws": "Species & Anatomy",
  "build": "Bearing",
  "stature": "Bearing",
  "condition": "Bearing",
  "posture": "Bearing",
  "battle_scars": "Bearing",
  "scar_placement": "Bearing",
  "head_shape": "Head & Features",
  "muzzle": "Head & Features",
  "eye_color": "Head & Features",
  "eye_shape": "Head & Features",
  "brow": "Head & Features",
  "whiskers": "Head & Features",
  "teeth": "Head & Features",
  "jaw": "Head & Features",
  "garb_style": "Garb",
  "garb_color": "Garb",
  "garb_fabric": "Garb",
  "cloak": "Garb",
  "headgear": "Garb",
  "pawwear": "Garb",
  "girdle": "Garb",
  "weapon": "Arms & Gear",
  "sidearm": "Arms & Gear",
  "armour": "Arms & Gear",
  "shield": "Arms & Gear",
  "carried_item": "Arms & Gear",
  "medallion": "Adornment",
  "ear_rings": "Adornment",
  "arm_ring": "Adornment",
  "tail_ring": "Adornment",
  "charm": "Adornment",
  "piercings": "Adornment",
  "role": "Manner",
  "dialect": "Manner",
  "temperament": "Manner",
  "expression": "Manner",
  "location": "Setting & Shot",
  "lighting": "Setting & Shot",
  "shot_type": "Setting & Shot",
  "composition": "Setting & Shot",
  "season": "Setting & Shot",
  "mood": "Setting & Shot",
  "pose": "Setting & Shot",
  "surcoat": "Garb",
  "pawwraps": "Garb",
  "back_carried": "Arms & Gear",
  "badge": "Adornment"
};
const GENDER_POOLS = {};
// <<< GENERATED DATA <<<

function isFieldWidget(w) {
  return w && Object.prototype.hasOwnProperty.call(FIELD_TO_GROUP, w.name);
}

function setWidgetValue(node, w, value) {
  if (!w) return;
  w.value = value;
  if (typeof w.callback === "function") {
    try { w.callback(value, app.canvas, node); } catch (e) { /* ignore */ }
  }
}

function lockToRandomValue(node, w) {
  const opts = (w.options && w.options.values) || [];
  const concrete = opts.filter((o) => o !== "Random" && o !== "None");
  if (!concrete.length) return;
  const pick = concrete[Math.floor(Math.random() * concrete.length)];
  setWidgetValue(node, w, pick);
}

// --- collapse helpers (hide a widget without losing its type) -------------
function hideWidget(w) {
  if (w.__hidden) return;
  w.__hidden = true;
  w.__origType = w.type;
  w.__origComputeSize = w.computeSize;
  w.type = "if_hidden";
  w.computeSize = () => [0, -4];
}

function showWidget(w) {
  if (!w.__hidden) return;
  w.__hidden = false;
  w.type = w.__origType;
  // A widget that never had its own computeSize saved `undefined` here.
  // Reassigning `w.computeSize = undefined` still leaves it as an *own*
  // property (value undefined), which some layout checks treat differently
  // from the property being absent entirely -- delete it instead so a
  // re-expanded widget is indistinguishable from one that was never
  // collapsed.
  if (w.__origComputeSize) {
    w.computeSize = w.__origComputeSize;
  } else {
    delete w.computeSize;
  }
  w.__origType = null;
  w.__origComputeSize = null;
}

function resize(node) {
  if (typeof node.computeSize === "function") {
    const sz = node.computeSize();
    node.setSize([Math.max(node.size[0], sz[0]), sz[1]]);
  }
  node.setDirtyCanvas(true, true);
}

function setupIdentityForge(node) {
  const original = node.widgets ? node.widgets.slice() : [];
  if (!original.length) return;

  const fields = original.filter(isFieldWidget);
  const fieldSet = new Set(fields);
  // Everything that isn't a randomizable field — the seed (and its auto-added
  // control_after_generate widget) and the global controls (gender, wardrobe,
  // hair_color_scope, accessory_density, location_setting) — kept in original
  // schema order. Filtering by "not a field" (rather than a name allow-list)
  // means linked/auto widgets like control_after_generate are never dropped.
  const preFields = original.filter((w) => !fieldSet.has(w));

  // --- master buttons ---
  // "Random" on a field = randomize it each run; any concrete value = lock it.
  const allRandom = node.addWidget("button", "🎲 Unlock all (set to Random)", null, () => {
    for (const w of fields) setWidgetValue(node, w, "Random");
    resize(node);
  }, { serialize: false });

  const lockAll = node.addWidget("button", "🔒 Roll + lock all fields", null, () => {
    for (const w of fields) if (w.value === "Random") lockToRandomValue(node, w);
    resize(node);
  }, { serialize: false });

  // --- group headers + collapse ---
  const groups = new Map();
  for (const groupName of GROUP_ORDER) groups.set(groupName, []);
  for (const w of fields) {
    const g = FIELD_TO_GROUP[w.name];
    if (!groups.has(g)) groups.set(g, []);
    groups.get(g).push(w);
  }

  const headers = [];
  const ordered = [...preFields, allRandom, lockAll];
  for (const [groupName, groupWidgets] of groups) {
    if (!groupWidgets.length) continue;
    const state = { collapsed: false };
    const header = node.addWidget("button", "▾ " + groupName, null, () => {
      state.collapsed = !state.collapsed;
      header.name = (state.collapsed ? "▸ " : "▾ ") + groupName;
      for (const w of groupWidgets) (state.collapsed ? hideWidget : showWidget)(w);
      resize(node);
    }, { serialize: false });
    headers.push(header);
    ordered.push(header, ...groupWidgets);
  }

  // Safety net: append any original widget we didn't explicitly place, so a
  // future auto-added widget can never silently disappear.
  const placed = new Set(ordered);
  for (const w of original) if (!placed.has(w)) ordered.push(w);

  // Re-order the widget array so headers sit above their groups.
  node.widgets = ordered.filter((w, i) => ordered.indexOf(w) === i);

  // --- gender pool swapping ---
  const genderW = original.find((w) => w.name === "gender");
  if (genderW) {
    const prev = genderW.callback;
    genderW.callback = function (value) {
      if (typeof prev === "function") prev.apply(this, arguments);
      applyGender(node, value);
    };
    applyGender(node, genderW.value);
  }

  resize(node);
}

function applyGender(node, gender) {
  for (const [field, pools] of Object.entries(GENDER_POOLS)) {
    const w = (node.widgets || []).find((x) => x.name === field);
    if (!w || !w.options) continue;
    const opts = pools[gender] || pools["Any"];
    w.options.values = opts.slice();
    if (!opts.includes(w.value)) setWidgetValue(node, w, "Random");
  }
  node.setDirtyCanvas(true, true);
}

/**
 * Fields added in a release AFTER the workflow being loaded was saved, newest
 * release first. Each entry is one release's additions.
 *
 * **Why this exists.** `widgets_values` is a positional array and ComfyUI restores it
 * 1:1 against `node.widgets` -- INCLUDING the buttons and group headers this file
 * inserts, and regardless of `serialize: false`, which is honoured in neither
 * direction. `setupIdentityForge` then re-sorts `node.widgets` into group order, so a
 * field appended at the end of FIELD_DEFINITIONS does NOT land at the end of the
 * array the loader indexes into: `tattoos` sits in Body, at position 25 of 88.
 *
 * The consequence, measured against a real 0.89.0-shaped array on a live instance:
 * 60 of 85 widgets restored one or more slots out. Appending in Python is necessary
 * but NOT sufficient, and a fixture that only compares schema key order cannot see
 * it -- that check passes while the node is broken.
 *
 * The pack learned this the expensive way at 0.89.0, when the Cosplayer node's
 * `franchise_filter` was added with `serialize: false` on the reasoning that a
 * non-serializing widget cannot disturb `widgets_values`. That is true when WRITING
 * and false when READING, and every existing Cosplayer node had to be recreated.
 */
const FIELDS_ADDED_BY_RELEASE = [
  ["era"], // 1.9.0 (a control: it sorts up with the other controls, not to the end)
  ["tattoos", "tattoo_placement", "legwear"], // 0.90.0
];

/**
 * Pad a legacy `widgets_values` so each value lands on the widget that saved it.
 *
 * Walks releases newest-first, and for each one whose additions exactly account for
 * the shortfall, splices this node's default into the slot every new widget occupies
 * *now*. Length is the only signal available (the array carries no names), so the
 * match has to be exact: a length that corresponds to no known release is left
 * untouched rather than guessed at, because a wrong guess silently scrambles a
 * workflow instead of failing.
 *
 * Deliberately silent. There is no toast, banner or console warning: the values are
 * restored correctly, so there is nothing for the user to act on, and a notice that
 * fires on every load of an older workflow is an irritant.
 */
function padLegacyWidgetValues(node, values) {
  const total = (node.widgets || []).length;
  if (!Array.isArray(values) || values.length >= total) return values;

  let padded = values.slice();
  for (const added of FIELDS_ADDED_BY_RELEASE) {
    if (padded.length + added.length > total) continue;
    const slots = added
      .map((name) => (node.widgets || []).findIndex((w) => w.name === name))
      .filter((i) => i > -1)
      .sort((a, b) => a - b);
    if (slots.length !== added.length) continue;
    // Ascending order matters: each splice shifts everything after it, so inserting
    // low-to-high keeps the later indices correct as we go.
    for (const slot of slots) {
      padded.splice(slot, 0, node.widgets[slot]?.value ?? "Random");
    }
    if (padded.length === total) break;
  }
  return padded.length === total ? padded : values;
}

app.registerExtension({
  name: "identity_forge.ui",
  async beforeRegisterNodeDef(nodeType, nodeData) {
    if (nodeData.name !== "IdentityForge") return;
    const onNodeCreated = nodeType.prototype.onNodeCreated;
    nodeType.prototype.onNodeCreated = function () {
      const result = onNodeCreated ? onNodeCreated.apply(this, arguments) : undefined;
      try {
        setupIdentityForge(this);
      } catch (err) {
        console.error("[IdentityForge] frontend setup failed:", err);
      }
      return result;
    };

    // Must wrap `configure` itself, not `onConfigure`: LiteGraph applies
    // widgets_values and THEN calls onConfigure, so by then the damage is done.
    // `onNodeCreated` has already run at this point, so node.widgets is built and
    // grouped and the new fields can be located by name.
    const configure = nodeType.prototype.configure;
    nodeType.prototype.configure = function (info) {
      try {
        if (info && Array.isArray(info.widgets_values)) {
          info = { ...info, widgets_values: padLegacyWidgetValues(this, info.widgets_values) };
        }
      } catch (err) {
        console.error("[IdentityForge] legacy widget mapping failed:", err);
      }
      return configure ? configure.apply(this, [info]) : undefined;
    };
  },
});
