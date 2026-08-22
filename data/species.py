"""Redwall species — the keystone table of the pivot.

Authored in Phase 3 and deliberately **unwired** until the Phase 4 schema reset.
See ``docs/redwall-pivot.md``.

This one table feeds five different consumers, which is why it is a table and
not five lists:

1. ``species`` becomes an ordinary ``FIELD_DEFINITIONS`` field, so the constraint
   solver can reach it. That is the whole reason species is not left to the
   Creature node: the solver only ever matches on field names, and
   weapon-by-species, dialect-by-species and allegiance-by-species are the rules
   that make this read as Redwall rather than as a themed animal generator.
2. The anatomy slots synthesize the same ``species`` payload the Creature node
   already emits, so the existing ``_species_subject`` / anatomy-weaving prose
   path renders them with no new code.
3. ``nouns`` replaces the human ``_GENDER_NOUN`` map. Redwall is sexed at the
   noun: mousemaid, molewife, haremaid, Badger Lord.
4. ``weapons`` and ``dialect`` are turned into generated constraint rules.
5. ``data/creatures.py`` derives its ``CREATURES`` dict from :func:`creatures_view`
   rather than duplicating the anatomy.

Schema per entry::

    "otter": {
        "class":       "Riverbeasts",        # one of redwall_pools.CREATURE_CLASSES
        "side":        "goodbeast",           # default alignment; a named entry may override
        "scale":       "middling",            # redwall_pools.SCALE_TIERS
        "furred":      True,                  # optional, default True -- see below
        "pelt_noun":   "pelt",                # optional, follows `furred`
        "nouns":       {"Female": "ottermaid", "Male": "otter", "Any": "otter"},
        "palette":     "russet brown",   # default pelt colour
        "palette_pool": [],                # seed-varied alternatives; palette leads
        "head":        "a broad flat head with small round ears",
        "eyes":        "bright dark eyes",
        "integument":  "sleek water-shedding fur",   # COLOUR-FREE, see below
        "arms":        "long muscular arms",
        "hands":       "webbed paws",
        "legs_feet":   "webbed footpaws",
        "tail":        "a thick rudder tail",
        "wings":       None,                  # birds only
        "extras":      "a paler throat",      # optional
        "weapons":     ("a sling", "a javelin", ...),   # allow-list, >= 3 (see below)
        "dialect":     "otter riverbank drawl",
        "allegiances": ("an otter holt", "Redwall Abbey", ...),
    }

Curation rules, inherited from ``data/creatures.py`` because the same prose path
renders both:

* **Slots are prose-ready phrases**, voiced after "It has ...". A singular slot
  carries its article ("a broad flat head"); a mass or plural slot does not
  ("sleek fur", "webbed paws").
* **The integument is colour-free.** The hue lives in ``palette`` and is
  prepended at render, so recolouring a beast does not mean fighting baked-in
  text. Texture words (sleek, shaggy, quilled, scaled) stay in ``integument``.
* **``palette`` must lead ``palette_pool``** so the iconic colour stays reachable.
* **``furred`` says whether the field-side head vocabulary applies.** A furred
  beast is described by the ``muzzle`` / ``whiskers`` / ``ears`` / ``teeth``
  fields; an unfurred one (bird, coldblood, serpent) is described by its own
  ``head`` slot instead, and the engine suppresses those fields so the two
  cannot contradict each other. It is an explicit per-species trait rather than
  something inferred from ``class``, because "Legends & Monsters" holds both a
  Bloodwrath badger and a giant adder and inferring it gave the adder whiskers.
  ``pelt_noun`` follows it: plumage, scales, hide.

One rule specific to this table:

* **``weapons`` must leave at least three survivors** unless the species has a
  genuine one-weapon identity. Phase 4 generates the *complement* of this
  allow-list as exclusion rules, and an over-tight list collapses the pool to
  empty, which drives the constraint solver's contrapositive repair to its
  iteration cap. ``mole`` is the deliberate exception: its single value is
  expressed as a *requirement* rule instead, which is cheaper for the solver.
  ``tests/test_species_shape.py`` pins both halves of this.
"""
from __future__ import annotations

from .redwall_pools import (
    ALLEGIANCES, CREATURE_CLASSES, DIALECTS, SCALE_TIERS, SIDES, WEAPONS,
    WEAPON_FAMILIES,
)

#: Anatomy slots, in the order the prose path voices them.
SPECIES_SLOTS: tuple[str, ...] = (
    "head", "eyes", "integument", "arms", "hands", "legs_feet", "tail",
    "wings", "extras",
)

#: Slots every entry must supply. The rest are optional (a mouse has no wings).
REQUIRED_SLOTS: tuple[str, ...] = ("head", "eyes", "integument")

#: Fallback noun set for a species with no ``nouns`` entry, and for the Creature
#: node's free-form hybrids which have no species field at all.
DEFAULT_NOUNS: dict[str, str] = {
    "Female": "beastmaid", "Male": "beast", "Any": "beast",
}


