# Species node — design notes & known limitations

Reference notes for the node that ships hybrids, monsters and feral forms. These are
intentional trade-offs, not bugs — recorded so behaviour is predictable and future
changes are informed.

> **On the name.** The node id is still `IdentityForgeCreature` and the data module is
> still `data/creatures.py`, both deliberately — see [redwall-pivot.md](redwall-pivot.md).

## What it is for, now that species is a field

The main node has a `species` **field**: pick "otter" from a dropdown and you get an
otter, with its anatomy, its noun, its weapons and its dialect. So what is this node for?

Three things a field pool cannot do:

1. **Hybrids.** Graft a badger's head onto a heron's legs with an adder's tail. The
   slots are free-form prose and are deliberately *not* validated against
   `data/fields.py`, which is exactly what frees them from the field pools.
2. **Monsters and one-offs.** The Wearet, the Deepcoiler, a giant adder — beasts with
   no field vocabulary at all.
3. **Feral forms.** A real horse, a real pike, Asmodeus: an *animal* rather than a
   beast, with garb, gear and adornment suppressed.

**A wired Species node wins over the `species` field.** It is the more specific
statement, and it is how you say "not one of the forty".

## How it works

The node emits a grouped-JSON document with a **`Species & Anatomy`** group (a
`{slot: prose}` map) plus a `_meta` block carrying the `form` and the
`suppress_groups` / `suppress_fields` lists. The engine renders the anatomy through
the species prose path and suppresses the fields the creature replaces.

The forty entries are **derived from `data/species.py`**, not duplicated: the same
table feeds the `species` field, the constraint generator and this node. A typo fixed
in the mole's digging claws is fixed everywhere at once.

### The three forms

- **Anthropomorphic** (default) — the standard Redwall beast. Walks upright, wears
  clothes, holds a sword. Suppresses the Beast group, since the creature *is* the beast.
- **Feral** — a real animal. Additionally suppresses Garb, Arms & Gear and Adornment,
  and the bearing fields that assume an upright beast: a pike is not "square-shouldered"
  and a real horse is not "soft from Abbey living". Shape stays (`build`, `stature`);
  bearing and lifestyle go.
- **Subtle** — a beast with one wrong feature. Keeps the field-side description and
  only *adds* what the fields lack (limbs, wings, tail, extras); the conflicting
  replacers (head, eyes, integument) are dropped so it never describes two heads.

## Curation rules

- **Slots are prose-ready phrases**, voiced after "It has …". A singular slot carries
  its article ("a broad flat head"); a mass or plural slot does not ("sleek fur").
- **The integument is colour-free.** The hue lives in `palette` and is prepended at
  render, so recolouring does not mean fighting baked-in text. This catches real bugs:
  the fox's integument used to read "thick red fur" and rendered as "foxy red thick red
  fur".
- **`palette` must lead `palette_pool`** so the iconic colour stays reachable, and every
  palette value must be a real `pelt_color` option — otherwise the species colour bias
  silently finds no intersection and falls back to the full spectrum.
- **`furred` is explicit, not inferred.** "Legends & Monsters" holds both a Bloodwrath
  badger and a giant adder; inferring furriness from the class gave the adder whiskers.

## Known limitations

1. **Slot text is not validated.** Free-form is the point. A hybrid that reads badly is
   the author's problem, not the engine's.
2. **Hybrid coherence is the author's job.** Nothing stops you grafting wings onto a
   mole. Sometimes that is what you wanted.
3. **Feral discards a wired costume** by design. Use Anthropomorphic to keep clothing.
4. **Subtle drops head, eyes and integument** by design, so it cannot be used to
   recolour a beast — lock `pelt_color` on the main node for that.
5. **The bestiary is 40 entries.** Growth to ~55, and the Redwall monsters that deserve
   their own entries, is Phase 5 of the pivot.
