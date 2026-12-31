# AGENTS.md — comfyui-redwall-forge

A character creator for ComfyUI. Builds coherent, seed-reproducible characters from dropdown menus with a constraint engine that prevents clashing traits. Zero dependencies, fully offline — no LLM, no API keys. Built on ComfyUI V3 API (`comfy_api.latest`), category: `conditioning/character`.

**Docs: `docs/architecture.md` (deep reference — read it before engine/data changes)**

## The pivot — read this first

This pack was **comfyui-identity-forge**, a human person generator. At **1.0.0** its domain was replaced wholesale with **Redwall** — anthropomorphic woodland beasts from Brian Jacques' novels. The engine was kept; everything it describes changed.

- **Plan of record:** `docs/redwall-pivot.md`. Read it before any data or engine change.
- **Where we are:** Phases 0-7 of 8 are done. The Redwall domain is live and the rosters are grown. Remaining: **Phase 8 only** — gallery renders, which need a running ComfyUI and a GPU.
- **Deliberately unchanged, do not "clean up":** the seven `node_id=` values (`IdentityForge`, `IdentityForgeCosplayer`, …), `category="conditioning/character"`, the `/identity_forge/vault/*` routes, the on-disk vault path, JS filenames, JS extension names, the `[IdentityForge*]` log prefixes, and the module names `data/cosplayers.py` / `data/creatures.py`. All are serialized into users' saved state or would have collided with the schema reset.
- **The accepted breaking change:** 1.0.0 rebuilt `FIELD_DEFINITIONS` from scratch, which discharged the append-only `widgets_values` rule. Saved workflows lose their widget values and pre-1.0.0 vault entries are refused by `nodes/identity_forge_vault_load.py` rather than half-loaded. **The append-only rule is back in force from 1.0.0** — add new fields at the end of `_FIELDS` in `data/fields.py`.
- **Node roles now:** Cosplayer → named canon beasts; Archetype → Abbey/horde roles; Creature → species, hybrids and monsters.

## Current state

_Last verified: 2026-12-31 (1.3.0)_

