# The Redwall pivot — plan of record

## Context

`comfyui-identity-forge` (v0.92.0, the pack this one is forked from) is a ComfyUI custom-node pack that generates coherent, seed-reproducible **human** character prompts from dropdown menus. It has a genuinely good engine — a two-type constraint solver with contrapositive repair, weighted-family picking, preset-node chaining, a vault, and an absence/density model — wrapped around a domain that is entirely human: 92 ethnicities, 20 skin tones, a Makeup group, 280 contemporary locations ("neon-lit nightclub", "sleek modern kitchen"), and 1,827 pop-culture cosplayers.

We are keeping the engine and replacing the domain with **Redwall** — Brian Jacques' anthropomorphic woodland beasts. The generator must produce three things: **rolled original beasts** (species, seasons of age, pelt, allegiance, garb, weapon, dialect), **named canon characters** (Matthias, Cluny the Scourge, Mariel, Basil Stag Hare…), and **Redwall role archetypes** (Abbot, Foremole, Skipper of Otters, Badger Lord, Log-a-Log…).

Two standing constraints on the pivot:
- **Cosmetic rebrand only.** Rename the package, README, docs and `display_name=` strings. Do **not** touch the seven `node_id=` values, `category="conditioning/character"`, the `/identity_forge/vault/*` routes, the on-disk vault path, JS filenames, or JS extension names — all are serialized into users' saved state.
- **Re-seed the gallery manifest** rather than rendering ~2,300 images up front.

The intended outcome is a working Redwall creator at v1.0.0, with CI green at the end of every phase.

**Status: Phases 0-7 of 8 complete.** The Redwall domain is live at v1.0.0 and the rosters are
grown: 55 species, 68 roles, 158 named beasts across all 22 novels, 774 constraint rules.

**Phase 8 is the only one left**, and it cannot be done from here: it needs a running ComfyUI and
a GPU to render the gallery images. The manifest is seeded so CI is green, but no image exists.

Two things Phases 5-7 turned up, both worth knowing:

* **The constraint engine caught every authoring mistake.** Twelve archetypes and eight canon
  beasts shipped with a weapon, dialect or allegiance their species could not have. None were
  found by reading; all twenty were found by rendering and reading the warnings. Most were the
  RULE being too tight rather than the entry being wrong -- a mouse can carry a long sword
  (Martin's), a slavemaster's whip is a rat's, and Constance is the Badgermum of Redwall Abbey,
  not of Salamandastron.
* **Two rules were re-shaped rather than patched.** Dialect became an allow-list instead of a
  single required value, because an Abbot mouse speaking old formal Abbey diction is canon. And
  `_CANON_CROSSINGS` now names the side-crossings the books are built on -- Veil Sixclaw, the
  ferret raised at Redwall; Deyna, the otter raised by a Juska tribe -- which also makes "the
  outcast" reachable at random, deliberately.

`tests/validate_data.py` grew a rule so the first class cannot recur: an archetype that locks a
weapon or dialect must do so for **every** species it can roll.

Five things went differently from the plan, all recorded here rather than quietly:

1. **Phase 1 was narrowed.** The plan budgeted a full doc rewrite; the docs still described the
   human generator accurately at that point, so rewriting them then would have made them lie for
   three phases. The rewrite moved into Phase 4, where it became true.
2. **The ported domain tests were replaced, not re-fixtured.** The plan assumed ~38 of the 43
   surviving classes could be remapped. In practice their assertions were entangled with skin
   tones and pop-culture names to the point where a mechanical remap produced tests that passed
   without meaning anything. `test_machinery.py` and `test_redwall.py` were both rewritten against
   Redwall data instead; mechanism coverage is the same or wider.
3. **`data/fields.py` is assembled, not typed out.** The plan implied a literal like the human
   original. Building `FIELD_DEFINITIONS` from the pools means the constraint generator, the
   species table and the widget schema cannot disagree about what an option is.
4. **`furred` became an explicit per-species trait.** Inferring it from the creature class gave a
   giant adder whiskers, because "Legends & Monsters" holds both a Bloodwrath badger and a serpent.
5. **Four real engine bugs surfaced and were fixed** — see below. None were in the plan, and all
   four were latent classes of bug rather than one-off slips.

### Engine bugs found and fixed during the reset

* **The conflict filter was one-directional.** The unlocked re-pick branch of `_apply_constraints`
  unioned the exclusions firing *on* its target but ignored what a *locked* field forbade *of* it.
  With `weapon` locked to a battleaxe, a role rule ("a treetop scout is a squirrel") re-picked
  `species` to squirrel — the lock survived in the output, the coherence did not. Now uses
  `_conflicting_trigger_values` symmetrically.
* **The deferred fields were unreachable by any rule.** `battle_scars`/`scar_placement` are drawn
  after the solver finishes, so the life-stage rules were inert and a Dibbun of two seasons came
  out with a web of blade scars. They are now filtered through the exclusions that are firing.
* **The Species & Anatomy group was clobbered in the JSON.** It was a synthetic group in the human
  pack, so the anatomy injection assigned over it. It is a real field group now, and the assignment
  silently dropped seven fields from every document while the prose still described them. Fixed by
  merging; `_parse_archetype_json` was fixed to split the group back apart, without which a vault
  recall parsed `pelt_color` as an anatomy slot and regrew the pelt at random.
* **A vault recall could not round-trip its own garb.** The garment fields are dropped when a
  costume string is supplied — correct for a preset costume, wrong for a recall, which supplies
  both. A lock now beats the drop, the same way it beats a guard elsewhere in the engine.

---

## What we reuse vs. rewrite

**Reused untouched** — the domain-neutral machinery:
- The constraint solver: `_apply_constraints` (`nodes/identity_forge.py:1596`), `_conflicting_trigger_values` (`nodes/identity_forge.py:1535`), the two rule types in `data/constraints.py:1`.
- Preset chaining: `merge_preset_documents` (`nodes/identity_forge.py:2336`) with its 0.92.0 `_COSTUME_META_KEYS` and `variants` fixes.
- Grammar helpers: `_a` (`nodes/identity_forge.py:692`), `_an` (`nodes/identity_forge.py:717`), `_article_if_singular` (`nodes/identity_forge.py:816`), `_location_clause` (`nodes/identity_forge.py:743`), `_join`, `_words`, `_dedupe`, `_prepend_descriptor` (`nodes/identity_forge.py:775`).
- `_MASK_KEY` (`nodes/identity_forge.py:190`) — the head-as-own-sentence mechanism. Redwall needs it for Slagar's harlequin mask, Marlfox paint, the Sable Quean's veil, Doomwyte skull-masks.
- `_DEFERRED_FIELDS` (`nodes/identity_forge.py:91`) + `_resolve_deferred_fields` (`nodes/identity_forge.py:1261`) — "no forearm ink under long sleeves" maps 1:1 to "no flank scar under ring-mail".
- The whole `size_scale` machinery (`nodes/identity_forge.py:507`, `nodes/identity_forge.py:523`, `_scale_coherent_pool` `nodes/identity_forge.py:1371`) — Redwall's giant (Badger Lords) and tiny (Dibbuns, shrews) tiers are canonical, a better fit than the current novelty tiers.
- `_SUBJ`/`_POSS` (`nodes/identity_forge.py:368`) and all verb agreement (`nodes/identity_forge.py:1938`).
- The vault, the Modifier node, `COSTUME_SLOTS`/`fill_costume` (`data/templates.py:68`).

**Key precedent found:** `_SPECIES_GROUP = "Species & Anatomy"` (`nodes/identity_forge.py:230`) is already in `_GROUP_ORDER` (`nodes/identity_forge.py:362`) as a **synthetic group with zero backing fields**, injected from the Creature node at `nodes/identity_forge.py:2516` and special-cased in the JSON writer at `nodes/identity_forge.py:3120`. The engine already knows how to render an anatomy block. Species work is a generalization of existing code, not new machinery.

**Rewritten** — `_format_prose` (`nodes/identity_forge.py:1925`, ~360 lines of hardcoded human sentence plan), `_GENDER_NOUN`, `_bias_skin_tone` (`nodes/identity_forge.py:968`), the `"bald"` magic value (3 sites), the makeup tuple block (`nodes/identity_forge.py:2137`), ~15 garment/anatomy regexes (`nodes/identity_forge.py:384`), and every option pool except `shot_type`, `composition`, `season`, `mood`, `expression` (which survive verbatim) and `lighting` (loses ~9 modern entries: neon sign glow, club strobe, harsh fluorescent, cool LED…).

---

## Design decisions

### Field schema — ~58 fields, 9 groups

Keep `female_options`/`male_options` and the literal field key `gender`. Redwall is aggressively sexed at the noun level (mousemaid/mouse, haremaid/hare, Badger Lord/Badgermum), and the mechanism is load-bearing far beyond pools — the `wardrobe` axis, archetype `gender_variants`, the Cosplayer entry `gender` key, the `_MALE_EXCLUDED_VALUES` loops in `data/constraints.py:596`, and the generated `GENDER_POOLS` block in `js/identity_forge.js`. Relabel via `FIELD_HELP`; don't rename the key.

Rename `hair_color_scope` → `pelt_color_scope` and its schema key `natural_hair_colors` → `natural_pelt_colors`. Same Natural-only gate, new reason (natural pelts vs. dyed/warpainted — Marlfox dye, Rakkety Tam's tartan, Doomwyte paint).

New `_GROUP_ORDER`, same count as today so the JS regeneration stays mechanical. **`"Species & Anatomy"` keeps its exact string** — that preserves `_SPECIES_GROUP`, the Creature injection and the JSON special-case with zero code change; it just becomes populated.

```
"Beast", "Species & Anatomy", "Bearing", "Head & Features",
"Garb", "Arms & Gear", "Adornment", "Manner", "Setting & Shot"
```

| Group | Fields (old field replaced) |
|---|---|
| Beast | `species` (new), `gender` (control, kept), `age_seasons` (`age`), `life_stage` (new), `allegiance` (`ethnicity`), `homeland` (new) |
| Species & Anatomy | `pelt_color` (`skin_tone`), `pelt_pattern` (new), `pelt_condition` (`complexion`), `markings` (`skin_details`+`freckles_density`), `pelt_color_scope` (control), `tail`, `ears`, `paws_claws` (new) |
| Bearing | `build` (`body_type`), `stature` (`height`), `condition` (`fitness_level`), `posture` (kept), `battle_scars` (`tattoos`), `scar_placement` (`tattoo_placement`) |
| Head & Features | `muzzle` (`nose`), `eye_color`, `eye_shape` (kept, trimmed), `brow` (`eyebrows`), `whiskers` (`facial_hair` — clean 1:1, already gender-weighted and optional), `teeth` (`smile_type`), `head_shape` (`face_shape`), `jaw` (`jawline`) |
| Garb | `garb_style` (`outfit_style`), `outfit_description` (kept verbatim), `garb_color` (`clothing_color`), `garb_fabric` (`clothing_pattern`), `cloak` (`bag`), `headgear` (`hair_accessory`+hats), `pawwear` (`footwear`), `girdle` (`accessories`) |
| Arms & Gear | `weapon`, `sidearm`, `armour`, `shield` (all new), `carried_item` (`held_item`) |
| Adornment | `medallion` (`necklace`), `ear_rings` (`earrings`), `arm_ring` (`bracelet`), `tail_ring` (`rings`), `charm` (`other_jewelry`), `piercings` (kept) |
| Manner | `role` (new), `dialect` (new), `temperament`, `expression` (kept) |
| Setting & Shot | `location` (pool replaced), `lighting` (trimmed), `shot_type`, `composition`, `season`, `mood` (verbatim), `pose` (pool replaced), `location_setting` (control) |

**Deleted:** the whole Makeup group (10 fields), `bust`/`waist`/`hips`/`shoulder_width`/`neck_length`, `lips`/`chin`/`cheekbones`/`forehead`, all six `hair_*` fields, `nails`, `watch_type`, `legwear`, `ethnicity`, `skin_finish`.

### Species is a field, backed by a shared table, with the Creature node retained

`species` becomes an ordinary `FIELD_DEFINITIONS` entry at index 0 of the Beast group, backed by a new `data/species.py`. After it resolves, the engine synthesizes the same species dict the Creature node already emits (`slots`/`form`/`creature_of`/`size`/`suppress_*`) and hands it to the existing `_species_subject` (`nodes/identity_forge.py:1905`) and anatomy-weaving path — **no new prose path**.

Why a field and not just the Creature node: **the constraint solver only sees `FIELD_DEFINITIONS` fields.** Weapon-by-species, dialect-by-species and allegiance-by-species are what make this feel like Redwall rather than a themed furry generator, and every one needs `species` constrainable. Also, a user who drops a bare `IdentityForge` node must get a mouse, not a blank.

Keep the Creature node anyway — its free-form slot table beats any field pool for hybrids and one-offs (Marlfoxes, the Wearet, Deepcoiler, Asmodeus, giant adders), and it overrides the field-derived dict through the existing downstream-wins merge. `data/species.py` exports both `SPECIES` and a `CREATURES`-compatible view so `data/creatures.py` imports rather than duplicates.

Re-cut `CREATURE_CLASSES` (≥3 each, enforced by the validator): `Woodlanders`, `Riverbeasts`, `Warriors of the Mountain`, `Birds`, `Vermin`, `Coldbloods`, `Legends & Monsters`.

Species carries a **canonical default scale**, so the engine seeds `size_scale` from the species when the control is `Auto`. This preserves the existing "the control is manual-only and never biases the randomizer" invariant (`nodes/identity_forge.py:2632`) — the species field biases it, not the control.

### `_format_prose` — new 13-step sentence plan

Same shape (`sentences: list[str]`, absence-aware `g(field)`), all grammar helpers reused untouched.

1. Label prefix — `"<Name> (<Book>): "` (today's "Cosplaying as X:" is wrong; these *are* the beast)
2. Lead — `_a(...)` + `[size tier] [life_stage] [sex-and-species noun] [, role appositive] [of N seasons]`
3. Bearing — build/stature/condition/posture as `with` clauses on the lead
4. Pelt — colour + pattern + condition. **Reuse the existing escape-hatch regex `\b(?:skin|fur|scales?|hide)$`** (`nodes/identity_forge.py:1979`) verbatim so a free-text canon pelt doesn't get " fur" doubled
5. Head & features — eyes, ears, muzzle, whiskers, brow, teeth; Creature slots splice in here, replacing on collision
6. Tail — its own clause (Redwall tails are characterful and get buried in a feature list)
7. Markings / battle scars — own sentence, same rationale as today's tattoo sentence (`nodes/identity_forge.py:2104`)
8. Mask — `_MASK_KEY` unchanged; `_CONCEALED_FACE_GROUPS` (`nodes/identity_forge.py:278`) retargets to `Head & Features`
9. Garb — `outfit_description` or composed; inherits the worn-item dedup apparatus with retargeted vocabularies
10. Adornment
11. Arms & gear — own sentence (`bears`/`carries`); a weapon must never land inside the garment list
12. Manner — temperament, dialect, expression
13. Setting & shot — today's tail almost verbatim

`_GENDER_NOUN` becomes a per-species table in `data/species.py` with a generic `{"Female": "beastmaid", "Male": "beast", "Any": "beast"}` fallback, resolved through `_species_subject`. Add `bears`/`bear` and `carries`/`carry` to the verb-agreement block.

Target output, rolled beast:
> A young ottermaid of eleven seasons, with a river-lean build, of middling height, carrying herself easy and watchful. Her pelt is dark russet brown, paler at the throat, glossy from the water. She has bright hazel eyes, upright ears with one notch torn out of the left, a short blunt muzzle and long white whiskers. A thick rudder tail trails behind her. She wears a green homespun tunic belted with a woven grass girdle and soft hide pawwraps. A worn otter-bone charm hangs at her neck. She carries a plaited sling and a pouch of smooth river stones at her hip. …

Target output, canon beast:
> Cluny the Scourge (Redwall): A towering, gaunt male rat of some forty seasons, a vermin warlord, heavy-shouldered and rope-muscled. His pelt is filthy grey-brown, matted and pox-scarred. He has one burning yellow eye, the other lost behind a ragged socket, a torn ear, and a long cruel muzzle full of broken yellow teeth. A long thick whip-like tail, tipped with a poisoned barb, lashes behind him. …

### Rosters — rewrite in place, grouped by book

Rewrite `data/cosplayers.py`, `data/templates.py::ARCHETYPES` and `data/creatures.py` **in place**. Do not rename the modules during the pivot — they're imported by six nodes, four scripts, the validator and the three gallery trios; a rename is a wide cosmetic refactor that would collide with the schema reset. Defer it to the optional final phase.

Grouping is two-level, matching the existing `franchise` → `_CATEGORY_FRANCHISES` → `get_cosplayer_category()` structure. Entry `franchise` = the novel title. The category level becomes publication arcs: **The Abbey** (Redwall, Mattimeo, Pearls of Lutra, The Sable Quean, Doomwyte, Loamhedge, Triss), **Mossflower & the Founding** (Mossflower, Martin the Warrior, The Legend of Luke, Outcast of Redwall), **Salamandastron & the Long Patrol** (Salamandastron, The Long Patrol, Lord Brocktree, Eulalia!, Rakkety Tam), **The Sea & the Isles** (Mariel of Redwall, The Bellmaker, High Rhulain, The Rogue Crew, Marlfox), **The Taggerung Cycle**.

Re-derive the scope predicates at `nodes/identity_forge_cosplayer.py:110`. `_scope_is_giant` → Badger Lords; `_scope_is_tiny` → Dibbuns and shrews; `_scope_is_masked` → Slagar, Marlfoxes, Doomwyte; **delete `_scope_is_nonhuman`** (everything is nonhuman now) and **replace with `_scope_is_vermin`/`_scope_is_goodbeast`** — the single most useful scope in the pack; `_scope_is_mascot` → `_scope_is_warrior`. Add `_scope_is_abbeybeast`, `_scope_is_longpatrol`, `_scope_is_searaider`.

Seed sizes for the reset commit — 56 cosplayers / 24 archetypes / 42 creatures. 56 clears the `>= 50` floor with real spread; `EveryScopeGenderComboTests` fails loudly on any empty scope×gender, so 50 mice won't do.

### Constraint rules

Exact dict format, matching `data/constraints.py:124`:

```python
{"type": "exclusion", "field": "species", "value": "mouse",
 "excludes_field": "weapon",
 "excludes_values": ["battleaxe", "warhammer", "great war-club", "iron flail"],
 "reason": "a mouse cannot lift a badger's weapon"},

{"type": "requirement", "field": "species", "value": "mole",
 "requires_field": "weapon", "requires_value": "digging claws",
 "reason": "moles fight with their claws, never a blade"},

{"type": "exclusion", "field": "allegiance", "value": "vermin horde",
 "excludes_field": "role",
 "excludes_values": ["Abbot", "Abbess", "Recorder", "Cellarhog", "Foremole",
                     "Abbey Champion", "Skipper of Otters", "Guosim Log-a-Log"],
 "reason": "no vermin holds an Abbey, Patrol or Guosim office"},

{"type": "exclusion", "field": "allegiance", "value": "searat crew",
 "excludes_field": "garb_style",
 "excludes_values": ["Abbey habit", "Recorder's robe", "Long Patrol dress tunic"],
 "reason": "a searat wears plunder and sailcloth, not Abbey homespun"},

{"type": "requirement", "field": "species", "value": "hare",
 "requires_field": "dialect", "requires_value": "hare regimental speech",
 "reason": "hares speak Patrol regimental, wot wot"},
```

Plus a generated allow-list-as-exclusions loop, mirroring `FOOTWEAR_BY_STYLE` and the `for _tone in sorted(DEEP_SKIN_TONES):` loop at `data/constraints.py:861`:

```python
WEAPON_BY_SPECIES: dict[str, tuple[str, ...]] = {
    "mouse": ("short sword", "sling", "dagger", "quarterstaff"),
    "otter": ("sling", "javelin", "boat hook", "short sword"),
    "hare":  ("sabre", "javelin", "longbow", "bare paws"),
    "mole":  ("digging claws",),
    "badger": ("battleaxe", "warhammer", "great war-club"),
    # …
}
_ALL_WEAPONS = set(FIELD_DEFINITIONS["weapon"]["female_options"]) - {"None", "Random"}
for _sp, _allowed in WEAPON_BY_SPECIES.items():
    _banned = sorted(_ALL_WEAPONS - set(_allowed))
    if _banned:
        CONSTRAINT_RULES.append({
            "type": "exclusion", "field": "species", "value": _sp,
            "excludes_field": "weapon", "excludes_values": _banned,
            "reason": f"a {_sp} fights with {', '.join(_allowed)}"})
```

**Deadlock risk.** Species-keyed allow-lists are far more aggressive than any existing rule; a mole with one permitted weapon plus a dialect requirement plus a garb exclusion can empty a pool and drive the repair loop to the 12-iteration cap. `ConstraintRepairDeadlockTests` is the canary — run a 20,000-seed sweep before shipping the reset. Mitigation: leave ≥3 survivors in every allow-list (note `"bare paws"` for hares); mole's single value is expressed as a *requirement*, which is cheaper for the solver than an exclusion.

### Test suite

Split `tests/test_engine.py` (6,713 lines, 104 classes) into:
- **`tests/test_machinery.py`** — ~26 domain-neutral classes moved verbatim. This is the regression net for the rewrite: `PresetMergeTests`, `ConstraintRepairDeadlockTests`, `ChainedPresetPrecedenceTests`, `VaultRoundTripTests`, `ExtraAbsenceFloorTests`, `ValidatorGuardTests`, `ReproducibilityTests`, `ControlFieldTests`, the four article-test classes, `OutputFormatTests`, `UserOptions*`, `FieldFamilyPickTests`, `RepickDistributionTests`, `ModifierTests`.
- **`tests/test_redwall.py`** — ~38 classes re-fixtured onto Redwall values; assertions survive, data changes. Includes all the pose/location/lighting/scale/mask/worn-item/grammar classes. Collapse the seven skin-colour classes (`BodyPaintPhrasingTests`, `SkinColorAnchorTests`, `FaceColorReinforcementTests`, …) into one `PeltColorAnchorTests`.
- **Delete ~40 classes** — every hair/makeup/human-cosmetics class, plus the six roster-shape classes, which get **rewritten from scratch** as `BookScopeTests`/`RosterCountTests`/`SpeciesCoverageTests` (~200 lines vs. the ~900 they occupy).

Delete `tests/test_engine.py` outright — `unittest discover` finds files by name, so there's no import contract to preserve.

Add **`tests/test_golden.py`**: 200 characters at fixed seeds asserted against a checked-in snapshot. Write it *before* the pivot (it just passes on human output); regenerate the snapshot once during the reset. This turns "did I break prose?" from a 38-class detective problem into a reviewable text diff — it is the main mitigation for the riskiest phase.

---

## Phases

Each phase must end green on: `python tests/validate_data.py`, `python -m unittest discover -s tests -t . -v` (the `-t .` is load-bearing; **`pytest` does not work here**), `python -m ruff check .`, the four `--check` modes, and `npm run test:frontend`.

### Phase 0 — Green baseline (trivial)
Re-seed `gallery/render_manifest.json` via `python scripts/render_gallery.py --seed-manifest`. Clears the pre-existing `Silk`/`Joker` red. Confirm all gates pass before anything else moves.

### Phase 1 — Branding, prose and package only (~400 lines prose, ~10 code)
`pyproject.toml` (`name`, `description`, `keywords`, `[tool.comfy] DisplayName`), `README.md`, `docs/*.md`, `gallery/README.md`, and the seven `display_name=` strings (`nodes/identity_forge.py:3305` and the same line in each sibling node file). **Do not touch** `node_id`, `category`, routes, vault path, JS filenames or extension names. Watch `tests/test_docs_links.py` for moved anchors.

### Phase 2 — Test split + golden harness (mechanical, provable no-op)
Split `test_engine.py` per above, but **do not delete the doomed classes yet** — move them into `test_redwall.py` marked `# PIVOT: DELETE`, so this phase is provably behaviour-neutral. The hand-duplicated `_LOOK_OVERRIDE_KEYS`/`hidden_fields` assertions go to `test_machinery.py`. Add `tests/test_golden.py` + snapshot.

Classifying all 104 classes as keep/re-fixture/delete **while they still run** is the highest-leverage move in the project — it's the inventory that tells you later whether a failure is real or obsolete.

### Phase 3 — Redwall data spine, unwired (~2,500 lines, zero risk)
New `data/species.py` (42 species: anatomy slots, sex nouns, scale tier, weapon affinity, dialect, allegiance affinity) and `data/redwall_pools.py` (~180 Abbey/Mossflower/Salamandastron/shore locations, garb, weapons, adornment, trimmed lighting, new `COSTUME_SLOTS`). Nothing imports them yet. Add a throwaway `tests/test_species_shape.py` asserting internal consistency so Phase 4 inherits validated data. Most parallelizable phase.

### Phase 4 — The atomic schema reset (the project; 4,000–6,000 lines, one commit)
Everything flips at once. **Incremental is impossible** — `tests/validate_data.py` enforces cross-file referential integrity: archetype values ∈ field options (`tests/validate_data.py:356`), `OUTFIT_DESCRIPTIONS` keys ≡ `outfit_style.female_options` (`tests/validate_data.py:248`), `PALETTE_ADJECTIVES`/`PATTERN_TAILS` ≡ their fields, `STUDIO_BACKDROPS` ⊆ `location`, `FIELD_HELP` ⊇ every visible field. Changing one side alone cannot stay green; the alternatives are neutering the validator (losing the net you most need) or a `_LEGACY_FIELDS` shim (a second full-size project).

- `data/fields.py` — `FIELD_DEFINITIONS` (74→~58), `FIELD_HELP`, `FIELD_FAMILIES` re-cut, `OUTFIT_DESCRIPTIONS`→garb corpus, `PALETTE_ADJECTIVES`/`PATTERN_TAILS`, the `WORN_ITEM_RES` vocabulary at `data/fields.py:2140`
- `data/constraints.py` — `CONSTRAINT_RULES` rebuilt (~801 → ~600)
- `nodes/identity_forge.py` — `_GROUP_ORDER` `nodes/identity_forge.py:362`; `_GENDER_NOUN`/`_species_subject` `nodes/identity_forge.py:368`, `nodes/identity_forge.py:1905`; `_format_prose` `nodes/identity_forge.py:1925`; `_format_json` `nodes/identity_forge.py:2442`; `_bias_skin_tone`→`_bias_pelt_color` `nodes/identity_forge.py:968`; `_STANDARD_SKIN_TONES` `nodes/identity_forge.py:581`; **delete** the `"bald"` magic value (`nodes/identity_forge.py:903`, `nodes/identity_forge.py:2075`, `_BALD_SCALP_FIELDS` `nodes/identity_forge.py:335`) and the makeup tuple block `nodes/identity_forge.py:2137`; retarget `_CONCEALED_FACE_GROUPS` `nodes/identity_forge.py:278`, `_STATURE_BODY_TYPES` `nodes/identity_forge.py:567`, the size-scale tables, the garment regexes `nodes/identity_forge.py:384`, `_performable_poses` `nodes/identity_forge.py:1063`, `_DEFERRED_FIELDS` `nodes/identity_forge.py:91`, `_EXTRA_ABSENCE` `nodes/identity_forge.py:609`; **new** ~60-line species-field → species-dict synthesis
- `data/templates.py` — `ARCHETYPES` → 24 Redwall roles, `COSTUME_SLOTS` swapped
- `data/cosplayers.py` — `COSPLAYERS` → 56 canon beasts, `_CATEGORY_FRANCHISES` rebuilt
- `data/creatures.py` — re-derived from `data/species.py`
- `nodes/identity_forge_cosplayer.py:110` — scope predicates rebuilt
- `tests/validate_data.py` — floor `>= 65` → `>= 50` (`tests/validate_data.py:112`); `_EXPECTED_GROUPS` → the new 9; `_EXPECTED_OUTFIT_STYLES` (`tests/validate_data.py:38`) → garb styles; `pelt_color_scope`/`natural_pelt_colors` assertions
- `nodes/identity_forge_vault_load.py` — ~20 lines detecting a pre-pivot `_meta` (no `species`, has `ethnicity`) and refusing with a clear message rather than half-loading
- `tests/test_redwall.py` — delete the `# PIVOT: DELETE` classes, re-fixture the rest
- `tests/frontend/main_node.test.mjs:28` — the one hand-written human field name (`hair_color_scope`)
- `pyproject.toml` version → **1.0.0**
- **Regenerate last, in this order:** `generate_js_data.py`, `dump_frontend_fixtures.py`, `generate_reference_docs.py`, `render_gallery.py --seed-manifest`. Commit their output in the same commit or the `--check` gates go red.

**The append-only `widgets_values` constraint is discharged once here, deliberately.** Cost to state in release notes: every saved workflow with an `IdentityForge*` node reloads with garbage widget values, and every pre-pivot vault entry fails to round-trip. The 1.0.0 bump is honest signalling; the vault-load guard is the difference between "breaking change" and "silently corrupt".

### Phase 5 — Creature node → Redwall bestiary (~800 lines)
Retarget `_FORM_SUPPRESS_GROUPS`/`_FORM_SUPPRESS_FIELDS`/`_SLOT_CONCEAL_GROUPS` (`nodes/identity_forge_creature.py:105`) at the new group names; grow `CREATURES` to 55. The three form tokens still make sense: Anthropomorphic = the default beast, Feral = a true animal (a real horse, a pike, Asmodeus), Subtle = a beast with one wrong feature (a Marlfox's shifting pelt).

### Phase 6 — Archetypes → Redwall roles (~1,200 lines data)
24 → 60–80. The `role` *field* and the archetype *node* are complementary: the field picks a role for a rolled beast, the archetype locks a whole coherent look (Foremole = mole species lock + molespeech + digging claws + Cavern Hole). Keep `gender`/`variants` — Abbot/Abbess and Badger Lord/Badgermum are textbook `variants` cases.

### Phase 7 — Canon roster growth (~8,000 lines, ~15 commits)
56 → 150–200 across all 22 books, **one book per commit** — each is independently green since the only gates are the roster floors and per-entry validation. Use the rich entry keys already supported: `mask`+`covers_face` for Slagar and the Marlfoxes, `size_scale`+`scale_prose` for Badger Lords and Dibbuns, `signature`/`physique` for Martin's medallion and Basil's ears, `costumes` for Martin-as-slave vs. Martin-as-Warrior. Regenerate the JS block and reference doc each commit.

### Phase 8 — Gallery renders + optional module renames (open-ended)
Render entries incrementally against a live ComfyUI. Any edit to a `gallery/*/` script must be applied to all three trios — `tests/test_gallery.py::CopiesStayInSyncTests` enforces byte-identity outside the `GALLERY CONFIG` block. Do module renames (`data/cosplayers.py` → `data/beasts.py`) last, with aliases and one mechanical import sweep, so a rename never collides with a data change.

---

## Risks

1. **Phase 4's simultaneous prose rewrite + 38-class re-fixture.** No intermediate green state; when something fails you can't tell whether the engine or the fixture is wrong. Mitigated by the Phase 2 golden harness.
2. **Constraint deadlock** from aggressive species allow-lists. Mitigated by ≥3 survivors per list and a 20,000-seed `ConstraintRepairDeadlockTests` sweep.
3. **The four `--check` gates.** All deterministic regenerations — run them last within each phase and commit their output alongside.

---

## Verification

Per phase, in order:

```bash
python tests/validate_data.py
```
```bash
python -m unittest discover -s tests -t . -v
```
```bash
python -m ruff check .
```
```bash
python scripts/generate_reference_docs.py --check && python scripts/generate_js_data.py --check && python scripts/dump_frontend_fixtures.py --check && python scripts/render_gallery.py --check
```
```bash
npm run test:frontend
```

End-to-end after Phase 4:
- `python tests/preview_cosplayer.py "Cluny the Scourge"` — confirm the canon-beast prose, including the mask sentence.
- A seed sweep asserting no `_apply_constraints` warnings across 20,000 seeds at every species × gender × wardrobe combination.
- Golden snapshot diff reviewed by eye — this is the real acceptance test for the prose rewrite.
- Load the pack in a live ComfyUI: drop a bare `IdentityForge` node (must roll a beast, not a blank), then chain Archetype → Cosplayer → Creature → Modifier and confirm downstream-wins still holds. Save and reload a workflow to confirm widget positions stick. Save to the vault and reload to confirm round-trip, and confirm a pre-pivot vault entry is refused with the new message.
- Render a handful of entries with `python scripts/render_gallery.py --kind cosplay --entry "<name>" --save-originals` and check the images actually show a beast.