SPECIES: dict[str, dict] = {

    # -- Woodlanders --------------------------------------------------------
    "mouse": {
        "class": "Woodlanders", "side": "goodbeast", "scale": "small",
        "nouns": {"Female": "mousemaid", "Male": "mouse", "Any": "mouse"},
        "palette": "warm brown",
        "palette_pool": ["warm brown", "dusty grey", "sandy fawn", "chestnut", "snow white"],
        "head": "a small rounded head with a fine tapering snout",
        "eyes": "bright dark eyes",
        "integument": "short sleek fur",
        "arms": "slender arms",
        "hands": "small deft paws",
        "legs_feet": "neat clawed footpaws",
        "tail": "a long thin tail",
        "weapons": ("a short sword", "a long sword", "a sling", "a dagger",
                    "a quarterstaff", "a longbow", "bare paws", "no weapon"),
        "dialect": "plain Abbey speech",
        "allegiances": ("Redwall Abbey", "Mossflower woodlander", "masterless"),
    },
    "squirrel": {
        "class": "Woodlanders", "side": "goodbeast", "scale": "small",
        "nouns": {"Female": "squirrelmaid", "Male": "squirrel", "Any": "squirrel"},
        "palette": "foxy red",
        "palette_pool": ["foxy red", "dusty grey", "rust red", "coal black", "ginger"],
        "head": "a neat head with tufted ears",
        "eyes": "large liquid dark eyes",
        "integument": "dense soft fur",
        "arms": "long wiry arms",
        "hands": "clever gripping paws",
        "legs_feet": "strong springing hindpaws",
        "tail": "a great bushy brush carried high",
        "weapons": ("a longbow", "a dagger", "a sling", "a short sword",
                    "a quarterstaff", "throwing knives", "bare paws"),
        "dialect": "plain Abbey speech",
        "allegiances": ("a squirrel treetop clan", "Redwall Abbey",
                        "Mossflower woodlander"),
    },
    "hedgehog": {
        "class": "Woodlanders", "side": "goodbeast", "scale": "small",
        "nouns": {"Female": "hogmaid", "Male": "hedgehog", "Any": "hedgehog"},
        "palette": "warm brown",
        "palette_pool": ["warm brown", "salt-and-pepper"],
        "head": "a small pointed-snouted head",
        "eyes": "tiny bright black eyes",
        "integument": "a back of stiff protective spines over soft fur",
        "arms": "stubby arms",
        "hands": "small clawed paws",
        "legs_feet": "short clawed footpaws",
        "tail": "a short stub of a tail",
        "extras": "a soft pale belly",
        "weapons": ("a quarterstaff", "a cudgel", "a sling", "a short sword",
                    "a dagger", "bare paws", "no weapon"),
        "dialect": "plain Abbey speech",
        "allegiances": ("Redwall Abbey", "Mossflower woodlander", "masterless"),
    },
    "mole": {
        "class": "Woodlanders", "side": "goodbeast", "scale": "small",
        "nouns": {"Female": "molewife", "Male": "mole", "Any": "mole"},
        "palette": "coal black",
        "palette_pool": ["coal black", "slate grey", "sooty black"],
        "head": "a blunt wedge of a head with a pink questing snout",
        "eyes": "tiny near-blind eyes",
        "integument": "short plush velvet fur",
        "arms": "immensely thick shoulders and short arms",
        "hands": "great spade-like digging claws",
        "legs_feet": "short splayed footpaws",
        "tail": "a short stub of a tail",
        # Claws or nothing. Written as three values rather than one so it
        # generates an allow-list exclusion: as a single-value REQUIREMENT it
        # also made "no weapon" illegal, and an Abbey gardener carries nothing.
        "weapons": ("digging claws", "bare paws", "no weapon"),
        "dialect": "broad molespeech",
        "allegiances": ("a mole crew", "Redwall Abbey", "Mossflower woodlander"),
    },
    "shrew": {
        "class": "Woodlanders", "side": "goodbeast", "scale": "tiny",
        "nouns": {"Female": "shrewmaid", "Male": "shrew", "Any": "shrew"},
        "palette": "dusty grey",
        "palette_pool": ["dusty grey", "dark brown", "grizzled grey-and-brown"],
        "head": "a small sharp head with a long twitching snout",
        "eyes": "beady black eyes",
        "integument": "short bristling fur",
        "arms": "short wiry arms",
        "hands": "small quick paws",
        "legs_feet": "small clawed footpaws",
        "tail": "a thin tapering tail",
        "weapons": ("a rapier", "a short sword", "a sling", "a dagger",
                    "a quarterstaff"),
        "dialect": "Guosim shrew bluster",
        "allegiances": ("the Guosim shrews", "Mossflower woodlander", "masterless"),
    },
    "vole": {
        "class": "Woodlanders", "side": "goodbeast", "scale": "tiny",
        "nouns": {"Female": "volemaid", "Male": "vole", "Any": "vole"},
        "palette": "chestnut",
        "palette_pool": ["chestnut", "warm brown", "dusty grey"],
        "head": "a round blunt-nosed head with small ears",
        "eyes": "small dark eyes",
        "integument": "thick soft fur",
        "arms": "short arms",
        "hands": "small blunt paws",
        "legs_feet": "short footpaws",
        "tail": "a short furred tail",
        "weapons": ("a sling", "a dagger", "a quarterstaff", "a cudgel",
                    "bare paws", "no weapon"),
        "dialect": "plain Abbey speech",
        "allegiances": ("Mossflower woodlander", "Redwall Abbey", "masterless"),
    },

    # -- Riverbeasts --------------------------------------------------------
    "otter": {
        "class": "Riverbeasts", "side": "goodbeast", "scale": "middling",
        "nouns": {"Female": "ottermaid", "Male": "otter", "Any": "otter"},
        "palette": "russet brown",
        "palette_pool": ["russet brown", "sooty black", "warm brown", "grizzled grey-and-brown"],
        "head": "a broad flat head with small round ears",
        "eyes": "bright dark eyes",
        "integument": "sleek water-shedding fur",
        "arms": "long muscular arms",
        "hands": "broad webbed paws",
        "legs_feet": "webbed footpaws",
        "tail": "a thick rudder tail",
        "extras": "a paler throat",
        "weapons": ("a sling", "a javelin", "a boat hook", "a short sword",
                    "a hunting spear", "bare paws"),
        "dialect": "otter riverbank drawl",
        "allegiances": ("an otter holt", "Redwall Abbey", "Mossflower woodlander"),
    },
    "sea otter": {
        "class": "Riverbeasts", "side": "goodbeast", "scale": "middling",
        "nouns": {"Female": "ottermaid", "Male": "otter", "Any": "sea otter"},
        "palette": "sea-bleached tan",
        "palette_pool": ["sea-bleached tan", "dark brown", "grizzled grey-and-brown"],
        "head": "a broad blunt head weathered by salt",
        "eyes": "narrowed sea-grey eyes",
        "integument": "coarse salt-stiffened fur",
        "arms": "heavy rope-scarred arms",
        "hands": "broad webbed paws",
        "legs_feet": "webbed footpaws",
        "tail": "a thick rudder tail",
        "weapons": ("a boat hook", "a javelin", "a cutlass", "a sling",
                    "a hunting spear"),
        "dialect": "otter riverbank drawl",
        "allegiances": ("an otter holt", "a corsair ship", "masterless"),
    },
    "beaver": {
        "class": "Riverbeasts", "side": "goodbeast", "scale": "middling",
        "nouns": {"Female": "beaverwife", "Male": "beaver", "Any": "beaver"},
        "palette": "dark brown",
        "palette_pool": ["dark brown", "russet brown", "sooty black"],
        "head": "a heavy blunt head with prominent orange incisors",
        "eyes": "small dark eyes",
        "integument": "dense oily fur",
        "arms": "thick powerful arms",
        "hands": "broad clawed paws",
        "legs_feet": "webbed hindpaws",
        "tail": "a broad flat scaled tail",
        "weapons": ("a cudgel", "a quarterstaff", "a hunting spear",
                    "a boat hook", "bare paws"),
        "dialect": "plain Abbey speech",
        "allegiances": ("Mossflower woodlander", "masterless", "an otter holt"),
    },
    "watervole": {
        "class": "Riverbeasts", "side": "wild", "scale": "small",
        "nouns": {"Female": "watervole", "Male": "watervole", "Any": "watervole"},
        "palette": "warm brown",
        "palette_pool": ["warm brown", "dusty grey", "umber"],
        "head": "a round head with a blunt wet snout",
        "eyes": "small suspicious eyes",
        "integument": "coarse damp fur",
        "arms": "short thick arms",
        "hands": "blunt paws",
        "legs_feet": "short footpaws",
        "tail": "a thin scaled tail",
        "weapons": ("a hunting spear", "a dagger", "a sling", "a cudgel"),
        "dialect": "plain Abbey speech",
        "allegiances": ("masterless", "Mossflower woodlander", "an otter holt"),
    },

    # -- Warriors of the Mountain ------------------------------------------
    "badger": {
        "class": "Warriors of the Mountain", "side": "goodbeast", "scale": "towering",
        "nouns": {"Female": "Badger Mother", "Male": "Badger Lord", "Any": "badger"},
        "palette": "black-and-white",
        "palette_pool": ["black-and-white", "salt-and-pepper", "iron grey", "cream"],
        "head": "a massive wedge-shaped head striped black and white",
        "eyes": "small deep-set dark eyes",
        "integument": "coarse thick fur",
        "arms": "enormous slab-muscled arms",
        "hands": "great blunt-clawed paws",
        "legs_feet": "heavy clawed footpaws",
        "tail": "a short stub of a tail",
        "extras": "shoulders like a doorway",
        "weapons": ("a battleaxe", "a war hammer", "a great war-club",
                    "a double-headed axe", "a broadsword", "a quarterstaff",
                    "bare paws"),
        "dialect": "plain Abbey speech",
        "allegiances": ("Salamandastron", "Redwall Abbey", "Mossflower woodlander"),
    },
    "hare": {
        "class": "Warriors of the Mountain", "side": "goodbeast", "scale": "large",
        "nouns": {"Female": "haremaid", "Male": "hare", "Any": "hare"},
        "palette": "sandy fawn",
        "palette_pool": ["sandy fawn", "grizzled grey-and-brown", "tawny", "snow white"],
        "head": "a long narrow head with enormous upright ears",
        "eyes": "large amber eyes set wide",
        "integument": "fine short fur",
        "arms": "long rangy arms",
        "hands": "long nimble paws",
        "legs_feet": "immense powerful hindlegs",
        "tail": "a small white scut",
        "weapons": ("a sabre", "a javelin", "a longbow", "bare paws",
                    "a short sword", "a dagger"),
        "dialect": "hare regimental speech",
        "allegiances": ("the Long Patrol", "Salamandastron", "masterless"),
    },
    "wildcat": {
        "class": "Warriors of the Mountain", "side": "vermin", "scale": "large",
        "nouns": {"Female": "wildcat queen", "Male": "wildcat", "Any": "wildcat"},
        "palette": "grizzled grey-and-brown",
        "palette_pool": ["grizzled grey-and-brown", "tawny", "smoke grey", "ginger"],
        "head": "a broad flat-browed head with tufted ears",
        "eyes": "cold green eyes with slitted pupils",
        "integument": "thick barred fur",
        "arms": "long heavily-muscled arms",
        "hands": "retractile hooked claws",
        "legs_feet": "silent padded footpaws",
        "tail": "a long thick banded tail",
        "weapons": ("a scimitar", "a long sword", "a spiked mace", "hooked claws",
                    "a broadsword", "a curved dagger"),
        "dialect": "a Northlands growl",
        "allegiances": ("a vermin horde", "a Northlands warband", "masterless"),
    },
    "pine marten": {
        "class": "Warriors of the Mountain", "side": "vermin", "scale": "middling",
        "nouns": {"Female": "marten", "Male": "marten", "Any": "pine marten"},
        "palette": "warm brown",
        "palette_pool": ["warm brown", "dark brown", "golden brown"],
        "head": "a sharp triangular head with rounded ears",
        "eyes": "glittering black eyes",
        "integument": "luxuriant thick fur",
        "arms": "supple strong arms",
        "hands": "sharp-clawed paws",
        "legs_feet": "long clawed footpaws",
        "tail": "a long plumed tail",
        "extras": "a creamy bib at the throat",
        "weapons": ("a curved dagger", "a scimitar", "a poisoned blade",
                    "throwing knives", "a cutlass"),
        "dialect": "coarse vermin snarl",
        "allegiances": ("a vermin horde", "a Northlands warband", "masterless"),
    },

    # -- Birds --------------------------------------------------------------
    "sparrow": {
        "class": "Birds", "side": "goodbeast", "scale": "tiny",
        "furred": False, "pelt_noun": "plumage",
        "nouns": {"Female": "sparra female", "Male": "sparra warrior", "Any": "sparrow"},
        "palette": "moss-stained brown",
        "palette_pool": ["moss-stained brown", "dusty grey", "chestnut"],
        "head": "a small round head with a stout conical beak",
        "eyes": "quick bright black eyes",
        "integument": "streaked brown feathers",
        "legs_feet": "thin scaled legs with gripping claws",
        "tail": "a short fanned tail",
        "wings": "quick blurring wings",
        "weapons": ("a dagger", "a heavy beak", "hooked claws", "no weapon"),
        "dialect": "Sparra clipped speech",
        "allegiances": ("the Sparra tribe", "Redwall Abbey", "masterless"),
    },
    "owl": {
        "class": "Birds", "side": "wild", "scale": "large",
        "furred": False, "pelt_noun": "plumage",
        "nouns": {"Female": "owl", "Male": "owl", "Any": "owl"},
        "palette": "tawny",
        "palette_pool": ["tawny", "snow white", "grizzled grey-and-brown"],
        "head": "a great round head with a flat feathered facial disc",
        "eyes": "enormous unblinking black eyes",
        "integument": "soft silent barred plumage",
        "legs_feet": "feathered legs ending in heavy talons",
        "tail": "a short barred tail",
        "wings": "vast silent wings",
        "weapons": ("hooked claws", "a heavy beak", "no weapon"),
        "dialect": "old formal Abbey diction",
        "allegiances": ("masterless", "Mossflower woodlander", "Redwall Abbey"),
    },
    "magpie": {
        "class": "Birds", "side": "vermin", "scale": "small",
        "furred": False, "pelt_noun": "plumage",
        "nouns": {"Female": "magpie", "Male": "magpie", "Any": "magpie"},
        "palette": "black-and-white",
        "head": "a sleek head with a strong dagger beak",
        "eyes": "hard glittering eyes",
        "integument": "glossy pied plumage with an oily sheen",
        "legs_feet": "black scaled legs with sharp claws",
        "tail": "a long iridescent wedge tail",
        "wings": "broad rounded wings",
        "weapons": ("a heavy beak", "hooked claws", "a dagger", "no weapon"),
        "dialect": "coarse vermin snarl",
        "allegiances": ("a vermin horde", "masterless", "a Northlands warband"),
    },
    "raven": {
        "class": "Birds", "side": "vermin", "scale": "middling",
        "furred": False, "pelt_noun": "plumage",
        "nouns": {"Female": "raven", "Male": "raven", "Any": "raven"},
        "palette": "coal black",
        "head": "a heavy head with a great curved black beak",
        "eyes": "flat black eyes",
        "integument": "shaggy black plumage with a purple gloss",
        "legs_feet": "thick scaled legs with heavy claws",
        "tail": "a wedge-shaped tail",
        "wings": "great ragged-fingered wings",
        "weapons": ("a heavy beak", "hooked claws", "a curved dagger", "no weapon"),
        "dialect": "coarse vermin snarl",
        "allegiances": ("a vermin horde", "a Northlands warband", "masterless"),
    },
    "gull": {
        "class": "Birds", "side": "wild", "scale": "middling",
        "furred": False, "pelt_noun": "plumage",
        "nouns": {"Female": "gull", "Male": "gull", "Any": "gull"},
        "palette": "salt-and-pepper",
        "head": "a smooth white head with a heavy hooked yellow beak",
        "eyes": "pale mad yellow eyes",
        "integument": "smooth seafeathers",
        "legs_feet": "pink webbed feet",
        "tail": "a short white tail",
        "wings": "long black-tipped wings",
        "weapons": ("a heavy beak", "hooked claws", "no weapon"),
        "dialect": "searat cant",
        "allegiances": ("masterless", "a corsair ship", "a searat crew"),
    },
    "falcon": {
        "class": "Birds", "side": "wild", "scale": "middling",
        "furred": False, "pelt_noun": "plumage",
        "nouns": {"Female": "falcon", "Male": "falcon", "Any": "falcon"},
        "palette": "slate grey",
        "palette_pool": ["slate grey", "warm brown", "silver grey"],
        "head": "a neat helmeted head with a hooked notched beak",
        "eyes": "fierce dark eyes ringed in yellow",
        "integument": "tight barred plumage",
        "legs_feet": "yellow scaled legs with black talons",
        "tail": "a narrow barred tail",
        "wings": "long scythe-shaped wings",
        "weapons": ("hooked claws", "a heavy beak", "no weapon"),
        "dialect": "a Northlands growl",
        "allegiances": ("masterless", "Salamandastron", "a Northlands warband"),
    },
    "heron": {
        "class": "Birds", "side": "wild", "scale": "large",
        "furred": False, "pelt_noun": "plumage",
        "nouns": {"Female": "heron", "Male": "heron", "Any": "heron"},
        "palette": "dusty grey",
        "head": "a narrow head with a long spear of a beak and a black crest",
        "eyes": "cold yellow eyes",
        "integument": "smooth grey plumage",
        "legs_feet": "immensely long stilt legs",
        "tail": "a short grey tail",
        "wings": "huge slow bowed wings",
        "weapons": ("a heavy beak", "hooked claws", "a hunting spear", "no weapon"),
        "dialect": "old formal Abbey diction",
        "allegiances": ("masterless", "Mossflower woodlander", "an otter holt"),
    },

    # -- Vermin -------------------------------------------------------------
    "rat": {
        "class": "Vermin", "side": "vermin", "scale": "middling",
        "nouns": {"Female": "ratmaid", "Male": "rat", "Any": "rat"},
        "palette": "filthy grey-brown",
        "palette_pool": ["filthy grey-brown", "sooty black", "umber"],
        "head": "a long cruel head with a pointed snout",
        "eyes": "small red-rimmed eyes",
        "integument": "coarse patchy fur",
        "arms": "sinewy arms",
        "hands": "long clawed paws",
        "legs_feet": "splayed clawed footpaws",
        "tail": "a long naked scaly tail",
        "weapons": ("a cutlass", "a scimitar", "a hunting spear", "a dagger",
                    "an iron flail", "a curved dagger", "a spiked mace",
                    "a whip"),
        "dialect": "coarse vermin snarl",
        "allegiances": ("a vermin horde", "a Juska tribe", "a Northlands warband"),
    },
    "searat": {
        "class": "Vermin", "side": "vermin", "scale": "middling",
        "nouns": {"Female": "searat", "Male": "searat", "Any": "searat"},
        "palette": "sea-bleached tan",
        "palette_pool": ["sea-bleached tan", "sooty black", "moss-stained brown"],
        "head": "a scarred snouted head under a knotted headscarf",
        "eyes": "narrow salt-reddened eyes",
        "integument": "coarse salt-crusted fur",
        "arms": "rope-muscled arms",
        "hands": "tar-blackened clawed paws",
        "legs_feet": "hard splayed footpaws",
        "tail": "a long naked tail",
        "weapons": ("a cutlass", "a boarding pike", "a curved dagger",
                    "a scimitar", "a whip", "a hooked spear"),
        "dialect": "searat cant",
        "allegiances": ("a searat crew", "a corsair ship", "a vermin horde"),
    },
    "stoat": {
        "class": "Vermin", "side": "vermin", "scale": "small",
        "nouns": {"Female": "stoatmaid", "Male": "stoat", "Any": "stoat"},
        "palette": "russet brown",
        "palette_pool": ["russet brown", "snow white", "warm brown"],
        "head": "a small flat head with a blunt snout",
        "eyes": "beady black eyes",
        "integument": "short sleek fur",
        "arms": "whippy arms",
        "hands": "small sharp-clawed paws",
        "legs_feet": "short quick footpaws",
        "tail": "a black-tipped tail",
        "weapons": ("a dagger", "a hunting spear", "a cutlass", "a scimitar",
                    "throwing knives", "a curved dagger"),
        "dialect": "coarse vermin snarl",
        "allegiances": ("a vermin horde", "a Juska tribe", "a searat crew"),
    },
    "weasel": {
        "class": "Vermin", "side": "vermin", "scale": "small",
        "nouns": {"Female": "weaselmaid", "Male": "weasel", "Any": "weasel"},
        "palette": "sandy fawn",
        "palette_pool": ["sandy fawn", "tawny", "umber"],
        "head": "a narrow snake-like head",
        "eyes": "close-set glittering eyes",
        "integument": "thin sleek fur",
        "arms": "long thin arms",
        "hands": "narrow clawed paws",
        "legs_feet": "short splayed footpaws",
        "tail": "a thin whip of a tail",
        "weapons": ("a dagger", "a hunting spear", "a cutlass", "a bolas",
                    "throwing knives", "a whip"),
        "dialect": "coarse vermin snarl",
        "allegiances": ("a vermin horde", "a Juska tribe", "masterless"),
    },
    "ferret": {
        "class": "Vermin", "side": "vermin", "scale": "middling",
        "nouns": {"Female": "ferretmaid", "Male": "ferret", "Any": "ferret"},
        "palette": "cream",
        "palette_pool": ["cream", "sandy fawn", "sooty black"],
        "head": "a broad-cheeked head with a pale mask",
        "eyes": "pink-rimmed pale eyes",
        "integument": "coarse shaggy fur",
        "arms": "thick strong arms",
        "hands": "broad clawed paws",
        "legs_feet": "heavy splayed footpaws",
        "tail": "a thick brush of a tail",
        "weapons": ("a hunting spear", "a cutlass", "a scimitar", "an iron flail",
                    "a spiked mace", "a curved dagger", "a whip"),
        "dialect": "coarse vermin snarl",
        "allegiances": ("a vermin horde", "a Juska tribe", "a Northlands warband"),
    },
    "fox": {
        "class": "Vermin", "side": "vermin", "scale": "middling",
        "nouns": {"Female": "vixen", "Male": "fox", "Any": "fox"},
        "palette": "foxy red",
        "palette_pool": ["foxy red", "silver grey", "dusty grey", "rust red"],
        "head": "a sharp elegant head with a narrow muzzle",
        "eyes": "clever amber eyes",
        "integument": "thick brush-like fur",
        "arms": "lean arms",
        "hands": "slim black-clawed paws",
        "legs_feet": "neat black-stockinged footpaws",
        "tail": "a great white-tipped brush",
        "weapons": ("a scimitar", "a poisoned blade", "a curved dagger",
                    "a dagger", "a hunting spear", "a bolas", "throwing knives",
                    "a cutlass"),
        "dialect": "coarse vermin snarl",
        "allegiances": ("a vermin horde", "a Juska tribe", "masterless"),
    },
    "sable": {
        "class": "Vermin", "side": "vermin", "scale": "middling",
        "nouns": {"Female": "sable", "Male": "sable", "Any": "sable"},
        "palette": "dark brown",
        "palette_pool": ["dark brown", "sooty black", "smoke grey"],
        "head": "a fine-boned head with small neat ears",
        "eyes": "long dark calculating eyes",
        "integument": "extraordinarily fine dark fur",
        "arms": "elegant arms",
        "hands": "slender clawed paws",
        "legs_feet": "light silent footpaws",
        "tail": "a long soft tail",
        "weapons": ("a poisoned blade", "a curved dagger", "a scimitar",
                    "throwing knives", "a whip"),
        "dialect": "old formal Abbey diction",
        "allegiances": ("a vermin horde", "a Northlands warband", "masterless"),
    },
    "ermine": {
        "class": "Vermin", "side": "vermin", "scale": "small",
        "nouns": {"Female": "ermine", "Male": "ermine", "Any": "ermine"},
        "palette": "snow white",
        "palette_pool": ["snow white", "cream"],
        "head": "a small neat head with rounded ears",
        "eyes": "hard black eyes",
        "integument": "dense white winter fur",
        "arms": "quick thin arms",
        "hands": "small sharp claws",
        "legs_feet": "small quick footpaws",
        "tail": "a black-tipped tail",
        "weapons": ("a dagger", "a curved dagger", "throwing knives",
                    "a hunting spear", "a whip"),
        "dialect": "a Northlands growl",
        "allegiances": ("a Northlands warband", "a vermin horde", "masterless"),
    },

    # -- Coldbloods ---------------------------------------------------------
    "adder": {
        "class": "Coldbloods", "side": "wild", "scale": "large",
        "furred": False, "pelt_noun": "scales",
        "nouns": {"Female": "adder", "Male": "adder", "Any": "adder"},
        "palette": "dusty grey",
        "palette_pool": ["dusty grey", "coal black", "golden brown"],
        "head": "a flat spade-shaped head",
        "eyes": "lidless eyes with vertical slit pupils",
        "integument": "cold overlapping scales",
        "legs_feet": None,
        "tail": "a long tapering coil of a body",
        "extras": "a slow-forking tongue",
        "weapons": ("no weapon", "hooked claws", "a poisoned blade"),
        "dialect": "coarse vermin snarl",
        "allegiances": ("masterless", "a vermin horde", "Mossflower woodlander"),
    },
    "monitor lizard": {
        "class": "Coldbloods", "side": "vermin", "scale": "large",
        "furred": False, "pelt_noun": "scales",
        "nouns": {"Female": "monitor", "Male": "monitor", "Any": "monitor lizard"},
        "palette": "moss-stained brown",
        "palette_pool": ["moss-stained brown", "umber", "dusty grey"],
        "head": "a long heavy-jawed reptilian head",
        "eyes": "flat unreadable eyes",
        "integument": "pebbled leathery scales",
        "arms": "squat powerful arms",
        "hands": "great hooked claws",
        "legs_feet": "splayed clawed feet",
        "tail": "a heavy whipping tail",
        "weapons": ("hooked claws", "a hunting spear", "a boarding pike",
                    "a spiked mace"),
        "dialect": "coarse vermin snarl",
        "allegiances": ("a vermin horde", "masterless", "a corsair ship"),
    },
    "toad": {
        "class": "Coldbloods", "side": "vermin", "scale": "small",
        "furred": False, "pelt_noun": "skin",
        "nouns": {"Female": "toad", "Male": "toad", "Any": "toad"},
        "palette": "moss-stained brown",
        "palette_pool": ["moss-stained brown", "pale gold"],
        "head": "a wide flat head with a vast lipless mouth",
        "eyes": "bulging gold-flecked eyes",
        "integument": "damp warted skin",
        "arms": "short bowed arms",
        "hands": "splayed clammy fingers",
        "legs_feet": "squat webbed feet",
        "tail": None,
        "weapons": ("a hunting spear", "a hooked spear", "a bolas", "no weapon"),
        "dialect": "coarse vermin snarl",
        "allegiances": ("masterless", "a vermin horde", "a Juska tribe"),
    },
    "newt": {
        "class": "Coldbloods", "side": "wild", "scale": "tiny",
        "furred": False, "pelt_noun": "skin",
        "nouns": {"Female": "newt", "Male": "newt", "Any": "newt"},
        "palette": "black-and-white",
        "palette_pool": ["black-and-white", "moss-stained brown", "warm brown"],
        "head": "a small blunt amphibian head",
        "eyes": "small bright bead eyes",
        "integument": "moist finely-granular skin",
        "arms": "tiny thin arms",
        "hands": "delicate splayed fingers",
        "legs_feet": "small splayed feet",
        "tail": "a flattened swimming tail",
        "weapons": ("a dagger", "no weapon", "a sling"),
        "dialect": "plain Abbey speech",
        "allegiances": ("masterless", "Mossflower woodlander", "an otter holt"),
    },
    "grass snake": {
        "class": "Coldbloods", "side": "wild", "scale": "middling",
        "furred": False, "pelt_noun": "scales",
        "nouns": {"Female": "snake", "Male": "snake", "Any": "grass snake"},
        "palette": "moss-stained brown",
        "palette_pool": ["moss-stained brown", "warm brown", "smoke grey"],
        "head": "a narrow head with a pale collar behind it",
        "eyes": "round dark eyes",
        "integument": "smooth dry scales",
        "legs_feet": None,
        "tail": "a long tapering body",
        "weapons": ("no weapon",),
        "dialect": "coarse vermin snarl",
        "allegiances": ("masterless", "Mossflower woodlander", "an otter holt"),
    },
    "pike": {
        "class": "Coldbloods", "side": "wild", "scale": "large",
        "furred": False, "pelt_noun": "scales",
        "nouns": {"Female": "pike", "Male": "pike", "Any": "pike"},
        "palette": "moss-stained brown",
        "head": "a long flat-snouted head full of backward teeth",
        "eyes": "flat gold killer's eyes",
        "integument": "olive barred scales",
        "legs_feet": None,
        "tail": "a broad driving tail",
        "extras": "low-set fins along a torpedo body",
        "weapons": ("no weapon",),
        "dialect": "coarse vermin snarl",
        "allegiances": ("masterless", "an otter holt", "a vermin horde"),
    },

    # -- Legends & Monsters -------------------------------------------------
    "Marlfox": {
        "class": "Legends & Monsters", "side": "vermin", "scale": "middling",
        "nouns": {"Female": "Marlvixen", "Male": "Marlfox", "Any": "Marlfox"},
        "palette": "smoke grey",
        "palette_pool": ["smoke grey", "dusty grey"],
        "head": "a narrow fox head, half lost in shadow",
        "eyes": "pale colourless eyes",
        "integument": "strange smoke-grey fur that blurs at the edges",
        "arms": "lean silent arms",
        "hands": "slim dark-clawed paws",
        "legs_feet": "soundless footpaws",
        "tail": "a long grey brush",
        "extras": "a stillness that reads as absence",
        "weapons": ("a poisoned blade", "throwing knives", "a curved dagger",
                    "a scimitar", "a bolas"),
        "dialect": "old formal Abbey diction",
        "allegiances": ("a vermin horde", "masterless", "a Northlands warband"),
    },
    "Wearet": {
        "class": "Legends & Monsters", "side": "vermin", "scale": "towering",
        "nouns": {"Female": "Wearet", "Male": "Wearet", "Any": "Wearet"},
        "palette": "filthy grey-brown",
        "head": "a malformed head, part weasel and part rat and wholly wrong",
        "eyes": "small mismatched eyes",
        "integument": "patchy coarse fur over lumpen muscle",
        "arms": "grotesquely overlong arms",
        "hands": "great uneven clawed paws",
        "legs_feet": "bowed heavy footpaws",
        "tail": "a thick dragging tail",
        "extras": "a hunched and lopsided frame",
        "weapons": ("a great war-club", "a spiked mace", "an iron flail",
                    "bare paws"),
        "dialect": "coarse vermin snarl",
        "allegiances": ("a vermin horde", "masterless", "a Northlands warband"),
    },
    "giant adder": {
        "class": "Legends & Monsters", "side": "wild", "scale": "towering",
        "furred": False, "pelt_noun": "scales",
        "nouns": {"Female": "great serpent", "Male": "great serpent",
                  "Any": "giant adder"},
        "palette": "moss-stained brown",
        "head": "a vast spade-shaped head as broad as a shield",
        "eyes": "cold lamp-like eyes with slit pupils",
        "integument": "huge overlapping horn-hard scales",
        "legs_feet": None,
        "tail": "an immense coiling body",
        "extras": "fangs the length of a dagger",
        "weapons": ("no weapon",),
        "dialect": "old formal Abbey diction",
        "allegiances": ("masterless", "Mossflower woodlander", "a vermin horde"),
    },
    "Deepcoiler": {
        "class": "Legends & Monsters", "side": "wild", "scale": "towering",
        "furred": False, "pelt_noun": "hide",
        "nouns": {"Female": "Deepcoiler", "Male": "Deepcoiler", "Any": "Deepcoiler"},
        "palette": "smoke grey",
        "head": "a blunt eel-like head streaming with weed",
        "eyes": "lidless white eyes",
        "integument": "slick weed-hung hide",
        "legs_feet": None,
        "tail": "a vast muscular coil vanishing into dark water",
        "extras": "a ring of ragged fins",
        "weapons": ("no weapon",),
        "dialect": "coarse vermin snarl",
        "allegiances": ("masterless", "a vermin horde", "a corsair ship"),
    },
    "Bloodwrath badger": {
        "class": "Legends & Monsters", "side": "goodbeast", "scale": "towering",
        "nouns": {"Female": "Badger Mother", "Male": "Badger Lord",
                  "Any": "Bloodwrath badger"},
        "palette": "black-and-white",
        "head": "a massive striped head, jaws wide in a roar",
        "eyes": "eyes gone entirely crimson",
        "integument": "coarse fur matted dark and wet",
        "arms": "arms swollen with terrible strength",
        "hands": "great gore-slicked paws",
        "legs_feet": "heavy braced footpaws",
        "tail": "a short stub of a tail",
        "extras": "a frame trembling with unspent fury",
        "weapons": ("a battleaxe", "a great war-club", "a double-headed axe",
                    "a broadsword", "bare paws"),
        "dialect": "plain Abbey speech",
        "allegiances": ("Salamandastron", "Mossflower woodlander", "masterless"),
    },
    # -- Phase 5 additions --------------------------------------------------
    "dormouse": {
        "class": "Woodlanders", "side": "goodbeast", "scale": "tiny",
        "nouns": {"Female": "dormousemaid", "Male": "dormouse", "Any": "dormouse"},
        "palette": "golden brown",
        "palette_pool": ["golden brown", "sandy fawn", "cream"],
        "head": "a small round head with large dark eyes and neat ears",
        "eyes": "enormous soft dark eyes",
        "integument": "fine dense fur",
        "arms": "small slender arms",
        "hands": "tiny gripping paws",
        "legs_feet": "small nimble footpaws",
        "tail": "a long furred tail",
        "extras": "a perpetually sleepy look",
        "weapons": ("a dagger", "a sling", "no weapon", "bare paws"),
        "dialect": "plain Abbey speech",
        "allegiances": ("Redwall Abbey", "Mossflower woodlander", "masterless"),
    },
    "harvest mouse": {
        "class": "Woodlanders", "side": "goodbeast", "scale": "tiny",
        "nouns": {"Female": "mousemaid", "Male": "mouse", "Any": "harvest mouse"},
        "palette": "pale gold",
        "palette_pool": ["pale gold", "sandy fawn", "warm brown"],
        "head": "a tiny blunt-nosed head with round ears",
        "eyes": "small bright black eyes",
        "integument": "short fine fur",
        "arms": "thin arms",
        "hands": "minute clever paws",
        "legs_feet": "small clinging footpaws",
        "tail": "a long thin tail",
        "extras": "a frame small enough to sit on a corn stalk",
        "weapons": ("a dagger", "a sling", "no weapon", "bare paws"),
        "dialect": "plain Abbey speech",
        "allegiances": ("Redwall Abbey", "Mossflower woodlander", "masterless"),
    },
    "water shrew": {
        "class": "Riverbeasts", "side": "goodbeast", "scale": "tiny",
        "nouns": {"Female": "shrewmaid", "Male": "shrew", "Any": "water shrew"},
        "palette": "sooty black",
        "palette_pool": ["sooty black", "dusty grey", "dark brown"],
        "head": "a sharp head with a long questing snout",
        "eyes": "small glittering eyes",
        "integument": "dense water-shedding fur",
        "arms": "short wiry arms",
        "hands": "fringed swimming paws",
        "legs_feet": "fringed webbed footpaws",
        "tail": "a keeled swimming tail",
        "extras": "a silver-white belly",
        "weapons": ("a rapier", "a dagger", "a sling", "a short sword",
                    "a boat hook"),
        "dialect": "Guosim shrew bluster",
        "allegiances": ("the Guosim shrews", "an otter holt", "masterless"),
    },
    "mountain hare": {
        "class": "Warriors of the Mountain", "side": "goodbeast", "scale": "large",
        "nouns": {"Female": "haremaid", "Male": "hare", "Any": "mountain hare"},
        "palette": "snow white",
        "palette_pool": ["snow white", "dusty grey", "grizzled grey-and-brown"],
        "head": "a long head with black-tipped ears",
        "eyes": "wide amber eyes",
        "integument": "thick winter-heavy fur",
        "arms": "long rangy arms",
        "hands": "long nimble paws",
        "legs_feet": "immense powerful hindlegs",
        "tail": "a small white scut",
        "weapons": ("a sabre", "a javelin", "a longbow", "bare paws", "a dagger"),
        "dialect": "hare regimental speech",
        "allegiances": ("the Long Patrol", "Salamandastron", "a Northlands warband"),
    },
    "polecat": {
        "class": "Vermin", "side": "vermin", "scale": "middling",
        "nouns": {"Female": "polecat", "Male": "polecat", "Any": "polecat"},
        "palette": "sooty black",
        "palette_pool": ["sooty black", "dark brown", "cream"],
        "head": "a broad flat head with a pale bandit mask",
        "eyes": "small hard eyes",
        "integument": "coarse two-tone fur",
        "arms": "thick sinewy arms",
        "hands": "broad clawed paws",
        "legs_feet": "short splayed footpaws",
        "tail": "a thick brush of a tail",
        "weapons": ("a cutlass", "a hunting spear", "an iron flail",
                    "a curved dagger", "a spiked mace", "a whip"),
        "dialect": "coarse vermin snarl",
        "allegiances": ("a vermin horde", "a Juska tribe", "a Northlands warband"),
    },
    "wolverine": {
        "class": "Vermin", "side": "vermin", "scale": "large",
        "nouns": {"Female": "wolverine", "Male": "wolverine", "Any": "wolverine"},
        "palette": "sooty black",
        "palette_pool": ["sooty black", "dark brown", "grizzled grey-and-brown"],
        "head": "a heavy wedge of a head with small round ears and vast jaws",
        "eyes": "small red-rimmed eyes",
        "integument": "shaggy matted fur",
        "arms": "immensely thick arms",
        "hands": "great hooked claws",
        "legs_feet": "heavy splayed footpaws",
        "tail": "a thick brush of a tail",
        "extras": "a pale stripe along each flank",
        "weapons": ("a battleaxe", "a great war-club", "hooked claws",
                    "a spiked mace", "a broadsword"),
        "dialect": "a Northlands growl",
        "allegiances": ("a Northlands warband", "a vermin horde", "masterless"),
    },
    "painted rat": {
        "class": "Vermin", "side": "vermin", "scale": "small",
        "nouns": {"Female": "ratmaid", "Male": "rat", "Any": "painted rat"},
        "palette": "ochre-daubed",
        "palette_pool": ["ochre-daubed", "chalk white", "filthy grey-brown"],
        "head": "a narrow head daubed in tribal colour",
        "eyes": "quick red-rimmed eyes",
        "integument": "thin fur under caked pigment",
        "arms": "wiry climbing arms",
        "hands": "long gripping claws",
        "legs_feet": "splayed clawed footpaws",
        "tail": "a long naked scaly tail",
        "extras": "a body hung with feathers and small bones",
        "weapons": ("a poisoned blade", "throwing knives", "a dagger",
                    "a hunting spear", "a bolas"),
        "dialect": "coarse vermin snarl",
        "allegiances": ("a Juska tribe", "a vermin horde", "masterless"),
    },
    "crow": {
        "class": "Birds", "side": "vermin", "scale": "small",
        "furred": False, "pelt_noun": "plumage",
        "nouns": {"Female": "crow", "Male": "crow", "Any": "crow"},
        "palette": "coal black",
        "head": "a blunt head with a heavy grey-based beak",
        "eyes": "flat dark eyes",
        "integument": "dull black plumage",
        "legs_feet": "grey scaled legs with gripping claws",
        "tail": "a squared black tail",
        "wings": "broad blunt-fingered wings",
        "weapons": ("a heavy beak", "hooked claws", "no weapon"),
        "dialect": "coarse vermin snarl",
        "allegiances": ("a vermin horde", "masterless", "a Northlands warband"),
    },
    "rook": {
        "class": "Birds", "side": "vermin", "scale": "small",
        "furred": False, "pelt_noun": "plumage",
        "nouns": {"Female": "rook", "Male": "rook", "Any": "rook"},
        "palette": "coal black",
        "head": "a peaked head with a long pale bare-based bill",
        "eyes": "small dark eyes",
        "integument": "loose shaggy black plumage",
        "legs_feet": "black scaled legs with long claws",
        "tail": "a rounded black tail",
        "wings": "long fingered wings",
        "extras": "ragged feathered breeches at the thigh",
        "weapons": ("a heavy beak", "hooked claws", "no weapon"),
        "dialect": "coarse vermin snarl",
        "allegiances": ("a vermin horde", "masterless", "a Juska tribe"),
    },
    "kestrel": {
        "class": "Birds", "side": "wild", "scale": "small",
        "furred": False, "pelt_noun": "plumage",
        "nouns": {"Female": "kestrel", "Male": "kestrel", "Any": "kestrel"},
        "palette": "rust red",
        "palette_pool": ["rust red", "slate grey", "warm brown"],
        "head": "a neat round head with a dark moustachial stripe",
        "eyes": "large dark eyes ringed in yellow",
        "integument": "close spotted plumage",
        "legs_feet": "yellow scaled legs with black talons",
        "tail": "a long banded tail",
        "wings": "narrow pointed hovering wings",
        "weapons": ("hooked claws", "a heavy beak", "no weapon"),
        "dialect": "Sparra clipped speech",
        "allegiances": ("masterless", "Salamandastron", "Redwall Abbey"),
    },
    "robin": {
        "class": "Birds", "side": "goodbeast", "scale": "tiny",
        "furred": False, "pelt_noun": "plumage",
        "nouns": {"Female": "robin", "Male": "robin", "Any": "robin"},
        "palette": "rust red",
        "palette_pool": ["rust red", "warm brown", "sandy fawn"],
        "head": "a small round head with a fine dark bill",
        "eyes": "large liquid black eyes",
        "integument": "soft plumage with a blazing breast",
        "legs_feet": "thin brown legs with delicate claws",
        "tail": "a short cocked tail",
        "wings": "small quick wings",
        "weapons": ("a dagger", "a heavy beak", "no weapon"),
        "dialect": "Sparra clipped speech",
        "allegiances": ("Redwall Abbey", "Mossflower woodlander", "masterless"),
    },
    "eel": {
        "class": "Coldbloods", "side": "wild", "scale": "large",
        "furred": False, "pelt_noun": "hide",
        "nouns": {"Female": "eel", "Male": "eel", "Any": "eel"},
        "palette": "sooty black",
        "palette_pool": ["sooty black", "moss-stained brown", "umber"],
        "head": "a blunt head with a wide back-curved mouth",
        "eyes": "small flat eyes",
        "integument": "slick mucous-slimed hide",
        "legs_feet": None,
        "tail": "a long muscular ribbon of a body",
        "extras": "a low fin running the length of the back",
        "weapons": ("no weapon",),
        "dialect": "coarse vermin snarl",
        "allegiances": ("masterless", "a vermin horde", "an otter holt"),
    },
    "frog": {
        "class": "Coldbloods", "side": "wild", "scale": "tiny",
        "furred": False, "pelt_noun": "skin",
        "nouns": {"Female": "frog", "Male": "frog", "Any": "frog"},
        "palette": "moss-stained brown",
        "palette_pool": ["moss-stained brown", "pale gold", "umber"],
        "head": "a broad flat head with a wide grin of a mouth",
        "eyes": "bulging gold-ringed eyes",
        "integument": "smooth damp skin",
        "arms": "short thin arms",
        "hands": "splayed sticky fingers",
        "legs_feet": "long folded leaping legs",
        "tail": None,
        "weapons": ("a hunting spear", "a dagger", "no weapon", "a sling"),
        "dialect": "plain Abbey speech",
        "allegiances": ("masterless", "Mossflower woodlander", "an otter holt"),
    },
    "sand lizard": {
        "class": "Coldbloods", "side": "vermin", "scale": "small",
        "furred": False, "pelt_noun": "scales",
        "nouns": {"Female": "lizard", "Male": "lizard", "Any": "sand lizard"},
        "palette": "sandy fawn",
        "palette_pool": ["sandy fawn", "moss-stained brown", "umber"],
        "head": "a small wedge head with a lipless mouth",
        "eyes": "unblinking bead eyes",
        "integument": "fine granular scales",
        "arms": "thin bowed arms",
        "hands": "splayed clawed fingers",
        "legs_feet": "quick splayed feet",
        "tail": "a long whipping tail",
        "weapons": ("a dagger", "a hunting spear", "hooked claws", "a sling"),
        "dialect": "coarse vermin snarl",
        "allegiances": ("a vermin horde", "masterless", "a corsair ship"),
    },
    "Gloomer": {
        "class": "Legends & Monsters", "side": "wild", "scale": "towering",
        "furred": False, "pelt_noun": "hide",
        "nouns": {"Female": "Gloomer", "Male": "Gloomer", "Any": "Gloomer"},
        "palette": "sooty black",
        "head": "a blind lumpen head, all mouth and no face",
        "eyes": "two sunken pits where eyes should be",
        "integument": "cold slick hairless hide",
        "arms": "long groping arms",
        "hands": "webbed grasping claws",
        "legs_feet": "splayed swimming feet",
        "tail": "a heavy rudder of a tail",
        "extras": "a shape that has never seen daylight",
        "weapons": ("no weapon",),
        "dialect": "coarse vermin snarl",
        "allegiances": ("masterless", "a vermin horde", "an otter holt"),
    },

    # -- 1.0.2 additions ----------------------------------------------------
    "rabbit": {
        "class": "Woodlanders", "side": "goodbeast", "scale": "small",
        "nouns": {"Female": "rabbitmaid", "Male": "rabbit", "Any": "rabbit"},
        "palette": "dusty grey",
        "palette_pool": ["dusty grey", "sandy fawn", "warm brown",
                         "coal black", "snow white"],
        "head": "a round soft-cheeked head with long upright ears",
        "eyes": "wide nervous dark eyes",
        "integument": "thick soft fur",
        "arms": "short plump arms",
        "hands": "small blunt paws",
        "legs_feet": "strong digging hindpaws",
        "tail": "a round white bobtail",
        "extras": "a nose that never stops twitching",
        "weapons": ("a quarterstaff", "a sling", "a cudgel", "bare paws",
                    "no weapon", "a dagger"),
        "dialect": "plain Abbey speech",
        "allegiances": ("Mossflower woodlander", "Redwall Abbey", "masterless"),
    },
    "bat": {
        "class": "Woodlanders", "side": "goodbeast", "scale": "tiny",
        "nouns": {"Female": "batmaid", "Male": "bat", "Any": "bat"},
        "palette": "coal black",
        "palette_pool": ["coal black", "smoke grey", "warm brown"],
        "head": "a snub crumpled face with enormous cupped ears",
        "eyes": "tiny bead-black eyes half shut against the light",
        "integument": "fine velvet fur",
        "arms": "long finger-boned wings folded like a closed umbrella",
        "hands": "small hooked thumb-claws",
        "legs_feet": "spidery gripping footclaws",
        "tail": "a short tail webbed into the flight membrane",
        "wings": "leathery wings veined and translucent at the edges",
        "extras": "a habit of hanging upside down to think",
        "weapons": ("a dagger", "no weapon", "bare paws", "hooked claws",
                    "throwing knives"),
        "dialect": "old formal Abbey diction",
        "allegiances": ("Redwall Abbey", "masterless",
                        "Mossflower woodlander"),
    },
    "kingfisher": {
        "class": "Birds", "side": "wild", "scale": "tiny",
        "furred": False, "pelt_noun": "plumage",
        "nouns": {"Female": "kingfisher", "Male": "kingfisher",
                  "Any": "kingfisher"},
        "palette": "kingfisher blue",
        "palette_pool": ["kingfisher blue", "rust red"],
        "head": "a heavy head carrying a dagger of a beak",
        "eyes": "quick black eyes",
        "integument": "plumage that burns from the back down to the breast",
        "legs_feet": "tiny coral-red feet",
        "tail": "a stubby squared tail flushed rust",
        "wings": "short whirring wings",
        "weapons": ("a heavy beak", "hooked claws", "no weapon"),
        "dialect": "Sparra clipped speech",
        "allegiances": ("masterless", "an otter holt", "Mossflower woodlander"),
    },
    "shrike": {
        "class": "Birds", "side": "wild", "scale": "small",
        "furred": False, "pelt_noun": "plumage",
        "nouns": {"Female": "shrike", "Male": "shrike", "Any": "shrike"},
        "palette": "slate grey",
        "palette_pool": ["slate grey", "sandy fawn"],
        "head": "a neat grey head masked in black across the eyes",
        "eyes": "flat black eyes that do not blink",
        "integument": "crisp close-lying plumage",
        "legs_feet": "small strong feet with needle claws",
        "tail": "a long black tail edged white",
        "wings": "short blunt wings",
        "extras": "a hooked beak built for butchery",
        "weapons": ("a heavy beak", "hooked claws", "a curved dagger",
                    "no weapon"),
        "dialect": "coarse vermin snarl",
        "allegiances": ("masterless", "a vermin horde", "a Northlands warband"),
    },
    "goshawk": {
        "class": "Birds", "side": "wild", "scale": "large",
        "furred": False, "pelt_noun": "plumage",
        "nouns": {"Female": "goshawk", "Male": "goshawk", "Any": "goshawk"},
        "palette": "iron grey",
        "palette_pool": ["iron grey", "grizzled grey-and-brown", "slate grey"],
        "head": "a heavy-browed head with a white stripe over each eye",
        "eyes": "blazing orange eyes",
        "integument": "crisply barred plumage",
        "legs_feet": "thick yellow legs armed with black talons",
        "tail": "a long banded tail",
        "wings": "broad rounded wings built for the trees",
        "weapons": ("hooked claws", "a heavy beak", "no weapon"),
        "dialect": "a Northlands growl",
        "allegiances": ("masterless", "Salamandastron", "a Northlands warband"),
    },
    "buzzard": {
        "class": "Birds", "side": "wild", "scale": "large",
        "furred": False, "pelt_noun": "plumage",
        "nouns": {"Female": "buzzard", "Male": "buzzard", "Any": "buzzard"},
        "palette": "warm brown",
        "palette_pool": ["warm brown", "grizzled grey-and-brown", "sandy fawn"],
        "head": "a hunched brown-hooded head with a pale throat",
        "eyes": "yellow-rimmed eyes",
        "integument": "ragged loose plumage",
        "legs_feet": "stout feathered legs and blunt talons",
        "tail": "a broad fan of a tail",
        "wings": "wide soaring wings held in a shallow V",
        "weapons": ("hooked claws", "a heavy beak", "no weapon"),
        "dialect": "coarse vermin snarl",
        "allegiances": ("masterless", "a vermin horde", "Mossflower woodlander"),
    },
    "jackdaw": {
        "class": "Birds", "side": "vermin", "scale": "small",
        "furred": False, "pelt_noun": "plumage",
        "nouns": {"Female": "jackdaw", "Male": "jackdaw", "Any": "jackdaw"},
        "palette": "coal black",
        "palette_pool": ["coal black", "smoke grey"],
        "head": "a black head shawled in grey at the nape",
        "eyes": "startling pale silver eyes",
        "integument": "glossy tight plumage",
        "legs_feet": "wiry black feet",
        "tail": "a short square tail",
        "wings": "quick flicking wings",
        "extras": "a beak forever full of something stolen",
        "weapons": ("a heavy beak", "hooked claws", "a curved dagger",
                    "no weapon"),
        "dialect": "coarse vermin snarl",
        "allegiances": ("a vermin horde", "masterless", "a Northlands warband"),
    },
    "wood pigeon": {
        "class": "Birds", "side": "goodbeast", "scale": "small",
        "furred": False, "pelt_noun": "plumage",
        "nouns": {"Female": "wood pigeon", "Male": "wood pigeon",
                  "Any": "wood pigeon"},
        "palette": "dusty grey",
        "palette_pool": ["dusty grey", "smoke grey", "warm brown"],
        "head": "a small mild head on a thick neck",
        "eyes": "round orange eyes",
        "integument": "soft dense plumage",
        "legs_feet": "short pink feet",
        "tail": "a long tail banded dark at the tip",
        "wings": "broad clattering wings",
        "extras": "a bright collar patch at each side of the neck",
        "weapons": ("no weapon", "a heavy beak", "hooked claws"),
        "dialect": "plain Abbey speech",
        "allegiances": ("Mossflower woodlander", "Redwall Abbey", "masterless"),
    },
    "mink": {
        "class": "Vermin", "side": "vermin", "scale": "middling",
        "nouns": {"Female": "mink", "Male": "mink", "Any": "mink"},
        "palette": "coal black",
        "palette_pool": ["coal black", "warm brown", "smoke grey"],
        "head": "a low flat head with small round ears",
        "eyes": "small hard black eyes",
        "integument": "dense oily water-shedding fur",
        "arms": "short powerful arms",
        "hands": "half-webbed clawed paws",
        "legs_feet": "short webbed footpaws",
        "tail": "a thick bottle-brush tail",
        "extras": "a white smudge at the chin",
        "weapons": ("a curved dagger", "a poisoned blade", "a hooked spear",
                    "throwing knives", "a boat hook"),
        "dialect": "searat cant",
        "allegiances": ("a searat crew", "a corsair ship", "a vermin horde"),
    },
    # -- Not canon. See this module's 1.0.2 note. ---------------------------
    "brown bear": {
        "class": "Legends & Monsters", "side": "wild", "scale": "towering",
        "nouns": {"Female": "she-bear", "Male": "bear", "Any": "brown bear"},
        "palette": "warm brown",
        "palette_pool": ["warm brown", "grizzled grey-and-brown", "chestnut",
                         "sandy fawn"],
        "head": "a huge dished head with small round ears set far back",
        "eyes": "small brown eyes almost lost in the fur",
        "integument": "deep shaggy fur that moves like a coat two sizes big",
        "arms": "arms thicker through than a badger's leg",
        "hands": "great pads armed with blunt digging claws",
        "legs_feet": "flat heavy footpaws that leave a print like a shield",
        "tail": "a tail so short it is barely there",
        "extras": "a hump of muscle standing above the shoulders",
        "weapons": ("a great war-club", "a great iron-bound maul",
                    "a long-hafted war axe", "bare paws", "hooked claws",
                    "a two-handed greatsword"),
        "dialect": "a Northlands growl",
        "allegiances": ("masterless", "a Northlands warband", "Salamandastron"),
    },
    "black bear": {
        "class": "Legends & Monsters", "side": "wild", "scale": "towering",
        "nouns": {"Female": "she-bear", "Male": "bear", "Any": "black bear"},
        "palette": "coal black",
        "palette_pool": ["coal black", "smoke grey", "warm brown"],
        "head": "a long straight-profiled head with a tan muzzle",
        "eyes": "small glittering dark eyes",
        "integument": "coarse fur, glossy where the light catches it",
        "arms": "long reaching arms",
        "hands": "curved climbing claws on broad pads",
        "legs_feet": "heavy flat footpaws",
        "tail": "a short stub of a tail",
        "extras": "a pale crescent across the chest",
        "weapons": ("a great war-club", "a bearded axe", "a mace of black iron",
                    "bare paws", "hooked claws", "a war pick"),
        "dialect": "plain Abbey speech",
        "allegiances": ("masterless", "Mossflower woodlander", "Salamandastron"),
    },

}