- **Upstream sync (1.2.0):** upstream `EnragedAntelope/comfyui-identity-forge` is at 2.20.1 and **cannot be merged** — the domain was replaced, so 29 files conflict. Domain-agnostic fixes are ported by hand; add the remote with `git remote add upstream https://github.com/EnragedAntelope/comfyui-identity-forge.git`. Ported so far: the NaN `fingerprint_inputs` removal, the vault data-safety and route fixes, Vault Load `validate_inputs`, the pytest stub fix. Ported in 1.3.0: the Turnaround node. Not ported, by choice: the roster picker, the Expression/Outfit/Scene/Age sheet nodes, the rule index (the fork resolves a character in under 1 ms), schema-order `widgets_values`. **The two packs share their `node_id`s, so they cannot both be installed in one ComfyUI.**
- **Turnaround node (1.3.0, eighth node, `IdentityForgeTurnaround`).** Takes `prompt_json`, replays it through `IdentityForge.execute` once per view with only `shot_type` (and optionally `pose`) overridden, and emits `prompt` and `view_label` as lists, so one queue renders one image per view. It depends on vault recall being exact (see the next bullet). The straight-back view omits the face fields; a bird or reptile keeps its head in species slots, so its back view still mentions it. It complements `render_layout`, which puts five panels on one image.
- **1.3.0 engine changes.** The pelt is re-drawn on its own RNG stream (`_PELT_STREAM`) when the solver re-picks the species. `merge_preset_documents` drops every costume key under a Feral Creature and only the size tier under an upright Creature of a different species. The giant-scale `build` filter works again (it keyed on the old `body_type`). `_COSTUME_SUPPRESSED_EXTRAS` still names only pre-pivot fields and so does nothing: re-pointing it at `cloak`/`headgear`/`girdle` would change every canon beast and is undecided.
- **Widget values survive save and reload on frontend 1.62.3** for every node, including the Cosplayer's seed mode — checked live, so upstream's `dodgeUpstreamMigrationBug` workaround is not needed here.
- **Vault recall carries the species payload.** `_format_json` writes `size`, `suppress_groups`, `suppress_fields` and `from_field` into `_meta` and `_parse_archetype_json` reads them back; `tests/test_recall.py` pins it through `IdentityForge.execute`. `tail` is both a field and an anatomy slot — the parser reads a saved `tail` as the slot when the species suppresses the field. Entries saved before 1.2.0 lack the keys and recall with missing pelt/head sentences until re-saved.
- **Status:** Redwall domain live at v1.3.0. Published to the Comfy Registry via `.github/workflows/publish_action.yml`, which fires on a `pyproject.toml` change on `main` — bump the version on every functional commit or the release never ships. CI (`.github/workflows/ci.yml`) is deliberately dependency-free. **`PublisherId` is still upstream's**; set your own before publishing.
- **Shipping:** 65 fields in 9 groups (four of them controls); 66 species across 7 classes; 914 constraint rules, most generated from the species table; 158 named canon beasts across all 22 novels; 68 Redwall roles; 142 locations; 88 weapons / 44 armours / 26 shields / 32 sidearms; 30 garb styles / 306 garment phrases per gender. Dual prose/JSON output, the save/load vault, and the four preset layer nodes all work as before.
- **`render_layout` is a control, and the turnaround sheet REPLACES the Setting & Shot tail.** `_SHEET_SUPPRESSED` in `nodes/identity_forge.py` drops location, lighting, season, shot_type, composition, mood and pose from the prose — each describes one photograph and contradicts a five-panel sheet — but they stay in `prompt_json`, so a recall re-rendered as a single image gets its scene back. `expression` deliberately survives (the face panel). The sheet clause is its own prose block pinned at position 1 in every plan; late is ignored. The node does NOT set image dimensions — a sheet needs a wide canvas (1536x768 or 1344x768), set on `EmptyLatentImage`.
- **Prose shape is seed-chosen, not fixed.** `_PROSE_PLANS` in `nodes/identity_forge.py` holds five orderings (`portrait` keeps the plurality, then `armed`/`costume`/`face`/`bearing`); `_format_prose` tags each sentence with a block key via `emit()` and a stable sort applies the plan at the join. Three invariants are enforced by `_check_prose_plans()` at import: lead first, scene last, mask immediately before garb. The plan is drawn from `random.Random(seed ^ _PLAN_STREAM)` — **a separate stream on purpose**, so the plan cannot shift a field draw and the golden diff stays pure reordering. `ProsePlanTests` pins all of it.
- **Anything keyed off `garb_style` must be updated when a style is added.** Three tables key off it — `_GARB_BANNED_BY_ALLEGIANCE`, `_UNARMOURED_GARB` and `PAWWEAR_BY_STYLE` in `data/constraints.py` — and none of them errored when the pool went 14 → 30, because a missing key is not invalid, it is simply no rule. `PAWWEAR_BY_STYLE` now raises at import on a style with no allow-list; the other two are still by hand.
- **Weapons are opted in by FAMILY, not per species.** `redwall_pools.WEAPON_FAMILIES` names eleven families (`farm`, `bow`, `sling`, `heavy`, `crude`, `cruel`, `naval`, `water`, `dig`, `natural_bird`, `natural_cold`); `_WEAPON_FAMILIES_BY_SPECIES` in `data/species.py` opts each beast in. Because the per-species allow-list is compiled into its *complement* as exclusion rules, a weapon no family reaches is a dead option. Species with a one-weapon identity (`mole`, `Gloomer`, the serpents and fish) are deliberately absent from that map — their rule is a cheap *requirement*, and a second value would flip it to an 87-value exclusion. The loop raises rather than doing it silently.
- **Two species are not canon:** `brown bear` and `black bear`. Redwall has no bears — the badger holds that niche. They were added on request, weighted 0.15, filed under Legends & Monsters, and removing them is two dict deletions plus their `data/fields.py` weights.
- **What the constraint engine enforces:** weapons and dialect by species, offices by allegiance and species, garb by allegiance, pawwear by garb, life-stage coherence (a Dibbun carries nothing and bears no scars), anatomy by species (a heron has no whiskers; its integument is *plumage* and takes a plural verb), and location x lighting coherence.
- **Engine changes worth knowing about**, all made during the pivot and all with tests pinning them:
  - `_conflicting_trigger_values` is now applied **symmetrically**. The unlocked re-pick branch used to ignore what a *locked* field forbade of its target, so a role rule could re-pick a species that broke a weapon lock.
  - The **deferred fields** (`battle_scars`, `scar_placement`) are drawn after the solver, so they are filtered through the exclusions that are firing. Without it the Dibbun rules were inert.
  - `"Species & Anatomy"` is a **populated field group** now, not a synthetic one. The JSON writer **merges** the anatomy slots into it rather than assigning over it, and `_parse_archetype_json` **splits** the group back into fields and slots. Getting either wrong silently drops seven fields.
  - A **vault recall** keeps the garb fields that composed its costume string; only a *preset* costume drops them.
