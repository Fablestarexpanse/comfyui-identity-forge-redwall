"""Redwall role presets for the Archetype node.

Each template is a dictionary of field names to concrete values. Fields not
listed default to "Random" when the template is applied, which is the point: an
archetype fixes what makes the role recognisable -- a Foremole's species,
dialect and digging claws -- and leaves everything else to roll.

Values must be real options in ``data.fields.FIELD_DEFINITIONS``, except
``outfit_description``, which is free-form costume prose and may contain
``{slot}`` placeholders filled from :data:`COSTUME_SLOTS`.

A value may be a **list** of alternatives, from which the node picks one by
seed. A ``variants`` block supplies per-sex overrides -- Abbot/Abbess and Badger
Lord/Badgermum are the textbook cases, and are why the mechanism exists.

The ``role`` FIELD and this node are complementary rather than redundant: the
field gives a rolled beast an office, while an archetype locks the whole
coherent look that goes with it.
"""
from __future__ import annotations

import re

from .redwall_pools import COSTUME_SLOTS  # noqa: F401  (re-exported)


def _article(value: str) -> str:
    """Return the indefinite article ("a"/"an") that fits ``value``.

    Naive vowel-letter test -- sufficient for every COSTUME_SLOTS value (the
    pools contain no silent-h or "unicorn"/"hour" exceptions). Mirrors
    ``nodes.identity_forge._a``; kept local so this data module never imports
    the nodes package.
    """
    return "an" if value[:1].lower() in "aeiou" else "a"


def fill_costume(template: str, rng) -> str:
    """Replace ``{slot}`` placeholders in a costume string with seeded picks.

    Each distinct slot is resolved once, so repeated ``{color}`` reads the same.
    Unknown placeholders are left untouched. An indefinite article written directly
    before a slot ("a {color}", "an {earth_tone}") is recomputed from the resolved
    value so it always agrees ("an emerald", "a tan"); an article governed by an
    intervening adjective ("an aristocratic {dark_color}") is left untouched.
    """
    chosen: dict[str, str] = {}

    def _pick(slot: str) -> str | None:
        if slot not in COSTUME_SLOTS:
            return None
        if slot not in chosen:
            chosen[slot] = rng.choice(COSTUME_SLOTS[slot])
        return chosen[slot]

    def _article_slot(match: "re.Match[str]") -> str:
        article, slot = match.group(1), match.group(2)
        value = _pick(slot)
        if value is None:
            return match.group(0)
        fixed = _article(value)
        if article[:1].isupper():
            fixed = fixed.capitalize()
        return f"{fixed} {value}"

    def _plain_slot(match: "re.Match[str]") -> str:
        value = _pick(match.group(1))
        return value if value is not None else match.group(0)

    # First resolve "a/an {slot}" pairs, recomputing the article from the value;
    # then fill any remaining slots. The shared ``chosen`` cache keeps repeated
    # slots equal regardless of which pass resolves them first.
    filled = re.sub(r"\b([Aa]n?)\s+\{(\w+)\}", _article_slot, template)
    return re.sub(r"\{(\w+)\}", _plain_slot, filled)