# ---------------------------------------------------------------------------
# Weapon families
# ---------------------------------------------------------------------------
#
# Each species opts into families from ``redwall_pools.WEAPON_FAMILIES``. This
# is where the Arms & Gear pool gets its reach: the flat pool is compiled into
# per-species exclusion rules, so a weapon that no species opts into is a dead
# option no seed can ever roll.
#
# Curation notes, all of them load-bearing:
#
# * A species with a ONE-weapon identity is deliberately absent from this map.
#   ``mole`` (digging claws) and ``Gloomer`` (none) compile to *requirement*
#   rules, which are far cheaper for the solver than excluding an 87-value
#   complement, and adding a second value would flip them to the expensive form.
# * Serpents and fish get ``natural_cold`` only. They have no hands, and a
#   grass snake holding a falchion is the failure mode this map exists to
#   prevent.
# * Toads DO get held weapons -- the trident-carrying toads of Mossflower are
#   canon, and ``cruel`` is where the trident lives.

_WEAPON_FAMILIES_BY_SPECIES: dict[str, tuple[str, ...]] = {
    # -- Woodlanders --------------------------------------------------------
    "mouse": ("sling", "bow", "farm"),
    "squirrel": ("bow", "sling", "farm"),
    "hedgehog": ("farm", "sling"),
    "shrew": ("sling", "bow"),
    "vole": ("farm", "sling"),
    "dormouse": ("sling", "farm"),
    "harvest mouse": ("sling", "farm"),
    # -- Riverbeasts --------------------------------------------------------
    "otter": ("water", "sling", "naval"),
    "sea otter": ("water", "naval", "sling"),
    "beaver": ("farm", "dig", "water"),
    "watervole": ("water", "farm", "sling"),
    "water shrew": ("water", "sling"),
    # -- Warriors of the Mountain ------------------------------------------
    "badger": ("heavy", "farm"),
    "hare": ("bow", "farm"),
    "mountain hare": ("bow", "farm"),
    "wildcat": ("heavy", "cruel", "crude"),
    "pine marten": ("crude", "cruel", "bow"),
    # -- Birds --------------------------------------------------------------
    "sparrow": ("natural_bird",),
    "owl": ("natural_bird",),
    "magpie": ("natural_bird",),
    "raven": ("natural_bird",),
    "gull": ("natural_bird",),
    "falcon": ("natural_bird",),
    "heron": ("natural_bird", "water"),
    "crow": ("natural_bird",),
    "rook": ("natural_bird",),
    "kestrel": ("natural_bird",),
    "robin": ("natural_bird",),
    # -- Vermin -------------------------------------------------------------
    "rat": ("crude", "cruel", "naval"),
    "searat": ("naval", "crude", "cruel"),
    "painted rat": ("crude", "cruel"),
    "stoat": ("crude", "cruel"),
    "weasel": ("crude", "cruel"),
    "ferret": ("crude", "cruel", "bow"),
    "fox": ("crude", "cruel", "bow"),
    "sable": ("cruel", "crude", "heavy"),
    "ermine": ("crude", "cruel"),
    "polecat": ("crude", "cruel"),
    "wolverine": ("heavy", "crude", "cruel"),
    # -- Coldbloods ---------------------------------------------------------
    # grass snake, pike, eel, giant adder and the Deepcoiler are absent on
    # purpose: they carry "no weapon" as their whole allow-list, and their
    # anatomy slots already do the arming. See the one-weapon note above.
    "rabbit": ("farm", "sling"),
    "bat": ("sling",),
    "kingfisher": ("natural_bird",),
    "shrike": ("natural_bird",),
    "goshawk": ("natural_bird",),
    "buzzard": ("natural_bird",),
    "jackdaw": ("natural_bird",),
    "wood pigeon": ("natural_bird",),
    "mink": ("naval", "crude", "cruel", "water"),
    "brown bear": ("heavy", "farm"),
    "black bear": ("heavy", "farm"),
    "adder": ("natural_cold",),
    "monitor lizard": ("natural_cold", "crude"),
    "sand lizard": ("natural_cold", "crude"),
    "newt": ("natural_cold", "crude"),
    "toad": ("crude", "cruel"),
    "frog": ("crude", "natural_cold"),
    # -- Legends & Monsters -------------------------------------------------
    "Marlfox": ("cruel", "crude", "bow"),
    "Wearet": ("heavy", "crude"),
    "Bloodwrath badger": ("heavy",),
}

