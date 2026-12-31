import { app } from "../../scripts/app.js";
import { openPicker } from "./identity_forge_picker.js";

/*
 * IdentityForgeCosplayer frontend extension -- the franchise filter.
 *
 * The problem it solves: the character combo is one flat list of ~1,800 bare
 * names with no franchise shown anywhere, so a user who remembers a *look* but
 * not a name has nothing to narrow by. ComfyUI's combo search matches the option
 * text, and the option text IS the value the backend receives, so the franchise
 * cannot simply be appended to each name -- ComfyUI validates combo values at
 * /prompt, and decorating them would invalidate the character stored in every
 * saved workflow.
 *
 * So this is a VIEW-ONLY control, and deliberately not a schema input:
 *
 *   - It is added here in JS with `serialize: false`, exactly like the main
 *     node's group headers and bulk buttons. ComfyUI skips non-serializing
 *     widgets when it writes `widgets_values`, so the serialized array is
 *     byte-identical to before this file existed. A workflow saved by an older
 *     version loads unchanged, and one saved now opens fine on an older version.
 *     There is no schema change, so `define_schema()` and the frontend fixture
 *     are untouched too.
 *   - Because it does not serialize, it does not need to: the filter is a way to
 *     *find* a character, not part of the character. It resets to "Any" on reload
 *     while the chosen character -- the thing that actually matters -- persists.
 *
 * Two UX rules it must never break:
 *
 *   1. Filtering never changes the user's selection. Narrowing to a franchise
 *      that excludes the current character keeps that character selected and
 *      keeps it in the list, so the widget can never silently resolve to
 *      something the user did not pick.
 *   2. The sentinels ("None", "Random -- any/female/male") survive every filter.
 *      They are how the node is turned off or randomized, and hiding them behind
 *      a franchise choice would strand the user.
 *
 * `random_scope` is a different control and stays untouched: it narrows what the
 * "Random --" entries may roll on the backend. This filter only narrows what the
 * dropdown shows. The tooltip says so, because the two are easy to confuse.
 *
 * Degrades gracefully -- any failure is caught so the node still works.
 */

// >>> GENERATED DATA — do not edit by hand. Regenerate: python scripts/generate_js_data.py >>>
const COSPLAYER_FRANCHISES = {
  "Doomwyte": [
    "Aluco",
    "Bisky",
    "Dubbo",
    "Korvus Skurr",
    "Samolus Fixa",
    "Zaran the Black"
  ],
  "Eulalia!": [
    "Gorath the Flame",
    "Maudie Mugsberry Thropple",
    "Orkwil Prink",
    "Rangval the Rogue",
    "Salixa",
    "Vizka Longtooth"
  ],
  "High Rhulain": [
    "Banya Streamdog",
    "Cuthbert Blanedale Frunk",
    "Leatho Shellhound",
    "Pandion Piketalon",
    "Riggu Felis",
    "Sister Sorrel",
    "Tiria Wildlough"
  ],
  "Loamhedge": [
    "Bragoon",
    "Horty Braebuck",
    "Lonna Bowstripe",
    "Martha Braebuck",
    "Raga Bol",
    "Saro"
  ],
  "Lord Brocktree": [
    "Dotti",
    "Groddil",
    "Lord Brocktree",
    "Ruff Tail",
    "Stiffener Medick",
    "Ungatt Trunn"
  ],
  "Mariel of Redwall": [
    "Dandin",
    "Gabool the Wild",
    "Joseph the Bellmaker",
    "Mariel Gullwhacker",
    "Rawnblade Widestripe",
    "Rawnblade's Bosun",
    "Saxtus"
  ],
  "Marlfox": [
    "Dann Reguba",
    "Dippler",
    "Lantur",
    "Mokkan",
    "Silth",
    "Song of Swifts"
  ],
  "Martin the Warrior": [
    "Badrang the Tyrant",
    "Brome",
    "Felldoh",
    "Grumm Trencher",
    "Hisk",
    "Keyla",
    "Rose of Noonvale"
  ],
  "Mattimeo": [
    "Auma",
    "General Ironbeak",
    "Goody Stickle",
    "Jabez Stump",
    "Mattimeo",
    "Orlando the Axe",
    "Sister May",
    "Slagar the Cruel",
    "Tess Churchmouse"
  ],
  "Mossflower": [
    "Abbess Germaine",
    "Bella of Brockhall",
    "Boar the Fighter",
    "Columbine",
    "Gingivere",
    "Gonff",
    "Lady Amber",
    "Log-a-Log Big Club",
    "Martin the Warrior",
    "Skipper of Otters",
    "Tsarmina",
    "Verdauga Greeneyes"
  ],
  "Outcast of Redwall": [
    "Bryony",
    "Nightshade",
    "Skarlath",
    "Sunflash the Mace",
    "Swartt Sixclaw",
    "Veil Sixclaw"
  ],
  "Pearls of Lutra": [
    "Abbot Durral",
    "Grath Longfletch",
    "Rasconza",
    "Romsca",
    "Tansy",
    "Ublaz Mad Eyes"
  ],
  "Rakkety Tam": [
    "Armuk Rinn",
    "Brooky Bank",
    "Doogy Plumm",
    "Gulo the Savage",
    "Rakkety Tam MacBurl",
    "Yoofus Lightpaw"
  ],
  "Redwall": [
    "Abbot Mortimer",
    "Ambrose Spike",
    "Basil Stag Hare",
    "Cheesethief",
    "Cluny the Scourge",
    "Constance",
    "Cornflower",
    "Foremole Gurthstripe",
    "Friar Hugo",
    "Jess Squirrel",
    "Matthias",
    "Methuselah",
    "Redtooth",
    "Sela",
    "Silent Sam",
    "Warbeak",
    "Winifred the Otter"
  ],
  "Salamandastron": [
    "Ferahgo the Assassin",
    "Klitch",
    "Mara",
    "Samkim",
    "Sapwood",
    "Thura",
    "Urthstripe the Strong"
  ],
  "Taggerung": [
    "Deyna the Taggerung",
    "Filorn",
    "Mhera",
    "Nimbalo the Slayer",
    "Ruggan Bor",
    "Sawney Rath",
    "Vallug Bowbeast"
  ],
  "The Bellmaker": [
    "Finnbarr Galedeep",
    "Hon Rosie",
    "Meldrum the Magnificent",
    "Rufe Brush",
    "Silvamord",
    "Urgan Nagru"
  ],
  "The Legend of Luke": [
    "Beau Fethringsol Cosfortingham",
    "Dulam",
    "Luke the Warrior",
    "Ranguvar Foeseeker",
    "Trimp",
    "Vilu Daskar"
  ],
  "The Long Patrol": [
    "Damug Warfang",
    "Lady Cregga Rose Eyes",
    "Major Perigord Habile Sinistra",
    "Midge Manycoats",
    "Russa Nodrey",
    "Tammo"
  ],
  "The Rogue Crew": [
    "Posy Bunn",
    "Rake Nightfur",
    "Razzid Wearat",
    "Skor Axehound",
    "Swiffo",
    "Uggo Wiltud"
  ],
  "The Sable Quean": [
    "Buckler Kordyne",
    "Diggs",
    "Flib",
    "Jango Bigboat",
    "Vilaya the Sable Quean",
    "Zwilt the Shade"
  ],
  "Triss": [
    "Kroova Wavedog",
    "Malbun Grimp",
    "Memm Flackery",
    "Princess Kurda",
    "Sagitar Sawfang",
    "Scarum",
    "Triss"
  ]
};
// <<< GENERATED DATA <<<