#: Redwall roles: Abbey offices, woodland trades, the mountain and the
#: hordes. Further additions belong in
#: ``docs/suggested-additions.md``.
ARCHETYPES: dict[str, dict[str, str]] = {

    # --- Redwall Abbey ---------------------------------------------------
    "Abbot": {
        "species": "mouse", "gender": "Male", "life_stage": "elder",
        "allegiance": "Redwall Abbey", "homeland": "Redwall Abbey",
        "role": "Abbot", "dialect": "old formal Abbey diction",
        "garb_style": "Abbey habit", "garb_color": "moss green",
        "garb_fabric": "homespun", "weapon": "no weapon",
        "medallion": "an Abbey medallion on a thong",
        "temperament": ["steady and kind", "patient", "gentle"],
        "location": "the Great Hall of Redwall Abbey",
        "variants": {
            "Female": {"role": "Abbess", "garb_color": "russet"},
            "Male": {"role": "Abbot"},
        },
    },
    "Abbey Recorder": {
        "species": "mouse", "life_stage": "elder", "allegiance": "Redwall Abbey",
        "role": "Recorder", "dialect": "old formal Abbey diction",
        "garb_style": "Abbey habit", "garb_color": "undyed",
        "weapon": "no weapon", "carried_item": "a rolled scroll",
        "location": "the gatehouse study, buried in scrolls",
        "temperament": ["patient", "solemn"],
    },
    "Abbey Champion": {
        "species": "mouse", "life_stage": "full-grown",
        "allegiance": "Redwall Abbey", "role": "Abbey Champion",
        "garb_style": "woodlander homespun", "garb_color": "forest green",
        "weapon": "a long sword", "armour": "a short mail shirt",
        "medallion": "a warrior's engraved medal",
        "temperament": ["iron-willed", "brave to a fault"],
        "location": "the tapestry alcove before Martin's likeness",
        "expression": "determined",
    },
    "Abbey Friar": {
        "species": ["mouse", "hedgehog", "squirrel"], "life_stage": "seasoned",
        "allegiance": "Redwall Abbey", "role": "Friar",
        "garb_style": "Abbey working dress", "garb_color": "cream",
        "weapon": "no weapon", "carried_item": "a wooden bowl",
        "location": "the Abbey kitchens amid steam and copper",
        "temperament": ["cheerful", "gruff but warm"],
        "build": "round and comfortable",
    },
    "Cellarhog": {
        "species": "hedgehog", "life_stage": "seasoned",
        "allegiance": "Redwall Abbey", "role": "Cellarhog",
        "garb_style": "Abbey working dress", "garb_color": "brown",
        "weapon": "a cudgel", "carried_item": "a flagon of October Ale",
        "location": "the Abbey wine cellars",
        "temperament": ["gruff but warm", "boisterous"],
    },
    "Infirmary Keeper": {
        "species": ["mouse", "vole", "squirrel"], "allegiance": "Redwall Abbey",
        "role": "Infirmary Keeper", "garb_style": "Abbey working dress",
        "garb_color": "undyed", "weapon": "no weapon",
        "charm": "a bundle of dried herbs at the belt",
        "location": "the Abbey infirmary with its rows of herb jars",
        "temperament": ["patient", "gentle"],
    },
    "Abbey Dibbun": {
        "species": ["mouse", "mole", "squirrel", "vole", "hedgehog"],
        "life_stage": "Dibbun", "allegiance": "Redwall Abbey",
        "role": "Abbey Dibbun", "garb_style": "Abbey working dress",
        "weapon": "no weapon", "armour": "no armour",
        "battle_scars": "no battle scars", "markings": "no markings",
        "location": "the Abbey orchard in full leaf",
        "temperament": ["boisterous", "cheerful"],
        "expression": ["a broad grin", "wide-eyed", "curious"],
    },

    # --- Mossflower and the clans ----------------------------------------
    "Foremole": {
        "species": "mole", "life_stage": "seasoned", "allegiance": "a mole crew",
        "role": "Foremole", "dialect": "broad molespeech",
        "garb_style": "woodlander homespun", "garb_color": "dark brown",
        "weapon": "digging claws", "headgear": "a mole's digging cap",
        "location": "a mole tunnel mouth in a bank",
        "temperament": ["steady and kind", "patient"],
    },
    "Skipper of Otters": {
        "species": "otter", "life_stage": "full-grown",
        "allegiance": "an otter holt", "role": "Skipper of Otters",
        "dialect": "otter riverbank drawl", "garb_style": "otter holt rig",
        "weapon": "a sling", "build": "river-lean", "condition": "hard-muscled",
        "location": "the bank of the River Moss",
        "temperament": ["boisterous", "loyal"],
    },
    "Guosim Log-a-Log": {
        "species": "shrew", "allegiance": "the Guosim shrews",
        "role": "Guosim Log-a-Log", "dialect": "Guosim shrew bluster",
        "garb_style": "Guosim kilt", "weapon": "a rapier",
        "girdle": "a broad leather belt",
        "location": "a log raft on slow water",
        "temperament": ["quick-tempered", "loyal"],
    },
    "Treetop Scout": {
        "species": "squirrel", "allegiance": "a squirrel treetop clan",
        "role": "treetop scout", "garb_style": "woodlander homespun",
        "garb_color": "moss green", "weapon": "a longbow",
        "carried_item": "a bundle of arrows",
        "location": "the canopy walkway between two oaks",
        "temperament": ["wary", "cautious"], "condition": "fit",
    },
    "Travelling Bard": {
        "species": ["mouse", "squirrel", "hedgehog"],
        "allegiance": "masterless", "role": "travelling bard",
        "garb_style": "bardic motley", "weapon": "a dagger",
        "carried_item": "a hand drum",
        "location": "a sunlit clearing in Mossflower Wood",
        "temperament": ["cheerful", "vain", "sly"],
    },
    "Hedgehog Wanderer": {
        "species": "hedgehog", "allegiance": "masterless",
        "role": "hedgehog wanderer", "garb_style": "travelling gear",
        "garb_color": "russet", "weapon": "a quarterstaff",
        "cloak": "a long travelling cloak",
        "location": "an old drove road", "condition": "road-worn",
        "temperament": ["gruff but warm", "cautious"],
    },
    "Guosim Shrew Warrior": {
        "species": "shrew", "allegiance": "the Guosim shrews",
        "role": "warrior", "dialect": "Guosim shrew bluster",
        "garb_style": "Guosim kilt", "weapon": "a rapier",
        "sidearm": "a belt dagger", "condition": "fit",
        "location": "a stream ford under alders",
        "temperament": ["quick-tempered", "reckless"],
    },

    # --- Salamandastron and the Long Patrol ------------------------------
    "Badger Lord": {
        "species": "badger", "gender": "Male", "life_stage": "seasoned",
        "allegiance": "Salamandastron", "role": "Badger Lord",
        "garb_style": "mountain war dress", "weapon": "a battleaxe",
        "armour": "banded plate", "build": "heavy-shouldered",
        "stature": "towering", "condition": "battle-hardened",
        "location": "the forge deep inside Salamandastron",
        "temperament": ["iron-willed", "solemn"],
        "variants": {
            "Female": {"role": "Badger Mother", "weapon": "a war hammer"},
            "Male": {"role": "Badger Lord"},
        },
    },
    "Long Patrol Colonel": {
        "species": "hare", "life_stage": "seasoned", "allegiance": "the Long Patrol",
        "role": "Long Patrol Colonel", "dialect": "hare regimental speech",
        "garb_style": "Long Patrol tunic", "garb_color": "forest green",
        "weapon": "a sabre", "posture": "square-shouldered",
        "location": "the Long Patrol barracks",
        "temperament": ["boisterous", "brave to a fault"],
    },
    "Long Patrol Runner": {
        "species": "hare", "life_stage": "young", "allegiance": "the Long Patrol",
        "role": "Long Patrol runner", "dialect": "hare regimental speech",
        "garb_style": "Long Patrol field kit", "weapon": "a javelin",
        "build": "rangy", "condition": "fit", "stature": "long-limbed",
        "location": "the Western Plains under open sky",
        "temperament": ["reckless", "cheerful"],
    },
    "Mountain Forge-Smith": {
        # Badger only: a hare cannot swing a war hammer.
        "species": "badger", "allegiance": "Salamandastron",
        "role": "mountain forge-smith", "garb_style": "mountain war dress",
        "weapon": "a war hammer", "condition": "hard-muscled",
        "location": "the forge deep inside Salamandastron",
        "pelt_condition": "roughened",
        "temperament": ["patient", "gruff but warm"],
    },

    # --- Vermin ----------------------------------------------------------
    "Vermin Warlord": {
        "species": ["rat", "ferret", "wildcat", "fox"], "life_stage": "seasoned",
        "allegiance": "a vermin horde", "role": "vermin warlord",
        "garb_style": "horde war gear", "weapon": "a scimitar",
        "armour": "a scavenged breastplate", "ear_rings": "heavy gold hoops",
        "location": "a warlord's tent hung with trophies",
        "temperament": ["cruel", "vain"], "expression": "cold and appraising",
    },
    "Horde Captain": {
        "species": ["rat", "stoat", "weasel", "ferret"],
        "allegiance": "a vermin horde", "role": "horde captain",
        "garb_style": "horde war gear", "weapon": "a cutlass",
        "sidearm": "a belt dagger", "ear_rings": "a row of brass rings in one ear",
        "location": "a rough stockade of sharpened stakes",
        "temperament": ["cruel", "sly"],
    },
    "Searat Corsair": {
        "species": "searat", "allegiance": "a corsair ship",
        "role": "searat corsair", "dialect": "searat cant",
        "garb_style": "corsair plunder", "weapon": "a cutlass",
        "headgear": "a feathered corsair hat", "pawwear": "tall sea boots",
        "location": "the deck of a corsair ship",
        "pelt_condition": "sea-salted",
        "temperament": ["greedy", "boisterous"],
    },
    "Vermin Seer": {
        "species": ["fox", "rat"], "life_stage": "elder",
        "allegiance": "a vermin horde", "role": "vermin seer",
        "garb_style": "vermin rags", "weapon": "no weapon",
        "charm": "a seer's rattle", "medallion": "no medallion",
        "location": "a cave mouth stinking of smoke",
        "temperament": ["cunning", "sly"], "expression": "sly",
    },
    "Slavemaster": {
        "species": ["ferret", "rat", "weasel"], "allegiance": "a vermin horde",
        "role": "slavemaster", "garb_style": "horde war gear",
        "weapon": "a whip", "armour": "a studded leather jerkin",
        "location": "a slave pit dug into clay",
        "temperament": ["cruel", "greedy"], "expression": "scowling",
    },
    "Marlfox": {
        "species": "Marlfox", "allegiance": "a vermin horde",
        "role": "assassin", "garb_style": "vermin rags",
        "garb_color": "grey", "weapon": "a poisoned blade",
        "pelt_color": "smoke grey", "pelt_condition": "sleek and well-kept",
        "location": "a deep beech grove",
        "temperament": ["cunning", "sly"], "expression": "cold and appraising",
    },
    # --- Abbey, continued -------------------------------------------------
    "Abbey Gatekeeper": {
        "species": ["mouse", "hedgehog", "vole"], "allegiance": "Redwall Abbey",
        "role": "Gatekeeper", "garb_style": "Abbey working dress",
        "garb_color": "brown", "weapon": "a quarterstaff",
        "carried_item": "a lantern", "location": "the gatehouse doorway",
        "temperament": ["wary", "gruff but warm"], "expression": "level and unhurried",
    },
    "Abbey Bellringer": {
        "species": ["mouse", "squirrel", "otter"], "allegiance": "Redwall Abbey",
        "role": "Bellringer", "garb_style": "Abbey working dress",
        "garb_color": "undyed", "weapon": "no weapon",
        "location": "the belfry beneath the Joseph Bell",
        "temperament": ["cheerful", "boisterous"], "condition": "hard-muscled",
    },
    "Abbey Herbalist": {
        "species": ["mouse", "vole", "hedgehog"], "allegiance": "Redwall Abbey",
        "role": "healer", "garb_style": "Abbey habit", "garb_color": "moss green",
        "weapon": "no weapon", "carried_item": "a bunch of herbs",
        "charm": "a bundle of dried herbs at the belt",
        "location": "the herb garden", "temperament": ["patient", "gentle"],
    },
    "Abbey Gardener": {
        "species": ["mole", "hedgehog", "vole"], "allegiance": "Redwall Abbey",
        "role": "farmer", "garb_style": "Abbey working dress",
        "garb_color": "brown", "weapon": "no weapon", "pawwear": "bare paws",
        "location": "the vegetable beds behind the Abbey",
        "temperament": ["steady and kind", "patient"], "condition": "well-fed",
    },
    "Abbey Beekeeper": {
        "species": ["mouse", "hedgehog", "squirrel"], "allegiance": "Redwall Abbey",
        "role": "farmer", "garb_style": "Abbey working dress",
        "garb_color": "cream", "weapon": "no weapon", "headgear": "a straw sun hat",
        "location": "the beehives at the orchard edge",
        "temperament": ["patient", "cautious"],
    },
    "Abbey Brewer": {
        "species": "hedgehog", "allegiance": "Redwall Abbey", "role": "Cellarhog",
        "garb_style": "Abbey working dress", "garb_color": "russet",
        "weapon": "a cudgel", "carried_item": "a flagon of October Ale",
        "location": "the Abbey wine cellars", "build": "round and comfortable",
        "temperament": ["boisterous", "cheerful"],
    },
    "Abbey Storyteller": {
        "species": ["mouse", "squirrel", "hedgehog"], "life_stage": "elder",
        "allegiance": "Redwall Abbey", "role": "Recorder",
        "garb_style": "Abbey habit", "garb_color": "plum", "weapon": "no weapon",
        "carried_item": "a rolled scroll", "location": "Cavern Hole, warm with firelight",
        "temperament": ["cheerful", "patient"], "expression": "a warm smile",
    },
    "Abbey Novice": {
        "species": ["mouse", "vole", "squirrel"], "life_stage": "young",
        "allegiance": "Redwall Abbey", "role": "Recorder",
        "garb_style": "Abbey habit", "garb_color": "undyed", "weapon": "no weapon",
        "location": "the Abbey library", "condition": "soft from Abbey living",
        "temperament": ["cautious", "gentle"], "expression": "curious",
    },
    "Abbey Wallguard": {
        "species": ["otter", "squirrel", "hedgehog"], "allegiance": "Redwall Abbey",
        "role": "warrior", "garb_style": "woodlander homespun",
        "garb_color": "forest green", "weapon": "a sling",
        "armour": "a leather jerkin", "location": "the north rampart walltop of Redwall",
        "temperament": ["wary", "loyal"], "posture": "square-shouldered",
    },
    "Abbey Cook": {
        "species": ["mouse", "hedgehog", "mole"], "allegiance": "Redwall Abbey",
        "role": "cook", "garb_style": "Abbey working dress", "garb_color": "cream",
        "weapon": "no weapon", "carried_item": "a wooden bowl",
        "location": "the Abbey kitchens amid steam and copper",
        "build": "round and comfortable", "temperament": ["cheerful", "quick-tempered"],
    },

    # --- Mossflower and the clans ----------------------------------------
    "Otter Fisher": {
        "species": "otter", "allegiance": "an otter holt", "role": "fisher",
        "dialect": "otter riverbank drawl", "garb_style": "otter holt rig",
        "weapon": "a boat hook", "carried_item": "a fishing net",
        "location": "a fish trap staked in the shallows",
        "build": "river-lean", "temperament": ["boisterous", "cheerful"],
    },
    "Holt Warrior": {
        "species": "otter", "allegiance": "an otter holt", "role": "warrior",
        "dialect": "otter riverbank drawl", "garb_style": "otter holt rig",
        "weapon": "a javelin", "condition": "hard-muscled",
        "location": "an otter holt entrance below the bank",
        "temperament": ["brave to a fault", "loyal"], "expression": "fierce",
    },
    "Guosim Ferrymaster": {
        "species": "shrew", "allegiance": "the Guosim shrews", "role": "warrior",
        "dialect": "Guosim shrew bluster", "garb_style": "Guosim kilt",
        "weapon": "a rapier", "carried_item": "a coil of rope",
        "location": "a rope ferry crossing",
        "temperament": ["quick-tempered", "boisterous"],
    },
    "Mole Tunneller": {
        "species": "mole", "allegiance": "a mole crew", "role": "farmer",
        "dialect": "broad molespeech", "garb_style": "woodlander homespun",
        "garb_color": "dark brown", "weapon": "digging claws",
        "headgear": "a mole's digging cap", "location": "a mole tunnel mouth in a bank",
        "temperament": ["steady and kind", "gruff but warm"],
    },
    "Squirrel Archer": {
        "species": "squirrel", "allegiance": "a squirrel treetop clan",
        "role": "warrior", "garb_style": "woodlander homespun",
        "garb_color": "moss green", "weapon": "a longbow",
        "carried_item": "a bundle of arrows", "build": "wiry", "condition": "fit",
        "location": "an ancient hollow yew", "temperament": ["wary", "loyal"],
    },
    "Vole Farmer": {
        "species": "vole", "allegiance": "Mossflower woodlander", "role": "farmer",
        "garb_style": "woodlander homespun", "garb_color": "ochre",
        "weapon": "no weapon", "location": "a flooded water-meadow",
        "temperament": ["cautious", "steady and kind"],
    },
    "Shrew Boatwright": {
        "species": "shrew", "allegiance": "the Guosim shrews", "role": "warrior",
        "dialect": "Guosim shrew bluster", "garb_style": "Guosim kilt",
        "weapon": "a short sword", "carried_item": "a coil of rope",
        "location": "a punt drawn up in the reeds",
        "temperament": ["gruff but warm", "patient"],
    },
    "Sparra Warrior": {
        "species": "sparrow", "allegiance": "the Sparra tribe", "role": "warrior",
        "dialect": "Sparra clipped speech", "garb_style": "woodlander homespun",
        "weapon": "a dagger", "location": "the canopy walkway between two oaks",
        "temperament": ["reckless", "quick-tempered"], "expression": "fierce",
    },
    "Woodland Healer": {
        "species": ["mouse", "vole", "hedgehog"], "allegiance": "Mossflower woodlander",
        "role": "healer", "garb_style": "travelling gear", "garb_color": "moss green",
        "weapon": "no weapon", "charm": "a bundle of dried herbs at the belt",
        "location": "a fern hollow", "temperament": ["gentle", "patient"],
    },
    "Woodland Trader": {
        "species": ["hedgehog", "mouse", "squirrel"],
        "allegiance": "Mossflower woodlander", "role": "wanderer",
        "garb_style": "travelling gear", "weapon": "a quarterstaff",
        "cloak": "a long travelling cloak", "condition": "road-worn",
        "location": "an old drove road", "temperament": ["sly", "cheerful"],
    },
    "Charcoal Burner": {
        # Not a mole: a mole fights with its digging claws and nothing else.
        "species": ["hedgehog", "vole"], "allegiance": "Mossflower woodlander",
        "role": "farmer", "garb_style": "woodlander homespun", "garb_color": "charcoal",
        "weapon": "a cudgel", "pelt_condition": "dust-dulled",
        "location": "a charcoal burner's clearing",
        "temperament": ["gruff but warm", "solemn"],
    },
    "Hermit of Mossflower": {
        "species": ["badger", "hedgehog"], "life_stage": "elder",
        "allegiance": "masterless", "role": "wanderer",
        "garb_style": "travelling gear", "garb_color": "grey",
        "weapon": "a quarterstaff", "carried_item": "a pilgrim staff",
        "location": "a woodcutter's abandoned hut",
        "temperament": ["solemn", "wary"], "posture": "leaning on a staff",
    },

    # --- Salamandastron and the Long Patrol ------------------------------
    "Long Patrol Sergeant": {
        "species": "hare", "allegiance": "the Long Patrol", "role": "galloper",
        "dialect": "hare regimental speech", "garb_style": "Long Patrol field kit",
        "weapon": "a sabre", "posture": "square-shouldered",
        "condition": "battle-hardened", "location": "the Long Patrol barracks",
        "temperament": ["boisterous", "loyal"], "expression": "stern",
    },
    "Long Patrol Galloper": {
        "species": "hare", "life_stage": "young", "allegiance": "the Long Patrol",
        "role": "Long Patrol runner", "dialect": "hare regimental speech",
        "garb_style": "Long Patrol field kit", "weapon": "a javelin",
        "build": "rangy", "stature": "long-limbed", "condition": "fit",
        "location": "a bare ridge with the wind up",
        "temperament": ["reckless", "cheerful"],
    },
    "Mountain Sentry": {
        "species": "hare", "allegiance": "Salamandastron", "role": "warrior",
        "dialect": "hare regimental speech", "garb_style": "Long Patrol field kit",
        "weapon": "a longbow", "cloak": "an oiled rain cloak",
        "location": "the mountain's beacon platform",
        "temperament": ["wary", "patient"], "posture": "wary and half-turned",
    },
    "Salamandastron Armourer": {
        "species": "badger", "allegiance": "Salamandastron",
        "role": "mountain forge-smith", "garb_style": "mountain war dress",
        "weapon": "a war hammer", "condition": "hard-muscled",
        "pelt_condition": "roughened", "location": "the armoury, racked with spears",
        "temperament": ["patient", "gruff but warm"],
    },
    "Badgermum of the Abbey": {
        "species": "badger", "gender": "Female", "life_stage": "seasoned",
        "allegiance": "Redwall Abbey", "role": "Badger Mother",
        "garb_style": "Abbey working dress", "garb_color": "undyed",
        "weapon": "no weapon", "build": "broad", "stature": "towering",
        "location": "the Abbey kitchens amid steam and copper",
        "temperament": ["steady and kind", "iron-willed"],
    },
    "Bloodwrath Badger": {
        "species": "Bloodwrath badger", "allegiance": "Salamandastron",
        "role": "warrior", "garb_style": "mountain war dress",
        "weapon": "a double-headed axe", "eye_color": "red",
        "build": "barrel-chested", "stature": "towering",
        "condition": "battle-hardened", "expression": "fierce",
        "location": "a shingle beach under grey cloud",
        "temperament": ["reckless", "iron-willed"],
    },

    # --- Vermin -----------------------------------------------------------
    "Searat Bosun": {
        "species": "searat", "allegiance": "a corsair ship", "role": "horde captain",
        "dialect": "searat cant", "garb_style": "corsair plunder",
        "weapon": "a boarding pike", "pawwear": "tall sea boots",
        "pelt_condition": "sea-salted", "location": "a corsair ship's crowded hold",
        "temperament": ["cruel", "boisterous"],
    },
    "Corsair Captain": {
        "species": ["searat", "fox", "stoat"], "allegiance": "a corsair ship",
        "role": "searat corsair", "dialect": "searat cant",
        "garb_style": "corsair plunder", "weapon": "a scimitar",
        "headgear": "a feathered corsair hat", "ear_rings": "heavy gold hoops",
        "location": "the rail of a ship at open sea",
        "temperament": ["vain", "greedy"], "expression": "smug",
    },
    "Horde Standard-Bearer": {
        "species": ["rat", "stoat", "weasel"], "allegiance": "a vermin horde",
        "role": "horde captain", "garb_style": "horde war gear",
        "weapon": "a hunting spear", "armour": "a scavenged breastplate",
        "location": "a rough stockade of sharpened stakes",
        "temperament": ["cruel", "vain"],
    },
    "Vermin Tracker": {
        "species": ["fox", "weasel", "stoat"], "allegiance": "a vermin horde",
        "role": "tracker", "garb_style": "vermin rags", "weapon": "a dagger",
        "build": "lean", "condition": "road-worn", "posture": "hunched",
        "location": "a deer track through bracken",
        "temperament": ["cunning", "wary"], "expression": "sly",
    },
    "Vermin Assassin": {
        "species": ["sable", "fox", "Marlfox"], "allegiance": "a vermin horde",
        "role": "assassin", "garb_style": "vermin rags", "garb_color": "black",
        "weapon": "a poisoned blade", "sidearm": "a hidden blade",
        "location": "a torch-lit tunnel under a fortress",
        "temperament": ["cunning", "cruel"], "expression": "cold and appraising",
    },
    "Juska Chieftain": {
        "species": ["ferret", "rat", "fox"], "allegiance": "a Juska tribe",
        "role": "horde captain", "garb_style": "vermin rags",
        "weapon": "a hunting spear", "markings": "clan tattoos on the forearms",
        "charm": "a string of small bones", "location": "a vermin camp of hide tents",
        "temperament": ["quick-tempered", "cruel"],
    },
    "Northlands Raider": {
        "species": ["wolverine", "wildcat"],
        "allegiance": "a Northlands warband", "role": "warrior",
        "dialect": "a Northlands growl", "garb_style": "horde war gear",
        "weapon": "a broadsword", "cloak": "a fur-trimmed mantle",
        "location": "a snowbound pass", "condition": "battle-hardened",
        "temperament": ["cruel", "iron-willed"],
    },
    "Slave Overseer": {
        "species": ["ferret", "rat", "polecat"], "allegiance": "a vermin horde",
        "role": "slavemaster", "garb_style": "horde war gear",
        "weapon": "a whip", "armour": "a studded leather jerkin",
        "location": "a slave pit dug into clay",
        "temperament": ["cruel", "greedy"], "expression": "scowling",
    },
    "Wildcat Warlord": {
        "species": "wildcat", "allegiance": "a vermin horde", "role": "vermin warlord",
        "garb_style": "horde war gear", "weapon": "a scimitar",
        "armour": "banded plate", "cloak": "a heavy war cloak pinned at the shoulder",
        "build": "powerfully built", "stature": "tall",
        "location": "the broken walls of Kotir",
        "temperament": ["cruel", "vain"], "expression": "cold and appraising",
    },
    "Painted Tribesbeast": {
        "species": "painted rat", "allegiance": "a Juska tribe", "role": "warrior",
        "garb_style": "vermin rags", "weapon": "a poisoned blade",
        "markings": "warpaint daubed across the face",
        "charm": "a string of small bones", "location": "a pine forest, dark and silent",
        "temperament": ["reckless", "cruel"],
    },
    "Toad Marsh-King": {
        "species": "toad", "allegiance": "a vermin horde", "role": "vermin warlord",
        "garb_style": "corsair plunder", "weapon": "a hooked spear",
        "medallion": "a heavy gold locket, plainly stolen",
        "location": "the marshes, flat and misted",
        "temperament": ["greedy", "vain"], "build": "thickset",
    },
    "Monitor Guard": {
        "species": "monitor lizard", "allegiance": "a vermin horde",
        "role": "warrior", "garb_style": "horde war gear",
        "weapon": "a boarding pike", "armour": "a scale corselet",
        "location": "a collapsed tower half swallowed by ivy",
        "temperament": ["cruel", "patient"], "expression": "neutral",
    },

    # --- Wild and unaligned ----------------------------------------------
    "Owl Sage": {
        "species": "owl", "life_stage": "elder", "allegiance": "masterless",
        "role": "healer", "dialect": "old formal Abbey diction",
        "garb_style": "travelling gear", "weapon": "hooked claws",
        "location": "an ancient hollow yew",
        "temperament": ["solemn", "patient"], "expression": "level and unhurried",
    },
    "Riverbank Fisher": {
        "species": ["otter", "beaver"],
        "allegiance": "Mossflower woodlander", "role": "fisher",
        "garb_style": "otter holt rig", "weapon": "a boat hook",
        "carried_item": "a fishing net", "location": "a heron's pool at dawn",
        "temperament": ["patient", "cheerful"],
    },
    "Great Adder": {
        "species": "giant adder", "allegiance": "masterless", "role": "wanderer",
        "garb_style": "vermin rags", "weapon": "no weapon",
        "stature": "towering", "location": "the ruins of Loamhedge",
        "temperament": ["cunning", "cruel"], "expression": "cold and appraising",
    },
    "Shore Scavenger": {
        "species": ["gull", "magpie", "raven"], "allegiance": "masterless",
        "role": "wanderer", "garb_style": "vermin rags",
        "weapon": "a heavy beak", "location": "the strand littered with driftwood",
        "temperament": ["greedy", "sly"],
    },

}


def get_archetype_names() -> list[str]:
    """Return sorted list of available archetype names."""
    return sorted(ARCHETYPES.keys())


def get_archetype_preset(name: str) -> dict[str, str]:
    """Return field preset for the named archetype."""
    return ARCHETYPES.get(name, {}).copy()


# Merge optional user-supplied archetypes (./user_options.json, "archetypes"
# section) so they survive ``git pull``. Done last so user entries can override
# a built-in of the same name.
from .user_options import apply_user_archetypes  # noqa: E402

apply_user_archetypes(ARCHETYPES)
