"""Field definitions and option pools for Redwall Forge.

The schema half of the Phase 4 pivot (see ``docs/redwall-pivot.md``). The human
pack's 74 fields — 92 ethnicities, 20 skin tones, a Makeup group, 280
contemporary locations — are gone; what replaces them is the Redwall axis set:
species, seasons of age, pelt, allegiance, garb, weapon, dialect.

**This module is assembled, not typed out.** The option values live in
``data/redwall_pools.py`` and ``data/species.py``; here they are given a group,
a gender split and an ``optional`` flag. The human original was a 2,200-line
literal, which meant a value existed in two places the moment anything else
needed it. Building the dict from the pools means the constraint generator, the
species table and the widget schema cannot disagree about what an option is.

Field schema — the only keys the engine reads:

==================== ======== ==================================================
key                  required meaning
==================== ======== ==================================================
``group``            yes      one of ``_GROUP_ORDER`` in nodes/identity_forge.py
``female_options``   yes      the pool under gender Female
``male_options``     yes      the pool under Male; "Any" unions both
``optional``         yes      may resolve to "None" when the pool empties
``control``          no       never randomized, never described, widget-owned
``weights``          no       ``{value: number}`` all-gender draw weights
``male_weights``     no       male-only overlay, wins on key collision
``natural_pelt_colors`` no    ``pelt_color`` only — the Natural-only subset
==================== ======== ==================================================

**Ordering.** ComfyUI stores ``widgets_values`` positionally, so in the human
pack fields were strictly append-only. Phase 4 discharges that constraint once,
deliberately: the schema is rebuilt in logical group order and every pre-pivot
saved workflow loses its widget values. That is why the version goes to 1.0.0
and why ``nodes/identity_forge_vault_load.py`` refuses a pre-pivot vault entry
rather than half-loading it. **From 1.0.0 onward the append-only rule is back in
force** — add a new field at the end of ``_FIELDS``, never in the middle.
``FIELD_TO_GROUP`` in ``js/identity_forge.js`` puts it in the right UI section
regardless of where it sits in the dict.
"""
from __future__ import annotations

from collections import OrderedDict
import re

from .redwall_pools import (
    AGE_SEASONS, ALLEGIANCES, ARM_RINGS, ARMOUR, BATTLE_SCARS, BROWS, BUILDS,
    CARRIED_ITEMS, CHARMS, CLOAKS, COMPOSITIONS, CONDITIONS, DIALECTS,
    EAR_RINGS, EARS, EXPRESSIONS, EYE_COLORS, EYE_SHAPES,
    GARB_COLOR_ADJECTIVES, GARB_COLORS, GARB_DESCRIPTIONS, GARB_FABRIC_TAILS,
    GARB_FABRICS, GARB_STYLES, GIRDLES, HEAD_SHAPES, HEADGEAR, HOMELANDS,
    JAWS, LIFE_STAGES, LIGHTING_FAMILIES, LOCATION_FAMILIES, LOCATION_OPTIONS,
    MARKINGS, MEDALLIONS, MOODS, MUZZLES, PAWS_CLAWS, PAWWEAR, PELT_COLORS,
    PELT_CONDITIONS, PELT_PATTERNS, PIERCINGS, POSE_FAMILIES, POSES, POSTURES,
    ROLES,
    RENDER_LAYOUTS,
    SCAR_PLACEMENTS, SEASONS, SEASONS_BY_LIFE_STAGE, SHIELDS, SHOT_TYPES,
    SURCOATS, BACK_CARRIED, BADGES, PAWWRAPS,
    SIDEARMS, STATURES, STUDIO_BACKDROPS, TAIL_RINGS, TAILS, TEETH,
    TEMPERAMENTS, UNNATURAL_PELT_COLORS, WEAPONS, WHISKERS,
    FACE_DEPENDENT_POSES, FURNITURE_DEPENDENT_POSES, HAND_OCCUPIED_POSES,
    WEAPON_DEPENDENT_POSES, INDOOR_LOCATIONS,
    OUTDOOR_LOCATIONS as _OUTDOOR_LOCATIONS,
)
from .species import SPECIES_NAMES
from .eras import ERA_DEFAULT, ERA_OPTIONS, ERA_RANDOM, ERAS

# Re-exported under the engine's expected name.
OUTDOOR_LOCATIONS: frozenset[str] = _OUTDOOR_LOCATIONS