for _name, _families in _WEAPON_FAMILIES_BY_SPECIES.items():
    _entry = SPECIES[_name]
    if len(set(_entry["weapons"])) == 1:      # one-weapon identity; see above
        raise AssertionError(
            f"{_name} has a single-weapon identity and must not opt into a "
            f"weapon family -- its rule would flip from requirement to "
            f"exclusion")
    _seen = dict.fromkeys(_entry["weapons"])
    for _family in _families:
        for _weapon in WEAPON_FAMILIES[_family]:
            _seen.setdefault(_weapon, None)
    _entry["weapons"] = tuple(_seen)

# ---------------------------------------------------------------------------
# Derived views
# ---------------------------------------------------------------------------

#: ``{species: {Female|Male|Any: noun}}`` — replaces the human ``_GENDER_NOUN``.
SPECIES_NOUNS: dict[str, dict[str, str]] = {
    name: entry["nouns"] for name, entry in SPECIES.items()
}

#: ``{species: (weapon, ...)}`` — Phase 4 generates the complement of each
#: allow-list as exclusion rules.
WEAPON_BY_SPECIES: dict[str, tuple[str, ...]] = {
    name: tuple(entry["weapons"]) for name, entry in SPECIES.items()
}

#: ``{species: dialect}`` — the species' own register, and the default.
DIALECT_BY_SPECIES: dict[str, str] = {
    name: entry["dialect"] for name, entry in SPECIES.items()
}