const FILTER_WIDGET = "franchise_filter";
const PICKER_WIDGET = "Browse canon beasts…";
const CHARACTER_WIDGET = "character";
const ANY = "Any";

/** Every built-in character name that has a franchise, for sentinel detection. */
const KNOWN_NAMES = new Set(Object.values(COSPLAYER_FRANCHISES).flat());

function comboValues(widget) {
  // ComfyUI has carried a combo's option list on `options.values` throughout, but
  // it may be a function in some builds -- read through either shape.
  const options = widget.options || (widget.options = {});
  const values = typeof options.values === "function"
    ? options.values(widget, null)
    : options.values;
  return Array.isArray(values) ? values : [];
}

function setComboValues(widget, values) {
  const options = widget.options || (widget.options = {});
  options.values = values;
}

/**
 * Rebuild the character list for `franchise`, preserving the original ordering.
 *
 * Filtering the pristine snapshot (rather than rebuilding from the generated map)
 * keeps the backend's own ordering and means a character added through
 * user_options.json -- absent from the generated map, so not in KNOWN_NAMES -- is
 * treated as a sentinel and stays visible under every filter. Hiding a user's own
 * character would be the worst possible failure here.
 */
function filteredOptions(allOptions, franchise, currentValue) {
  if (franchise === ANY) return allOptions.slice();

  const inFranchise = new Set(COSPLAYER_FRANCHISES[franchise] || []);
  const kept = allOptions.filter(
    (name) => !KNOWN_NAMES.has(name) || inFranchise.has(name),
  );
  // UX rule 1: the current selection is always reachable, even out of franchise.
  if (currentValue != null && !kept.includes(currentValue)) kept.push(currentValue);
  return kept;
}