# ---------------------------------------------------------------------------
# Field assembly
# ---------------------------------------------------------------------------


def _f(group: str, options, *, optional: bool = False, male=None,
       control: bool = False, weights=None, male_weights=None, **extra) -> dict:
    """Build one field definition.

    ``male`` supplies a divergent male pool; omitted, both sexes share one.
    Redwall garb and anatomy are barely sexed — a habit is a habit — so
    divergence is rare here by design, which keeps the generated
    ``GENDER_POOLS`` block in ``js/identity_forge.js`` small.
    """
    meta: dict = {
        "group": group,
        "female_options": list(options),
        "male_options": list(male if male is not None else options),
        "optional": optional,
    }
    if control:
        meta["control"] = True
    if weights:
        meta["weights"] = weights
    if male_weights:
        meta["male_weights"] = male_weights
    meta.update(extra)
    return meta


#: Pelt colours a beast can actually be born with. The Natural-only scope keeps
#: to these; Full spectrum also allows the dyed and daubed pelts a Marlfox, a
#: Juska tribesbeast or a Doomwyte masker turns up in.
_NATURAL_PELTS = list(PELT_COLORS)
_ALL_PELTS = list(PELT_COLORS) + list(UNNATURAL_PELT_COLORS)

_FIELDS: list[tuple[str, dict]] = [
    # -- Beast --------------------------------------------------------------
    # species leads the whole dict on purpose: _randomize_fields walks in dict
    # order, so every later pool filter and every species-keyed constraint rule
    # can already see what beast this is.
    # Weighted, not flat. Drawn flat over 55 species the six iconic
    # Redwall beasts were 17.6% of rolls and Legends & Monsters 12.8% --
    # a monster every eight beasts. These shares put Woodlanders and
    # Vermin in front, keep the mountain and the rivers solid, and make a
    # Deepcoiler the once-a-novel event it is in the books.
    ("species", _f("Beast", SPECIES_NAMES, weights={
        "mouse": 5.0,
        "squirrel": 4.0,
        "mole": 3.5,
        "hedgehog": 3.0,
        "shrew": 2.5,
        "vole": 2.0,
        "dormouse": 1.0,
        "harvest mouse": 1.0,
        "otter": 5.0,
        "sea otter": 1.5,
        "beaver": 1.2,
        "watervole": 1.0,
        "water shrew": 1.0,
        "badger": 4.0,
        "hare": 4.0,
        "mountain hare": 1.0,
        "wildcat": 1.2,
        "pine marten": 0.8,
        "rat": 4.0,
        "fox": 3.0,
        "searat": 3.0,
        "stoat": 2.5,
        "weasel": 2.5,
        "ferret": 2.5,
        "polecat": 1.0,
        "sable": 0.8,
        "ermine": 0.8,
        "painted rat": 0.8,
        "wolverine": 0.6,
        "sparrow": 1.5,
        "owl": 1.2,
        "raven": 0.8,
        "crow": 0.6,
        "magpie": 0.6,
        "gull": 0.6,
        "robin": 0.6,
        "falcon": 0.5,
        "kestrel": 0.5,
        "heron": 0.5,
        "rook": 0.5,
        "adder": 1.0,
        "monitor lizard": 0.8,
        "toad": 0.8,
        "frog": 0.5,
        "newt": 0.4,
        "grass snake": 0.4,
        "eel": 0.4,
        "sand lizard": 0.4,
        "pike": 0.3,
        "Marlfox": 0.6,
        "Bloodwrath badger": 0.4,
        "Wearet": 0.3,
        "giant adder": 0.3,
        "Deepcoiler": 0.2,
        "Gloomer": 0.2,
        # -- 1.0.2 additions ------------------------------------------------
        "rabbit": 2.0,
        "bat": 0.8,
        "mink": 0.8,
        "shrike": 0.5,
        "jackdaw": 0.5,
        "goshawk": 0.5,
        "wood pigeon": 0.5,
        "buzzard": 0.4,
        "kingfisher": 0.4,
        # Not canon, and weighted so a random roll almost never lands here.
        # See the 1.0.2 note in data/species.py.
        "brown bear": 0.15,
        "black bear": 0.15,
        # -- 1.6.0 additions ------------------------------------------------
        "seal": 0.8,
        "goose": 0.6,
        "pygmy shrew": 0.6,
        "golden eagle": 0.5,
        "barn owl": 0.5,
        "osprey": 0.4,
        "swan": 0.4,
        "puffin": 0.4,
        "cormorant": 0.4,
        "sparrowhawk": 0.4,
        # Not canon; same treatment as the bears. See data/species.py.
        "hamster": 0.15,
        "lynx": 0.15,
        "wolf": 0.15,
        "arctic fox": 0.15,
        "terrapin": 0.15,
        "slow-worm": 0.15,
    })),
    ("gender", _f("Beast", ["Female", "Male", "Any"], control=True)),
    ("life_stage", _f("Beast", LIFE_STAGES, weights={
        # Dibbuns are a supporting cast, not half the Abbey.
        "Dibbun": 0.4, "young": 1.2, "full-grown": 2.0,
        "seasoned": 1.2, "elder": 0.6})),
    ("age_seasons", _f("Beast", AGE_SEASONS)),
    ("allegiance", _f("Beast", ALLEGIANCES)),
    ("homeland", _f("Beast", HOMELANDS)),

    # -- Species & Anatomy --------------------------------------------------
    ("pelt_color", _f("Species & Anatomy", _ALL_PELTS,
                      natural_pelt_colors=_NATURAL_PELTS)),
    ("pelt_pattern", _f("Species & Anatomy", PELT_PATTERNS, optional=True)),
    ("pelt_condition", _f("Species & Anatomy", PELT_CONDITIONS)),
    ("markings", _f("Species & Anatomy", MARKINGS, optional=True)),
    ("pelt_color_scope", _f("Species & Anatomy",
                            ["Natural only", "Full spectrum"], control=True)),
    ("tail", _f("Species & Anatomy", TAILS, optional=True)),
    ("ears", _f("Species & Anatomy", EARS)),
    ("paws_claws", _f("Species & Anatomy", PAWS_CLAWS)),

    # -- Bearing ------------------------------------------------------------
    ("build", _f("Bearing", BUILDS)),
    ("stature", _f("Bearing", STATURES)),
    ("condition", _f("Bearing", CONDITIONS)),
    ("posture", _f("Bearing", POSTURES)),
    # Deferred: both gate on regexes over the finished garb text, exactly as the
    # human pack's tattoos/tattoo_placement did. No flank scar under ring-mail.
    ("battle_scars", _f("Bearing", BATTLE_SCARS, optional=True)),
    ("scar_placement", _f("Bearing", SCAR_PLACEMENTS, optional=True)),

    # -- Head & Features ----------------------------------------------------
    ("head_shape", _f("Head & Features", HEAD_SHAPES)),
    ("muzzle", _f("Head & Features", MUZZLES)),
    ("eye_color", _f("Head & Features", EYE_COLORS)),
    ("eye_shape", _f("Head & Features", EYE_SHAPES)),
    ("brow", _f("Head & Features", BROWS, optional=True)),
    # The one genuinely sexed feature, and the cleanest 1:1 with the human
    # pack's facial_hair: males run to heavier whiskers.
    ("whiskers", _f("Head & Features", WHISKERS, optional=True, male_weights={
        "thick bristling whiskers": 2.0, "long white whiskers": 1.5,
        "no whiskers to speak of": 0.5})),
    ("teeth", _f("Head & Features", TEETH)),
    ("jaw", _f("Head & Features", JAWS)),

    # -- Garb ---------------------------------------------------------------
    ("garb_style", _f("Garb", GARB_STYLES)),
    # Hidden and free-form: a canon beast's authored costume string.
    ("outfit_description", _f("Garb", ["auto"], optional=True)),
    ("garb_color", _f("Garb", GARB_COLORS)),
    ("garb_fabric", _f("Garb", GARB_FABRICS)),
    ("cloak", _f("Garb", CLOAKS, optional=True)),
    ("headgear", _f("Garb", HEADGEAR, optional=True)),
    ("pawwear", _f("Garb", PAWWEAR)),
    ("girdle", _f("Garb", GIRDLES, optional=True)),

    # -- Arms & Gear --------------------------------------------------------
    ("weapon", _f("Arms & Gear", WEAPONS)),
    ("sidearm", _f("Arms & Gear", SIDEARMS, optional=True)),
    ("armour", _f("Arms & Gear", ARMOUR, optional=True)),
    ("shield", _f("Arms & Gear", SHIELDS, optional=True)),
    ("carried_item", _f("Arms & Gear", CARRIED_ITEMS, optional=True)),
    # Hidden and free-form: a canon beast's signature prop, which overrides the
    # rolled carried_item. Martin's medallion, Cluny's war banner, Gonff's lute.
    ("prop", _f("Arms & Gear", ["auto"], optional=True)),

    # -- Adornment ----------------------------------------------------------
    ("medallion", _f("Adornment", MEDALLIONS, optional=True)),
    ("ear_rings", _f("Adornment", EAR_RINGS, optional=True)),
    ("arm_ring", _f("Adornment", ARM_RINGS, optional=True)),
    ("tail_ring", _f("Adornment", TAIL_RINGS, optional=True)),
    ("charm", _f("Adornment", CHARMS, optional=True)),
    ("piercings", _f("Adornment", PIERCINGS, optional=True)),

    # -- Manner -------------------------------------------------------------
    ("role", _f("Manner", ROLES)),
    ("dialect", _f("Manner", DIALECTS)),
    ("temperament", _f("Manner", TEMPERAMENTS)),
    ("expression", _f("Manner", EXPRESSIONS)),

    # -- Setting & Shot -----------------------------------------------------
    ("location", _f("Setting & Shot", LOCATION_OPTIONS)),
    ("lighting", _f("Setting & Shot",
                    [v for fam in LIGHTING_FAMILIES.values()
                     for v in fam["variants"]])),
    ("shot_type", _f("Setting & Shot", SHOT_TYPES)),
    ("composition", _f("Setting & Shot", COMPOSITIONS)),
    ("season", _f("Setting & Shot", SEASONS)),
    ("mood", _f("Setting & Shot", MOODS)),
    ("pose", _f("Setting & Shot", POSES)),
    ("location_setting", _f("Setting & Shot",
                            ["Any indoor/outdoor", "Indoor", "Outdoor",
                             "Plain backdrop"], control=True)),

    # -- Identity extras (1.0.1) --------------------------------------------
    # APPENDED, never inserted. ComfyUI stores widgets_values positionally, so
    # a field added mid-dict shifts every widget after it in every saved
    # workflow. FIELD_TO_GROUP still files these under the right UI section.
    ("surcoat", _f("Garb", SURCOATS, optional=True)),
    ("pawwraps", _f("Garb", PAWWRAPS, optional=True)),
    ("back_carried", _f("Arms & Gear", BACK_CARRIED, optional=True)),
    ("badge", _f("Adornment", BADGES, optional=True)),

    # -- Output layout (1.1.0) ----------------------------------------------
    # APPENDED, like everything since 1.0.0: ComfyUI stores widgets_values
    # positionally. It is a control, so it would read better at the top of the
    # node beside the other seven -- but moving it there would shift every
    # widget after it in every saved workflow, which is exactly the breakage
    # the 1.0.0 reset was allowed to cause once and not again.
    ("render_layout", _f("Setting & Shot", RENDER_LAYOUTS, control=True)),

    # -- Era (1.9.0) ----------------------------------------------------------
    # APPENDED. A control: it narrows the pools the fields above draw from and
    # is never described itself. See data/eras.py.
    ("era", _f("Setting & Shot", ERA_OPTIONS, control=True)),
]