#: Registers a side can plausibly reach beyond its own. An Abbot mouse speaking
#: old formal Abbey diction and a fox captaining a corsair ship in searat cant
#: are both canon, so dialect is an ALLOW-LIST rather than a single required
#: value -- the species' own register plus these.
_SIDE_REGISTERS: dict[str, tuple[str, ...]] = {
    "goodbeast": ("plain Abbey speech", "old formal Abbey diction"),
    "vermin": ("coarse vermin snarl", "searat cant", "a Northlands growl"),
    "wild": ("plain Abbey speech", "old formal Abbey diction",
             "coarse vermin snarl"),
}


def dialects_for(species: str) -> tuple[str, ...]:
    """Every register this species may plausibly speak, its own first."""
    entry = SPECIES.get(species)
    if not entry:
        return ()
    own = entry["dialect"]
    extra = _SIDE_REGISTERS.get(entry["side"], ())
    return (own, *(d for d in extra if d != own))

#: ``{species: scale tier}`` — seeds ``size_scale`` when the control is Auto,
#: so the *species field* biases scale and the control stays manual-only.
SCALE_BY_SPECIES: dict[str, str] = {
    name: entry["scale"] for name, entry in SPECIES.items()
}

#: ``{species: bool}`` — whether the field-side head vocabulary applies. A
#: furred beast is described by the muzzle/whiskers/ears/teeth fields; an
#: unfurred one is described by its own ``head`` slot and those fields are
#: suppressed, so the two can never contradict each other.
FURRED_BY_SPECIES: dict[str, bool] = {
    name: bool(entry.get("furred", True)) for name, entry in SPECIES.items()
}

