"""Redwall bestiary for the Creature node — species, hybrids and monsters.

The anatomy itself lives in ``data/species.py`` and is imported here rather than
copied: the same forty entries feed the ``species`` FIELD on the main node and
the Creature node's slot picker, and duplicating them is how a fixed typo gets
fixed in only one of two places.

What the Creature node adds on top of the plain species field is the part a
field pool cannot do:

* **Hybrids.** Pick a badger's head, a heron's legs and an adder's tail. The
  slots are free-form prose and are deliberately *not* validated against
  ``data/fields.py``, which is what frees them from the field pools.
* **Monsters and one-offs.** The Wearet, the Deepcoiler, a giant adder --
  beasts with no field vocabulary at all.
* **Feral forms.** A real horse, a real pike, Asmodeus: an animal rather than a
  beast, with the Clothing and Adornment groups suppressed.

Schema per entry (keyed by creature name)::

    "otter": {
        "class":      "Riverbeasts",          # which "Random - <class>" pool it joins
        "palette":    "dark russet brown",     # default colour, applied to the integument
        "palette_pool": [...],                 # optional seed-varied alternatives
        "head":       "a broad flat head with small round ears",
        "eyes":       "bright dark eyes",
        "integument": "sleek water-shedding fur",   # colour-free; palette colours it
        "arms":       "long muscular arms",         # optional
        "hands":      "broad webbed paws",          # optional
        "legs_feet":  "webbed footpaws",            # optional
        "tail":       "a thick rudder tail",        # optional
        "wings":      None,                          # optional
        "extras":     "a paler throat",              # optional
    }

Curation rules live in ``data/species.py``; this module only reshapes.
A ``user_options.json`` "creatures" section can still add entries by hand.
"""
from __future__ import annotations

from .redwall_pools import CREATURE_CLASSES as _CREATURE_CLASSES
from .species import SPECIES_SLOTS, creatures_view

#: Class ordering — also the order of the "Random - <class>" pools in the node.
#: Re-exported from ``redwall_pools`` under the name every consumer already
#: imports, so the node layer and the validator need not know it moved.
CREATURE_CLASSES: tuple[str, ...] = _CREATURE_CLASSES

#: The anatomy slots an entry may fill, in natural reading order.
CREATURE_SLOTS: tuple[str, ...] = SPECIES_SLOTS

#: Creature name -> anatomy record, derived from the species table.
CREATURES: dict[str, dict] = creatures_view()


def get_creature_names() -> list[str]:
    """Return the sorted list of available creature names."""
    return sorted(CREATURES.keys())


def get_creature(name: str) -> dict:
    """Return the anatomy record for ``name`` (empty dict if unknown)."""
    return CREATURES.get(name, {})


def get_creature_names_by_class(creature_class: str) -> list[str]:
    """Return sorted creature names belonging to ``creature_class``.

    Used for the node's "Random - <class>" scoping (only-a-monster /
    only-an-insect / etc.). An unknown class yields an empty list.
    """
    return sorted(
        name for name, entry in CREATURES.items()
        if entry.get("class") == creature_class
    )


# Merge optional user-supplied creatures (./user_options.json, "creatures"
# section) so custom forms survive a git pull. Imported late to avoid a cycle.
from .user_options import apply_user_creatures  # noqa: E402

apply_user_creatures(CREATURES)