FIELD_DEFINITIONS: "OrderedDict[str, dict]" = OrderedDict(_FIELDS)


# ---------------------------------------------------------------------------
# Tooltips
# ---------------------------------------------------------------------------

#: One line per visible field, shown on the widget. The engine appends a generic
#: "Random rolls it / a value locks it" line, so these say what the axis *is*,
#: not how the widget works. ``validate_data.py`` requires an entry for every
#: visible field and rejects an entry for a field that does not exist.
FIELD_HELP: dict[str, str] = {
    "species": "Which beast. Drives anatomy, the sex-and-species noun "
               "(mousemaid, molewife, Badger Lord), the weapons that are "
               "plausible, the dialect, and the default size.",
    "life_stage": "Dibbun (Abbey infant) through elder. Gates the season count "
                  "and keeps a weapon out of an infant's paws.",
    "age_seasons": "Age in seasons, four to the year, the way Redwall counts it.",
    "allegiance": "Who this beast belongs to. Abbey, Patrol, Guosim, holt, "
                  "horde, crew -- or masterless. Gates the Abbey offices.",
    "homeland": "Where they are from, which is often not where they are.",
    "pelt_color": "Fur, feather or scale colour. Natural only keeps to born "
                  "colours; Full spectrum also allows dye and warpaint.",
    "pelt_pattern": "Banding, brindling, a blaze, a dark mask.",
    "pelt_condition": "Kept, glossy, matted, salt-stiff, weather-beaten.",
    "markings": "A distinguishing mark: a notched ear, a healed wound, clan "
                "tattoos, a brand.",
    "tail": "Redwall tails are characterful -- a rudder, a brush, a whip, a stub.",
    "ears": "Upright, lop, tufted, torn.",
    "paws_claws": "Deft, digging, webbed, hooked.",
    "build": "Frame and bulk.",
    "stature": "Height relative to other beasts of the kind.",
    "condition": "Soft from Abbey living through battle-hardened.",
    "posture": "How they carry themselves.",
    "battle_scars": "Old wounds. Drawn after the garb, so a scar under "
                    "ring-mail is not described.",
    "scar_placement": "Where the scarring shows. Cascades off battle_scars.",
    "head_shape": "The skull under the fur.",
    "muzzle": "Snout length and shape.",
    "eye_color": "Eye colour.",
    "eye_shape": "Eye set and shape.",
    "brow": "Brow markings or heaviness.",
    "whiskers": "Whisker length and condition. Males run heavier.",
    "teeth": "Even, chipped, broken, fanged. Vermin are all about the teeth.",
    "jaw": "Jaw line and set.",
    "garb_style": "What kind of dress: Abbey habit, Long Patrol tunic, Guosim "
                  "kilt, corsair plunder, vermin rags.",
    "garb_color": "Dye colour of the garb.",
    "garb_fabric": "Homespun, linen, sailcloth, oiled hide, ring-mail.",
    "cloak": "Cloak, mantle or plaid over the top.",
    "headgear": "Hood, cap, helm or nothing.",
    "pawwear": "Footwear. Random always gives bare paws, because shoes render badly on paws; pick a value here to put one on.",
    "girdle": "Belt, rope girdle, sash or bandolier.",
    "weapon": "Main weapon. Constrained by species -- a mouse cannot swing a "
              "badger's battleaxe, and moles fight with their claws.",
    "sidearm": "A second, smaller weapon.",
    "armour": "Jerkin, mail, breastplate or none.",
    "shield": "Buckler, round shield or none.",
    "carried_item": "What is in paw: a lantern, a flagon of October Ale, a "
                    "coil of rope, a candied chestnut.",
    "medallion": "Medallion or pendant at the neck.",
    "ear_rings": "Ear-rings. Brass rings are vermin signature.",
    "arm_ring": "Armlet, bracer or wrist wire.",
    "tail_ring": "A ring or braid on the tail.",
    "charm": "A herb bundle, a luck-cord, a seer's rattle, a skull fetish.",
    "piercings": "Piercings beyond the ears.",
    "role": "Office or trade: Abbot, Foremole, Skipper, Badger Lord, warlord, "
            "slavemaster. Vermin cannot hold an Abbey post.",
    "dialect": "Speech register. Molespeech, hare regimental, Guosim bluster, "
               "searat cant. Set by species where canon fixes it.",
    "temperament": "The beast's nature, as distinct from its expression now.",
    "expression": "The face in this moment.",
    "location": "Where the scene is set, across the Abbey, Mossflower, "
                "Salamandastron, the shore, the ruins and the wild country.",
    "lighting": "Light on the scene. Firelight, rushlight and forge-glare "
                "replace the modern fixtures.",
    "shot_type": "Camera framing and angle.",
    "composition": "How the subject sits in the frame.",
    "season": "Season of the year.",
    "mood": "Overall mood of the image.",
    "surcoat": "The layer worn over the garb: an apron, a tabard, a shawl.",
    "pawwraps": "Forearm and paw bindings, as distinct from footwear.",
    "back_carried": "What rides on the back: a quiver, a pack, a slung shield, "
                    "a banner.",
    "badge": "A clan or office token, worn where it can be seen.",
    "pose": "What the beast is doing. Gated on whether the paws are free and "
            "whether the location supplies what the pose needs.",
}