#: ``{species: noun}`` — pelt, plumage, scales or hide.
PELT_NOUN_BY_SPECIES: dict[str, str] = {
    name: entry.get("pelt_noun", "pelt") for name, entry in SPECIES.items()
}

#: ``{species: side}`` — drives the goodbeast/vermin scopes and the rules that
#: keep a vermin out of an Abbey office.
SIDE_BY_SPECIES: dict[str, str] = {
    name: entry["side"] for name, entry in SPECIES.items()
}

#: Species names in a stable order, for the ``species`` field's option pool.
SPECIES_NAMES: tuple[str, ...] = tuple(SPECIES)

GOODBEAST_SPECIES: tuple[str, ...] = tuple(
    n for n, e in SPECIES.items() if e["side"] == "goodbeast")
VERMIN_SPECIES: tuple[str, ...] = tuple(
    n for n, e in SPECIES.items() if e["side"] == "vermin")


def creatures_view() -> dict[str, dict]:
    """Return SPECIES in the shape ``data/creatures.py`` expects.

    The Creature node's schema is a strict subset of this one: anatomy slots
    plus ``class``/``palette``/``palette_pool``, and nothing else. Deriving it
    here rather than copying the anatomy into a second file means a fixed
    typo in a mole's digging claws cannot be fixed in only one place.
    """
    keep = set(SPECIES_SLOTS) | {"class", "palette", "palette_pool"}
    out: dict[str, dict] = {}
    for name, entry in SPECIES.items():
        out[name] = {k: v for k, v in entry.items() if k in keep and v is not None}
    return out


def nouns_for(species: str | None, gender: str) -> str:
    """The sex-and-species noun for a lead sentence.

    Falls back to :data:`DEFAULT_NOUNS` for an unknown species, which is what a
    Creature-node hybrid or a user-supplied entry hits.
    """
    table = SPECIES_NOUNS.get(species or "", DEFAULT_NOUNS)
    return table.get(gender) or table.get("Any") or DEFAULT_NOUNS["Any"]


__all__ = [
    "SPECIES", "SPECIES_SLOTS", "REQUIRED_SLOTS", "DEFAULT_NOUNS",
    "SPECIES_NOUNS", "SPECIES_NAMES", "WEAPON_BY_SPECIES", "DIALECT_BY_SPECIES",
    "dialects_for",
    "FURRED_BY_SPECIES", "PELT_NOUN_BY_SPECIES",
    "SCALE_BY_SPECIES", "SIDE_BY_SPECIES", "GOODBEAST_SPECIES", "VERMIN_SPECIES",
    "creatures_view", "nouns_for",
    # re-exported so a consumer needs one import, not two
    "ALLEGIANCES", "CREATURE_CLASSES", "DIALECTS", "SCALE_TIERS", "SIDES", "WEAPONS",
    "WEAPON_FAMILIES",
]
