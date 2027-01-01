# ComfyUI Redwall Forge

**Woodland beasts from dropdowns — no prompt-wrangling.** Queue once and you get a coherent,
fully described Redwall beast. Queue again and you get someone completely new. Redwall Forge turns
menu choices into clean natural-language prose (straight into CLIP Text Encode) plus a structured
JSON record.

A constraint engine keeps every result sensible — no mouse swinging a badger's battleaxe, no
vermin holding an Abbey office, no Dibbun of two seasons covered in blade scars, no heron with
whiskers, and no candlelight out on the open dunes. Lock the few traits you care about; let the
rest roll.

> A seasoned ottermaid of thirty-four seasons, a Skipper of Otters, with a river-lean build, of
> middling height, hard-muscled. Her pelt is dark russet brown, pale-bellied, and glossy. She has
> bright hazel eyes, upright ears with one notch torn out, a short blunt muzzle and long white
> whiskers. She has a thick rudder tail. She wears a moss-green short river tunic in oiled hide, a
> woven grass girdle and soft hide pawwraps. She bears a plaited sling. She speaks in otter
> riverbank drawl. Standing on the north rampart of Redwall Abbey, warm early-morning light…

<table>
  <tr>
    <td align="center"><img width="190" alt="A rolled wildcat queen" src="docs/images/rolled-wildcat-queen.jpg" /></td>
    <td align="center"><img width="190" alt="A rolled hare leveret" src="docs/images/rolled-hare-leveret.jpg" /></td>
    <td align="center"><img width="190" alt="A rolled adder" src="docs/images/rolled-adder.jpg" /></td>
    <td align="center"><img width="190" alt="A rolled old hare" src="docs/images/rolled-old-hare.jpg" /></td>
  </tr>
  <tr>
    <td align="center"><sub>a mature wildcat queen<br/>of forty seasons</sub></td>
    <td align="center"><sub>a very young hare leveret<br/>of six seasons</sub></td>
    <td align="center"><sub>an old adder<br/>of sixty seasons</sub></td>
    <td align="center"><sub>an old hare<br/>of sixty seasons</sub></td>
  </tr>
</table>

<sub>Four seeds, nothing locked. Every trait above — species, life stage, garb, armour, arms,
adornment, setting — was rolled and reconciled by the constraint engine.</sub>

**Why you'll like it**

- **Coherent by design** — clashing traits get resolved for you, automatically.
- **Described five different ways** — the sentence order is drawn from the seed, so two
  beasts never read from the same template. One leads with the weapon, one with the
  costume, one with the face.
- **Single image or a turnaround sheet** — one control flips the output to a five-view
  character reference sheet: full body from the front, both sides and behind, plus a
  head-and-shoulders panel, all in one frame on a plain backdrop.
- **Or one image per view** — the **Redwall Forge Turnaround** node takes a finished
  beast (`prompt_json`) and emits a list of prompts, one per camera angle, so a single
  queue renders two, four or six full-size views of the same beast with its scene kept.
- **Sheets from one beast** — four more list nodes take the same `prompt_json`: the
  **Expression Sheet** (six or ten expressions), the **Scene Sheet** (the same beast in
  eight regions, or six places in one, each lit as that place allows), the **Outfit
  Sheet** (only garb styles its allegiance and kit permit) and **Age Progression**
  (Dibbun to elder, replacing only what each life stage rules out).
- **Browse the canon beasts** — a button on the canon-beast node opens a searchable
  picker over all 158: type a name, species, book, office or garment, narrow by book,
  species or sex, and click a card. No thumbnails and no network access.
- **Reproducible** — seed-driven, so a beast you liked comes back exactly.
- **Yours to steer** — every field is roll it, lock it, or leave it out.
- **Zero dependencies, fully offline** — no LLM, no API keys, no model downloads.

Built on the ComfyUI **V3 API** (`comfy_api.latest`). Category: `conditioning/character`.

---

## What it generates

Sixty-five fields across nine groups, every one of them Redwall:

| Group | What it covers |
|---|---|
| **Beast** | species, sex, life stage (Dibbun → elder), age in seasons, allegiance, homeland |
| **Species & Anatomy** | pelt colour, pattern and condition, markings, tail, ears, paws |
| **Bearing** | build, stature, condition, posture, battle scars and where they show |
| **Head & Features** | head shape, muzzle, eyes, brow, whiskers, teeth, jaw |
| **Garb** | 30 styles — Abbey habit, Recorder's robe, infirmary dress, Friar's kitchen dress, Long Patrol mess dress, Salamandastron forge gear, Guosim river rig, Rhulain sea dress, Juska tribal dress, corsair plunder… plus colour, fabric, surcoat, cloak, headgear, pawwear, pawwraps and girdle |
| **Arms & Gear** | 88 weapons, 44 armours, 26 shields, 32 sidearms, what is carried in paw, what rides on the back |
| **Adornment** | medallion, ear-rings, arm-ring, tail-ring, charm, piercings, clan or office badge |
| **Manner** | office, dialect, temperament, expression |
| **Setting & Shot** | 142 Redwall locations, lighting, pose, framing, composition, season, mood |