# ---------------------------------------------------------------------------
# Family-weighted fields
# ---------------------------------------------------------------------------

#: Two-tier picking: a family is chosen by weight, then a variant uniformly
#: inside it. Without this the Abbey's forty rooms swamp Salamandastron's
#: thirteen and every third beast stands in a kitchen. The family split, not the
#: raw value count, is what sets the odds.
FIELD_FAMILIES: "OrderedDict[str, OrderedDict[str, dict]]" = OrderedDict([
    ("pose", POSE_FAMILIES),
    ("lighting", LIGHTING_FAMILIES),
    ("location", LOCATION_FAMILIES),
])


# ---------------------------------------------------------------------------
# Garb composition
# ---------------------------------------------------------------------------

#: The garment corpus, under the name the engine has always used for it.
OUTFIT_DESCRIPTIONS: dict[str, dict[str, list[str]]] = {
    style: {bucket: list(values) for bucket, values in buckets.items()}
    for style, buckets in GARB_DESCRIPTIONS.items()
}

#: ``garb_color`` -> adjective form prefixed to a garment phrase.
PALETTE_ADJECTIVES: dict[str, str] = dict(GARB_COLOR_ADJECTIVES)

#: ``garb_fabric`` -> tail appended after a garment phrase.
PATTERN_TAILS: dict[str, str] = dict(GARB_FABRIC_TAILS)


