# Redwall Forge — usage guide

The full reference for the main node's controls, locking, constraints, custom options, and field
set. For the overview, install and node chaining, see the [README](../README.md). Per-node design
notes live in [cosplayer-notes.md](cosplayer-notes.md) and [creature-notes.md](creature-notes.md);
the system map is in [architecture.md](architecture.md), and the story of how this pack became a
Redwall creator is in [redwall-pivot.md](redwall-pivot.md).

## Controls

The widgets at the top of the main node steer the whole beast. They are *controls*: read from
their toggle, never randomized, and never described in the output.

| Control | Default | Effect |
| --- | --- | --- |
| `seed` | randomize | Reproducibility. Auto-randomizes each run; set to *fixed* to repeat. Not written to the JSON. |
| `gender` | Any | Sex, which drives the pronoun **and the noun** — mousemaid vs mouse, Badger Mother vs Badger Lord. `Any` rolls a coherent male or female each run (a 50/50 coin-flip). Defers to a connected preset's sex. To get fully mixed output with neutral *they/them*, set `wardrobe` to `Any` as well. |
| `wardrobe` | Match gender | Which garment buckets the garb draws from. `Match gender` follows the rolled sex; `Feminine`/`Masculine` force one; `Any` mixes. Redwall garb is barely sexed — a habit is a habit — so most styles draw from a shared unisex bucket and this control matters less than it did for humans. |
| `size_scale` | Auto | Manual scale override: tiny, small, middling, large, towering. On `Auto` the **species supplies it**, so a badger is towering and a shrew is tiny with no input from you. When a scale is in play the framing and location narrow to shots that can actually show it — a Badger Lord in an extreme close-up just reads as an ordinary beast. |
| `pelt_color_scope` | Natural only | `Natural only` keeps to born colours. `Full spectrum` also allows the dyed and daubed pelts — Marlfox grey, Juska warpaint, Doomwyte chalk. |
| `accessory_density` | Balanced | How often adornment and gear appear: `None` (bare), `Minimal`, `Balanced`, `Maximal`. Drop it for clean portraits without locking fields by hand. |
| `location_setting` | Any indoor/outdoor | Restrict the random scene. `Indoor`/`Outdoor` narrow to real places; `Plain backdrop` forces a limewashed wall or undyed linen plus neutral light, for a reference sheet. A locked location wins. |
| `era` | Redwall | Which period the random clothes, gear, places and lighting come from. `1930s`, `Modern` and `Sci-fi` are the other eras; `Any era` picks per seed. Locked fields are never changed by it. It is the last control in the list, because controls are saved by position. |
| `set_all_fields` | Off | `All to None` blanks every field still on `Random`, so only what you lock appears — a one-click "start from nothing". A wired costume and a canon beast's signature look are kept. |

## How locking works

A field's dropdown value *is* its lock state — there is no separate lock button:

- **Random** — the engine rolls it.
- **A concrete value** — locked. The engine will not overwrite it.
- **None** — deliberately omitted. It is left out of both the prose and the JSON, and the omission
  is recorded so the vault can restore it.

**Locks always win.** When a lock contradicts a rule, the engine re-rolls the *other* side rather
than quietly rewriting your choice. Lock `weapon` to a battleaxe and the **species** moves to a
badger, because a badger is what can lift one. That is the constraint engine's contrapositive
repair, and it is why locking one field can visibly change another.

## What the constraint engine enforces

Around 770 rules, most of them generated from the species table rather than hand-written:

- **Weapons by species.** A mouse gets a short sword, a sling, a dagger or a quarterstaff. A badger
  gets a battleaxe, a war hammer or a great war-club. A mole fights with its digging claws and
  nothing else.
- **Dialect by species.** Moles speak molespeech, hares speak Patrol regimental, Guosim shrews
  bluster, searats talk cant.
- **Offices by allegiance and species.** No vermin holds an Abbey, Patrol or Guosim office. A
  Foremole is a mole, a Cellarhog is a hedgehog, a Badger Lord is a badger.
- **Garb by allegiance.** A searat does not wear an Abbey habit; a habit is not worn under plate.
- **Life stage.** The season count matches the stage, and a Dibbun carries no weapon, no armour and
  no battle scars — nor a pelt "patchy with age".
- **Anatomy by species.** A heron is described by its beak, not by whiskers and a muzzle. Its
  integument is *plumage*; an adder's is *scales*, and they take a plural verb.
- **Setting.** No open-sky light indoors, no window light without a window, no firelight without a
  hearth, no forge-glare outside the forge.

When a rule cannot be satisfied the engine prints a warning naming the field, and keeps your lock.

## Adding your own options

Drop a `user_options.json` in the pack root (see `user_options.example.json`). It can extend any
field's pool and register new garb styles, roles, species and named beasts, and it survives a
`git pull`. Control fields cannot be extended — their values are wired to the widget.

## The field set

Sixty-five fields in nine groups. The widget order follows the group; the *prose* order is separate and
fixed in the engine, because the sentence plan is not the same shape as the UI.

Run `python scripts/generate_reference_docs.py` to regenerate the full value lists, or read them
directly: [canon beasts](reference/cosplayers.md) ·
[roles](reference/archetypes.md) · [species](reference/creatures.md).

## Chaining the preset nodes

```
Role ──▶ Canon Beast ──▶ Species ──▶ Modifier ──▶ Redwall Forge
```

Each is optional. **The node closest to Redwall Forge wins** any conflict, field by field — and,
since 0.92.0, that holds for the costume metadata too, so chaining one masked beast into another
does not render the first one's mask over the second's garb.