**Sixty-six species** across seven classes — Woodlanders, Riverbeasts, Warriors of the Mountain,
Birds, Vermin, Coldbloods, and Legends & Monsters. Each one carries its own anatomy, its
sex-and-species noun (mousemaid, molewife, haremaid, Badger Lord), its natural pelt palette, the
weapons it can plausibly wield, its dialect and its scale.

### Optional layers

Four preset nodes stack in front of Redwall Forge. Each is optional and passes through when set to
`None`, so you can leave them all wired and just toggle.

- **Role** (`IdentityForgeArchetype`) — 68 Redwall offices and trades: Abbot, Abbey Champion, Cellarhog,
  Foremole, Skipper of Otters, Guosim Log-a-Log, Badger Lord, Long Patrol Colonel, Searat Corsair,
  Vermin Warlord, Marlfox…
- **Canon Beast** (`IdentityForgeCosplayer`) — 158 named characters across all twenty-two novels, each with a
  hand-written, book-checked description. Matthias, Cornflower, Constance, Basil Stag Hare, Cluny
  the Scourge, Martin the Warrior, Tsarmina, Mariel Gullwhacker, Gabool the Wild, Lord Brocktree,
  Deyna the Taggerung, Vilaya the Sable Quean…
- **Species** (`IdentityForgeCreature`) — hybrids, monsters and feral forms: graft a badger's head
  onto a heron's legs, or roll a Wearet, a Deepcoiler or a giant adder.
- **Modifier** (`IdentityForgeModifier`) — tweak one field or a whole group.

### What the layers look like

<table>
  <tr>
    <td align="center"><img width="150" alt="Matthias" src="docs/images/matthias.jpg" /></td>
    <td align="center"><img width="150" alt="Cluny the Scourge" src="docs/images/cluny-the-scourge.jpg" /></td>
    <td align="center"><img width="150" alt="Constance" src="docs/images/constance.jpg" /></td>
    <td align="center"><img width="150" alt="Warbeak" src="docs/images/warbeak.jpg" /></td>
    <td align="center"><img width="150" alt="Vilaya the Sable Quean" src="docs/images/vilaya-the-sable-quean.jpg" /></td>
  </tr>
  <tr>
    <td align="center"><sub><b>Matthias</b><br/><i>Redwall</i></sub></td>
    <td align="center"><sub><b>Cluny the Scourge</b><br/><i>Redwall</i></sub></td>
    <td align="center"><sub><b>Constance</b><br/><i>Redwall</i></sub></td>
    <td align="center"><sub><b>Warbeak</b><br/><i>Redwall</i></sub></td>
    <td align="center"><sub><b>Vilaya</b><br/><i>The Sable Quean</i></sub></td>
  </tr>
</table>

<sub>Canon Beast node — 158 named characters, each with a hand-written, book-checked description.</sub>

<table>
  <tr>
    <td align="center"><img width="150" alt="Badger Lord" src="docs/images/badger-lord.jpg" /></td>
    <td align="center"><img width="150" alt="Foremole" src="docs/images/foremole.jpg" /></td>
    <td align="center"><img width="150" alt="Otter" src="docs/images/otter.jpg" /></td>
  </tr>
  <tr>
    <td align="center"><sub><b>Badger Lord</b><br/>Role node</sub></td>
    <td align="center"><sub><b>Foremole</b><br/>Role node</sub></td>
    <td align="center"><sub><b>Otter</b><br/>Species node</sub></td>
  </tr>
</table>

<sub>All sample images rendered from this pack's own output with no hand-editing of the prompt.
Your model will not reproduce them exactly — a t2i model is not seed-stable across checkpoints,
and the prose, not the picture, is what this pack guarantees.</sub>

Browse the full lists: [canon beasts](docs/reference/cosplayers.md) ·
[roles](docs/reference/archetypes.md) · [species](docs/reference/creatures.md).

---

## Install

Drop the folder into ComfyUI's `custom_nodes/` and restart. There is nothing to `pip install` —
the pack uses only the Python standard library plus the ComfyUI V3 API that ships with ComfyUI.

---

## Using it

Wire the main node's `prompt_text` output into a CLIP Text Encode. `prompt_json` carries the same
character as structured data, which is what the vault stores and what an LLM chain can read.
`subject_text` is the beast and its kit only, with no pose, expression, place, lighting or
framing, for a workflow that writes its own scene.