# ---------------------------------------------------------------------------
# Pose gates
# ---------------------------------------------------------------------------

#: Poses needing free paws, a weapon in paw, or a fixture the location supplies.
#: ``FACE_DEPENDENT_POSES`` is the mask gate: a beast in a full war-mask cannot
#: be described laughing with its head thrown back.
HAND_OCCUPIED_POSES: frozenset[str] = HAND_OCCUPIED_POSES
WEAPON_DEPENDENT_POSES: frozenset[str] = WEAPON_DEPENDENT_POSES
FURNITURE_DEPENDENT_POSES: frozenset[str] = FURNITURE_DEPENDENT_POSES
FACE_DEPENDENT_POSES: frozenset[str] = FACE_DEPENDENT_POSES


# ---------------------------------------------------------------------------
# Location x lighting coherence
# ---------------------------------------------------------------------------

#: Light that needs open sky. Never inside the Abbey cellars.
OUTDOOR_ONLY_LIGHTING: frozenset[str] = frozenset({
    "golden hour sunlight", "late afternoon warm sunlight",
    "harsh overhead midday sun", "overcast diffused daylight",
    "hazy overcast winter light", "sun rays through broken cloud cover",
    "dappled sunlight through forest canopy", "snow-reflected daylight",
    "soft overcast golden light", "blue hour twilight",
    "pre-dawn darkness with ambient glow", "rim lighting from a setting sun",
    "moonlight with cool blue tones", "dramatic stormy sky light",
    "fog-diffused half-light",
})