function setupCosplayer(node) {
  const widgets = node.widgets || [];
  const character = widgets.find((w) => w.name === CHARACTER_WIDGET);
  if (!character) return;
  // Re-entry guard: onNodeCreated can fire again for the same node on some paths.
  if (widgets.some((w) => w.name === FILTER_WIDGET)) return;

  // Snapshot the pristine list once; every filter is derived from this, never
  // from the currently-filtered list (which would narrow irreversibly).
  const allOptions = comboValues(character).slice();
  if (!allOptions.length) return;

  const franchises = Object.keys(COSPLAYER_FRANCHISES).sort((a, b) =>
    a.localeCompare(b),
  );

  const filter = node.addWidget(
    "combo",
    FILTER_WIDGET,
    ANY,
    (value) => {
      setComboValues(character, filteredOptions(allOptions, value, character.value));
      node.setDirtyCanvas(true, true);
    },
    { values: [ANY, ...franchises], serialize: false },
  );
  filter.tooltip =
    "Narrows the character list above so it can be browsed by franchise. " +
    "View only -- it is not saved with the workflow and does not affect the " +
    "output. The 'None' and 'Random --' entries always stay in the list, and a " +
    "character you have already picked is never filtered away. To limit what the " +
    "'Random --' entries roll on, use 'random_scope' instead.";

  // Place it directly under `character` -- the widget it acts on. Reordering is
  // safe precisely because this widget does not serialize: the relative order of
  // the serializing widgets, and therefore `widgets_values`, is unchanged.
  const current = node.widgets.indexOf(filter);
  if (current > -1) {
    node.widgets.splice(current, 1);
    node.widgets.splice(node.widgets.indexOf(character) + 1, 0, filter);
  }

  // The picker button goes LAST and stays last. `serialize()` writes one value per
  // entry in `node.widgets` (see WIDGETS_ADDED_BY_RELEASE below), so a widget
  // anywhere else would shift every value saved after it.
  node.addWidget("button", PICKER_WIDGET, null, () => {
    try {
      openPicker(node);
    } catch (err) {
      console.error("[IdentityForgeCosplayer] picker failed to open", err);
    }
  }, { serialize: false });
}

/**
 * Widgets added in a release after the workflow being loaded was saved, newest first.
 *
 * `franchise_filter` was added at 0.89.0 with `serialize: false`, on the reasoning
 * that a non-serializing widget cannot disturb `widgets_values`. **That is true when
 * writing and false when reading.** Measured on a live instance: this node has 8
 * widgets, two of them non-serializing, and `serialize()` still emits **8** values --
 * one per entry in `node.widgets`. `configure()` reads them back the same way.
 *
 * So a workflow saved before 0.89.0 carries 7 values, the node now has 8 widgets, and
 * the filter sits at index 1 -- every widget after `character` was restored one slot
 * out. Reported by the maintainer, who had to recreate each Cosplayer node by hand.
 *
 * Same table and same repair as `FIELDS_ADDED_BY_RELEASE` in identity_forge.js; the
 * two nodes hit the identical trap from opposite directions (a JS-inserted view widget
 * here, a Python-appended input there).
 */
const WIDGETS_ADDED_BY_RELEASE = [
  [PICKER_WIDGET], // 1.4.0 (this fork)
  [FILTER_WIDGET], // 0.89.0
];

/**
 * Pad a legacy `widgets_values` so each value lands on the widget that saved it.
 *
 * Length is the only signal the array carries, so the match must be exact: an
 * unrecognised length is left untouched rather than guessed at, because a wrong guess
 * scrambles a workflow silently instead of failing loudly. Silent on success -- the
 * values end up correct, so there is nothing for the user to act on.
 */
function padLegacyCosplayerValues(node, values) {
  const total = (node.widgets || []).length;
  if (!Array.isArray(values) || values.length >= total) return values;
  const padded = values.slice();
  for (const added of WIDGETS_ADDED_BY_RELEASE) {
    if (padded.length + added.length > total) continue;
    const slots = added
      .map((name) => (node.widgets || []).findIndex((w) => w.name === name))
      .filter((i) => i > -1)
      .sort((a, b) => a - b);
    if (slots.length !== added.length) continue;
    // Ascending: each splice shifts what follows, so low-to-high keeps later
    // indices correct as we go.
    for (const slot of slots) {
      // A button holds null, and null is what it saves; only a combo falls back.
      const widget = node.widgets[slot];
      padded.splice(slot, 0, widget?.type === "button" ? null : widget?.value ?? ANY);
    }
    if (padded.length === total) break;
  }
  return padded.length === total ? padded : values;
}

app.registerExtension({
  name: "identity_forge.cosplayer.ui",
  async beforeRegisterNodeDef(nodeType, nodeData) {
    if (nodeData?.name !== "IdentityForgeCosplayer") return;
    const onCreated = nodeType.prototype.onNodeCreated;
    nodeType.prototype.onNodeCreated = function () {
      const result = onCreated?.apply(this, arguments);
      try {
        setupCosplayer(this);
      } catch (err) {
        console.error("[IdentityForgeCosplayer] franchise filter setup failed", err);
      }
      return result;
    };

    // `configure`, not `onConfigure`: LiteGraph applies widgets_values and only then
    // calls onConfigure, so by then the values are already in the wrong widgets.
    // onNodeCreated has run by now, so the filter exists and can be located by name.
    const configure = nodeType.prototype.configure;
    nodeType.prototype.configure = function (info) {
      try {
        if (info && Array.isArray(info.widgets_values)) {
          info = {
            ...info,
            widgets_values: padLegacyCosplayerValues(this, info.widgets_values),
          };
        }
      } catch (err) {
        console.error("[IdentityForgeCosplayer] legacy widget mapping failed", err);
      }
      return configure ? configure.apply(this, [info]) : undefined;
    };
  },
});