Every field widget offers **Random** (roll it), a concrete value (lock it) or **None** (leave it
out). Two master buttons at the top of the node set every field at once.

**Controls**, which are read from their toggle and never described:

- `seed` — the whole beast is a function of this.
- `gender` — Female / Male / Any.
- `wardrobe` — whether garb follows the beast's sex or deliberately mixes.
- `size_scale` — manual scale override. On `Auto` the **species** supplies it, so a badger is
  towering and a shrew is tiny without you doing anything.
- `pelt_color_scope` — `Natural only` keeps to born colours; `Full spectrum` also allows the dyed
  and daubed pelts a Marlfox or a Doomwyte masker turns up in.
- `accessory_density` — how much adornment and gear a beast carries.
- `location_setting` — indoor, outdoor, or a plain backdrop for a reference sheet.
- `render_layout` — `Single image`, or `Turnaround sheet` for five views of the same
  beast in one frame. The sheet replaces the location, lighting, pose, framing,
  composition, season and mood: each of those describes a single photograph and
  fights a reference sheet. They are still rolled and still recorded in `prompt_json`,
  so the same character re-rendered as a single image gets its scene back.
  **Set a wide canvas for it** — 1536x768 or 1344x768. The node does not control
  image dimensions; that is your `EmptyLatentImage`.
- **No random footwear.** `pawwear` always rolls `bare paws`, in every era: shoes and boots
  on a paw render as one shoe and one bare foot. Pick a value in `pawwear` to put one on.
- `era` — `Redwall` (the default) is the world of the books. `1930s` swaps the random
  clothing, headgear, adornment, weapons, carried gear, places and lighting for that
  decade's: a pinstriped stoat with a violin case in a speakeasy. `Modern` does the same
for the present day (a fox in a sweatshirt at a bus shelter) and `Sci-fi` for the future
(an otter in a flight suit on a starship bridge, the one era with armour). Species, pelt, build,
  role and dialect do not change. `Any era` picks one per seed. A field you
  lock keeps your value whatever the era. Nothing about a `Redwall` roll changed when
  eras were added, so old seeds still give the same beast.

Full walkthrough in [docs/usage.md](docs/usage.md).

---

## The vault

`IdentityForgeVaultSave` stores a finished beast (and optionally its image); `IdentityForgeVaultLoad`
recalls it as a preset you can chain. A recalled beast round-trips exactly — the same fields, at a
different seed.

> [!WARNING]
> **A vault entry saved before 1.0.0 cannot be recalled.** Those describe humans, and none of their
> fields exist any more. Vault Load detects them and refuses with a message rather than silently
> dropping every trait and rolling a random beast in their place. Keep them by pinning the pack to
> `0.92.0`, or delete them.

---

## Upgrading from 0.x

**1.0.0 is a breaking change, on purpose.** This pack began as *Identity Forge*, a human person
generator, and 1.0.0 replaces that domain wholesale while keeping the engine.

What that costs you:

- **Saved workflows lose their widget values.** ComfyUI stores widget values *positionally*, and
  the field schema was rebuilt from scratch. Re-set the widgets on any `IdentityForge*` node in an
  existing workflow.
- **Pre-1.0.0 vault entries stop working**, as above.

What it deliberately does *not* cost you: node ids, the `conditioning/character` category, the
vault routes and the on-disk vault path are all unchanged, so your graphs still *load* and your
links still connect.

The pivot is documented end to end in [docs/redwall-pivot.md](docs/redwall-pivot.md).

---

## Development

Run the tests with (`pytest` also works):

```bash
python -m unittest discover -s tests -t . -v
```

The `-t .` is load-bearing. Other gates:

```bash
python tests/validate_data.py
```
```bash
python -m ruff check .
```
```bash
npm ci && npm run test:frontend
```

After a data change, regenerate and commit the derived files:

```bash
python scripts/generate_reference_docs.py && python scripts/generate_js_data.py && python scripts/dump_frontend_fixtures.py
```

The prose writer has a golden snapshot. When output *should* change, regenerate it and review the
diff by eye — an unreviewed regeneration launders a regression into the baseline:

```bash
python tests/test_golden.py --regenerate
```

Architecture and the reasoning behind the constraint engine:
[docs/architecture.md](docs/architecture.md).

---

## Credits and licence

The pack is MIT licensed. It is a fork of
[comfyui-identity-forge](https://github.com/EnragedAntelope/comfyui-identity-forge) by
EnragedAntelope, whose constraint engine, preset-chaining and vault it keeps.

Redwall, Mossflower, Salamandastron and its characters are the creation of **Brian Jacques**. This
is unofficial fan-made tooling with no affiliation to, or endorsement by, the Redwall estate or its
publishers.