OUTDOOR_ONLY_LIGHTING |= {
    light for era in ERAS.values() for light in era.get("outdoor_only_lighting", ())}

#: Light that needs a roof and a fixture.
INDOOR_ONLY_LIGHTING: frozenset[str] = frozenset({
    "light through a narrow window slit", "light through stained glass casting colours",
    "soft window light from the side", "backlit against a bright doorway",
    "rushlight glow", "a single candle held close", "warm candlelight",
})

INDOOR_ONLY_LIGHTING |= {
    light for era in ERAS.values() for light in era.get("indoor_only_lighting", ())}

#: Locations with a hearth or a fire to justify firelight.
HEARTH_LOCATIONS: frozenset[str] = frozenset({
    "Cavern Hole, warm with firelight", "the Abbey kitchens amid steam and copper",
    "the forge deep inside Salamandastron", "the Abbey bakehouse at first light",
    "a warlord's tent hung with trophies", "a cave mouth stinking of smoke",
    "a horde's cookfire ringed with stolen pots", "a bonfire on the sand at night",
    "the mess hall at Salamandastron", "a charcoal burner's clearing",
    "a woodcutter's abandoned hut", "the Abbey infirmary with its rows of herb jars",
})

#: Only the Abbey has glass worth the name.
STAINED_GLASS_LOCATIONS: frozenset[str] = frozenset({
    "the Great Hall of Redwall Abbey", "the Abbey library",
    "the tapestry alcove before Martin's likeness",
    "the ruined nave of St. Ninian's church",
})

#: Only the forge glares.
FORGE_LOCATIONS: frozenset[str] = frozenset({
    "the forge deep inside Salamandastron", "the armoury, racked with spears",
})

#: ``lighting`` value -> the locations that can supply it. A fixture light not
#: listed here is unconstrained. Expressed as an allow-list so a location added
#: later fails safe (excluded) rather than silently acquiring a forge.
FIXTURE_LIGHTING: "OrderedDict[str, frozenset[str]]" = OrderedDict([
    ("flickering firelight from a hearth", HEARTH_LOCATIONS),
    ("fire and flame warm flicker", HEARTH_LOCATIONS),
    ("the red glare of a forge", FORGE_LOCATIONS),
    ("light through stained glass casting colours", STAINED_GLASS_LOCATIONS),
])