- **README sample images** live in `docs/images/` (12 files, ~420 KB, 380px JPEG) and are referenced by relative path. They are the exception to "gallery images live only on gh-pages" — the README has to render on the Registry and on a fresh clone. Regenerate them by downscaling from `gallery/.render_out/`.
- **Rendering the gallery on a machine that is not the original author's:** the settings baked into `gallery/cosplay/Krea2_IdentityForge_CharacterCycle.json` name a text encoder, VAE and turbo LoRA that only exist on the upstream author's instance. Put the local stack in `scripts/render_config.json` (gitignored, overrides the workflow) and pass `--url`. On this machine that is `Krea2\krea2_turbo_bf16.safetensors` + `qwen3vl_4b_fp8_scaled.safetensors` (CLIPLoader `type: krea2`) + `Qwen_Image-VAE.safetensors`, LoRA strength 0, 8 steps, cfg 1, euler/simple, 832x1216. The `comfy-draftsman` MCP's `get_model_guidance` is what identifies that stack — use it rather than guessing.
- **Known gaps / next steps:** the gallery has 9 rendered images out of 281 — the rest of `gallery/render_manifest.json` is seeded `pre-existing`, so `--check` is green but those entries have no image. Finishing them is Phase 8 and costs hours of GPU. Roster depth is uneven (6 entries in the thinnest book, 17 in the fullest) and the gender split is 106 male / 52 female, which tracks the books but could be closer. `GENDER_POOLS` generates empty (Redwall garb is barely sexed), so the frontend's gender re-scope path is inert on shipped data and its jsdom test asserts that rather than pretending to exercise it. `pytest` works since 1.2.0 (root `conftest.py` plus a stub that exports `ComfyExtension`), but only from a checkout folder whose name is not a valid Python identifier — the hyphenated default is fine. `python -m unittest discover -s tests -t . -v` stays the documented command and the CI entry point (the `-t .` is load-bearing).

## Architecture in 60 seconds

- **One species table, five consumers.** `data/species.py` is the keystone: 40 beasts, each with anatomy slots, sex-and-species nouns, a pelt palette, a weapon allow-list, a dialect and a scale. It feeds the `species` FIELD, the prose path, the generated constraint rules, the pelt-colour bias and the Creature node's bestiary. Nothing duplicates it.
- **Data-driven constraint engine.** `data/redwall_pools.py` holds the option pools; `data/fields.py` assembles them into `FIELD_DEFINITIONS` (it is built, not typed out); `data/constraints.py` generates ~650 rules mostly by inverting allow-lists. `nodes/identity_forge.py` resolves it all into prose + JSON.
- **Preset layer nodes.** Optional nodes stack in front of the main node: Archetype (Redwall roles), Creature (species, hybrids, monsters), Modifier (field tweaks), Cosplayer (named canon beasts with book-checked descriptions).
- **ComfyUI frontend extensions.** `js/` modules provide the group headers, the book filter and the vault UI.
- **Generated reference docs.** `docs/reference/*.md` are regenerated from data by `scripts/generate_reference_docs.py` — commit them after data changes.
- **Gallery on `gh-pages`.** Sample renders live on the `gh-pages` branch only; `gallery/.gitignore` blocks images from `main`.

## Layout

