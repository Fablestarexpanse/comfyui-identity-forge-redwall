# Canon Beast node — design notes & known limitations

Reference notes for the node that ships the named characters of Redwall. These are
intentional trade-offs, not bugs — recorded so behaviour is predictable and future
changes are informed.

> **On the name.** The node id is still `IdentityForgeCosplayer` and the data module
> is still `data/cosplayers.py`. Both are deliberate: the id is serialized into every
> saved workflow, and renaming the module would have collided with the Phase 4 schema
> reset. The *semantics* changed at 1.0.0 — see [redwall-pivot.md](redwall-pivot.md).

## Cosplayer vs. canon beast

The human pack's version of this node dressed a randomized person in a character's
**costume**. This one is different in a way that matters: a canon beast **is** the
beast. Matthias is a mouse, Cluny is a rat, and the entry says so.

That single `species` key is what the whole constraint engine hangs off. Once it is
locked, Cluny cannot be given a mouse's short sword, cannot speak molespeech, and
cannot hold an Abbey office — none of which the entry has to state, because the rules
derive it all from the species and the allegiance.

## How it works

The node emits the same grouped-JSON document the Role node does and wires into the
main node's `archetype_json` socket. An entry is stored as:

- **`species`** — the beast. Must be a `data/species.py` entry.
- **`costume`** — free-form prose for what it wears. Unlike the garment corpus in
  `data/fields.py`, this DOES carry its article: it is a finished costume, not a
  phrase to compose a colour and fabric onto.
- **`signature`** — a small field map that is always applied (eyes, role, allegiance).
- **`physique`** — a field map applied only in Full character mode (build, stature).
- **`prop`** — an optional free-form signature object, off by default.

Two look levels:

- **Costume only** (default): species, costume and signature. Bearing and setting roll.
- **Full character**: also locks the physique for a faithful silhouette.

## Masks

An entry sets **`covers_face: True`** when the head is concealed — Slagar's harlequin
hood, the Sable Quean's veil, a Marlfox's chalk-and-ochre paint, Cluny's ruined face.
The head text lives in a separate **`mask`** string, kept *out* of `costume`.

This separation is load-bearing and was learned the hard way. Appending the head to
the costume made it the last item of a "He wears …" list, and t2i models reliably
rendered the garments and ignored the head. The mask is now voiced as **its own
sentence, before the clothing**, using *has* rather than *wears* — because a mask slot
describes what the head **is**, not something worn on top of it.

A masked beast also has its head-feature fields and its expression suppressed: a
facial expression behind a moulded head is a contradiction. A widget lock overrides
that; a preset's own signature does not.

## Scale

`size_scale` (`giant` / `tiny`) pairs with a hand-authored `scale_prose` phrase that
replaces the `stature` value, so it lands in the **lead sentence** rather than
somewhere weaker. When a scale is in play the framing and location narrow to shots
that can show it.

`scale_prose` must use **concrete description, never a comparison object**. "beside a
towering oak" makes the model render the oak; "the size of a mouse" renders a mouse.
`validate_data.py` rejects both.

## Random scopes

The dropdown offers scopes as well as names, all derived from the entries rather than
from a hand-maintained list, so they self-maintain as the roster grows:

`Vermin` · `Goodbeasts` · `Warriors` · `Masked` · `Badger Lords and giants` ·
`Dibbuns and tiny beasts` · `Redwall Abbey` · `Long Patrol and Salamandastron` ·
`Searats and corsairs`, plus the five publication arcs and every individual book.

`Vermin`/`Goodbeasts` read the species table, so a redeemed vermin can be moved by
editing one field rather than by adding a flag to the entry.

## Known limitations

1. **The beast's sex does not force the node's gender.** The main node's `gender`
   control still wins, which is what lets you deliberately render a female Matthias.
   The entry's own sex is emitted in `_meta` and is used when gender is `Any`.
2. **57 entries across 12 books** is a seed, not a finished roster. Growth is Phase 7
   of the pivot: one book per commit. Ten of the twenty-two novels have no entries yet.
3. **Costume text is not validated against the field pools.** It is free-form prose by
   design — that is what lets an entry describe something no pool contains. The cost is
   that a costume naming a belt will render a belt whatever the `girdle` field says.
4. **Alternate looks (`costumes`) are picked by seed, not chosen.** There is no widget
   to select "Martin as slave" over "Martin as Warrior"; re-roll until you get it.