#: Light a plain backdrop is allowed to have. A limewashed wall has no forge and
#: no woodland canopy; it has studio-neutral light and nothing else.
VOID_ALLOWED_LIGHTING: frozenset[str] = frozenset({
    "high key bright even lighting", "low key moody single light source",
    "dramatic chiaroscuro side lighting", "soft window light from the side",
    "harsh angled light casting long hard shadows", "warm candlelight",
    "warm lantern light", "diffused skylight from above",
})


# ---------------------------------------------------------------------------
# Garment-corpus guards
# ---------------------------------------------------------------------------

#: Items owned by a field other than ``garb_style``. Doing double duty: the
#: engine drops a composed clause when the garment phrase already names the
#: thing, and ``validate_data.py`` uses the same patterns to keep the shipped
#: corpus from ever containing one. One pattern, both jobs, no drift.
WORN_ITEM_RES: "OrderedDict[str, re.Pattern[str]]" = OrderedDict([
    ("cloak", re.compile(
        r"\b(?:cloaks?|capes?|mantles?|plaid)\b", re.IGNORECASE)),
    ("headgear", re.compile(
        # "hooded" is matched deliberately: a hooded cloak already puts a hood
        # on the head, so the headgear field must not add a second one.
        r"\b(?:hoods?|hooded|caps?|hats?|helms?|helmets?|cowls?)\b",
        re.IGNORECASE)),
    ("girdle", re.compile(
        r"\b(?:belts?|girdles?|sashes|sash|bandoliers?)\b", re.IGNORECASE)),
    ("armour", re.compile(
        r"\b(?:ring-mail|mail|breastplates?|armour|armor|gambesons?|corselets?)\b",
        re.IGNORECASE)),
    ("medallion", re.compile(
        r"\b(?:medallions?|pendants?|lockets?|amulets?|necklaces?)\b",
        re.IGNORECASE)),
    ("ear_rings", re.compile(
        r"\bear-rings?\b|\bearrings?\b", re.IGNORECASE)),
    ("arm_ring", re.compile(
        r"\b(?:arm-rings?|armlets?|bracers?)\b", re.IGNORECASE)),
])

#: Footwear vocabulary. ``pawwear`` owns this axis, so a garment phrase must not
#: name a shoe. Deliberately plural-only for the ambiguous stems, exactly as the
#: human pack was: the singular forms collide with real garment vocabulary.
SHOE_RE = re.compile(
    r"\b(?:boots|sandals|pawwraps|slippers|clogs|bare paws|barefoot|"
    r"shoes|footwraps)\b",
    re.IGNORECASE,
)

#: Colour words that mean a garment phrase already states its own palette.
#: Broad on purpose: a false positive costs one clause, a false negative ships a
#: contradiction between the prose and the ``garb_color`` field.
COLOUR_WORD_RE = re.compile(
    r"\b(?:black|white|cream|ivory|blue|red|green|brown|tan|olive|grey|gray|"
    r"charcoal|silver|gold|golden|russet|ochre|plum|mustard|scarlet|crimson|"
    r"tawny|ginger|umber|fawn|undyed|woad|rust)\b",
    re.IGNORECASE,
)

#: Fabric words that mean a garment phrase already states its own.
PATTERN_WORD_RE = re.compile(
    r"\b(?:homespun|linen|wool(?:len)?|quilted|sailcloth|hide|leather|"
    r"embroidered|fur-trimmed|silk|brocade|velvet|damask)\b",
    re.IGNORECASE,
)

#: Leading article stripped before the colour adjective is prefixed. The shipped
#: corpus carries none; this exists for user-supplied strings.
LEADING_ARTICLE_RE = re.compile(r"^(?:a|an|the)\s+", re.IGNORECASE)


# ---------------------------------------------------------------------------
# Eras
# ---------------------------------------------------------------------------

def _era_added(era: dict) -> "dict[str, tuple[str, ...]]":
    """Every value ``era`` adds, per field, folding in its structured parts."""
    added = {field: tuple(values) for field, values in era["pools"].items()}
    added["garb_style"] = tuple(era["garb"])
    added["location"] = tuple(
        v for fam in era.get("location_families", {}).values() for v in fam["variants"])
    added["lighting"] = tuple(
        v for fam in era.get("lighting_families", {}).values() for v in fam["variants"])
    return added