| Directory | Purpose |
|-----------|---------|
| `data/` | `species.py` (the keystone table), `redwall_pools.py` (option pools), `fields.py` (assembled schema), `constraints.py` (generated rules), `cosplayers.py` (named canon beasts), `templates.py` (roles), `creatures.py` (bestiary view), user options |
| `nodes/` | Engine + main node, cosplayer/creature/archetype/modifier nodes, vault save/load, turnaround |
| `js/` | ComfyUI frontend extensions (group headers, vault UI, canon-beast book filter) |
| `tests/` | Data validation, engine/creature/vault/gallery tests, a `comfy_api` stub (`comfy_stub/`) so node classes define outside ComfyUI, and a jsdom frontend suite (`frontend/`) |
| `scripts/` | Reference doc generator, JS data sync generator, frontend schema fixture generator, gallery renderer + hash gate |
| `docs/` | Usage, architecture (deep reference), the pivot plan of record, canon-beast/species notes |
| `gallery/` | Sample render manifests and build scripts (images on `gh-pages` only) |

## Build / test / run

```bash
# Validate data integrity
python tests/validate_data.py

# Run all tests (-t . is required, see Conventions; pytest also works)
python -m unittest discover -s tests -t . -v

# Frontend jsdom suite (separate toolchain: npm ci once, then this)
npm run test:frontend

# Regenerate reference docs after data changes
python scripts/generate_reference_docs.py

# Regenerate the JS data blocks (GROUP_ORDER/FIELD_TO_GROUP/GENDER_POOLS in
# identity_forge.js, COSPLAYER_FRANCHISES in identity_forge_cosplayer.js)
python scripts/generate_js_data.py

# Regenerate the frontend test fixture after a node schema change
python scripts/dump_frontend_fixtures.py

# Check reference docs / JS data / frontend fixture are in sync (CI/pre-commit)
python scripts/generate_reference_docs.py --check
python scripts/generate_js_data.py --check
python scripts/dump_frontend_fixtures.py --check

# Check every roster entry's gallery image matches its current text (CI).
# Network-free. Rendering the ones it reports needs a running ComfyUI:
#   python scripts/render_gallery.py --missing --save-originals --publish
python scripts/render_gallery.py --check
```

## Conventions & gotchas

- Zero dependencies. Python ≥3.10. No pip installs required — pack drops into ComfyUI's `custom_nodes/`.
- Working principles (from `docs/architecture.md`): no bloat, no duplication, docs stay accurate, tooltips stay current, curate don't hoard.
- After data changes: run `python scripts/generate_reference_docs.py` and commit the refreshed `docs/reference/*.md`.
- The data modules are large — always grep existing keys before adding a character/creature/archetype.
- Test fake keys in secret-scan must be realistic but contain "EXAMPLE" to hit the allowlist.
- Gallery images live ONLY on `gh-pages`; the manifest is rebuilt from published files (never deletes).
- Always run tests with `-t .` (`unittest discover -s tests -t . -v`). Without it, `tests/__init__.py` — which registers the `comfy_api` stub before any node module can import it — never runs first, and node-class-dependent tests silently behave as if ComfyUI were unavailable.
- After a node schema change (`define_schema()` in `nodes/*.py`): also run `python scripts/dump_frontend_fixtures.py` and commit the refreshed `tests/frontend/fixtures/nodes.json`.

## Security

This file is **public-safe by default**. Never add local paths, credentials, personal data, infrastructure details, or subscription info.

Before pushing: run the maintainer's AGENTS.md denylist checker (kept outside this repo,
not a tracked file here) against `AGENTS.md` and `CLAUDE.md` — it must exit 0.

Deep design rationale, working principles, and data schemas: `docs/architecture.md`.

## Maintenance

**Update rule:** When you change the architecture, build/test commands, or conventions, update this AGENTS.md in the same commit. Keep under 200 lines. Link to `docs/architecture.md` for detail.

**CLAUDE.md:** One-line shim: `@AGENTS.md`.

**New-repo rule:** Create AGENTS.md in the first session a new repo is worked on.

**No-overlap rule:** Explanatory prose lives in one file. AGENTS.md = agent-facing summary; `docs/architecture.md` = deep reference. Identical build/test commands may be restated verbatim. Explanatory prose must not be duplicated — link instead.