#: ``{field: values owned by some era}``. Under the default era the engine
#: removes these from a pool before drawing, which leaves the pool exactly as
#: it was before eras existed.
ERA_ONLY_VALUES: dict[str, frozenset[str]] = {}
#: ``{era: {field: every non-absent value that era allows}}``. A field missing
#: from an era's map is not era-sensitive there and keeps its whole pool.
ERA_POOLS: dict[str, dict[str, frozenset[str]]] = {}
for _era_name, _era in ERAS.items():
    _allowed: dict[str, set[str]] = {}
    for _field, _values in _era_added(_era).items():
        ERA_ONLY_VALUES[_field] = ERA_ONLY_VALUES.get(_field, frozenset()) | set(_values)
        _allowed[_field] = set(_values)
    for _field, _values in _era.get("shared", {}).items():
        _allowed.setdefault(_field, set()).update(_values)
    for _field, _families in _era.get("shared_families", {}).items():
        for _family in _families:
            _allowed.setdefault(_field, set()).update(
                FIELD_FAMILIES[_field][_family]["variants"])
    # A plain backdrop belongs to no period.
    _allowed.setdefault("location", set()).update(STUDIO_BACKDROPS)
    ERA_POOLS[_era_name] = {f: frozenset(v) for f, v in _allowed.items()}

#: ``{era: {field: older values that era never rolls}}``, for fields the era
#: does not own. A misspelt value would ban nothing, so each is checked.
ERA_BANNED: dict[str, dict[str, frozenset[str]]] = {}
for _era_name, _era in ERAS.items():
    for _field, _values in _era.get("banned", {}).items():
        _pool = set(FIELD_DEFINITIONS[_field]["female_options"]) | set(
            FIELD_DEFINITIONS[_field]["male_options"])
        _unknown = set(_values) - _pool
        if _unknown:
            raise ValueError(f"era {_era_name!r} bans unknown {_field} values: {sorted(_unknown)}")
        ERA_BANNED.setdefault(_era_name, {})[_field] = frozenset(_values)
#: ``{era: {field: absence chance}}``, overriding the engine's own per field.
ERA_ABSENCE: dict[str, dict[str, float]] = {
    name: dict(era.get("absence", {})) for name, era in ERAS.items()}

#: ``{era: prose clause}`` for the garb sentence.
ERA_NOTES: dict[str, str] = {name: era["note"] for name, era in ERAS.items()}


__all__ = [
    "ERA_DEFAULT", "ERA_OPTIONS", "ERA_RANDOM", "ERA_ONLY_VALUES", "ERA_POOLS",
    "ERA_NOTES", "ERA_BANNED", "ERA_ABSENCE",
    "FIELD_DEFINITIONS", "FIELD_HELP", "FIELD_FAMILIES", "OUTFIT_DESCRIPTIONS",
    "PALETTE_ADJECTIVES", "PATTERN_TAILS", "POSE_FAMILIES", "LIGHTING_FAMILIES",
    "LOCATION_FAMILIES", "OUTDOOR_LOCATIONS", "INDOOR_LOCATIONS",
    "STUDIO_BACKDROPS", "SEASONS_BY_LIFE_STAGE",
    "HAND_OCCUPIED_POSES", "WEAPON_DEPENDENT_POSES", "FURNITURE_DEPENDENT_POSES",
    "FACE_DEPENDENT_POSES", "POSES",
    "OUTDOOR_ONLY_LIGHTING", "INDOOR_ONLY_LIGHTING", "HEARTH_LOCATIONS",
    "STAINED_GLASS_LOCATIONS", "FORGE_LOCATIONS", "FIXTURE_LIGHTING",
    "VOID_ALLOWED_LIGHTING",
    "WORN_ITEM_RES", "SHOE_RE", "COLOUR_WORD_RE", "PATTERN_WORD_RE",
    "LEADING_ARTICLE_RE",
]

# Merge optional user-supplied options (./user_options.json in the pack root).
# Kept last so it can extend any pool above; fails closed if absent/malformed.
# OUTFIT_DESCRIPTIONS is passed so the "outfits" section can register new garb
# styles together with their garment text.
from .user_options import apply_user_options  # noqa: E402

apply_user_options(FIELD_DEFINITIONS, OUTFIT_DESCRIPTIONS)
