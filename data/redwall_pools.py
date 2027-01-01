"""Redwall option pools — the domain half of the pivot.

Authored in Phase 3 and deliberately **unwired**: nothing imports this module
until the Phase 4 schema reset folds these lists into ``FIELD_DEFINITIONS``.
Keeping it separate means the pools can be written, reviewed and shape-tested
while the human generator still ships and its whole test suite still passes.
See ``docs/redwall-pivot.md``.

Everything here is a flat list of prose-ready strings, because that is what the
engine's option pools are: a value is dropped verbatim into a sentence. Two
conventions the engine relies on, carried over from ``data/fields.py``:

* **No leading article.** The prose layer computes "a"/"an" from the value
  (``_a``/``_an`` in ``nodes/identity_forge.py``), so a baked-in article either
  doubles up or disagrees.
* **No trailing punctuation, plain ASCII.** ``tests/validate_data.py`` enforces
  both on the garment corpus and will enforce them here after Phase 4.

Where a pool feeds a *family-weighted* field (``FIELD_FAMILIES``), it is written
as an ``OrderedDict`` of families rather than a flat list. The engine picks a
family first and then a variant inside it, so the family split — not the raw
value count — is what controls how often a value shows up. Splitting one family
into two therefore changes the odds for everything, which is why the groupings
below are by *kind of place* or *kind of thing* rather than by size.
"""
from __future__ import annotations

from collections import OrderedDict

from .eras import era_additions, era_pool_values

# ---------------------------------------------------------------------------
# Species-adjacent vocabulary
# ---------------------------------------------------------------------------

#: The seven creature classes, replacing the human pack's Mammals/Birds/Aliens
#: cut. ``tests/validate_data.py`` requires >= 3 entries per class, so these are
#: sized to the roster in ``data/species.py``, not to taxonomy.
CREATURE_CLASSES: tuple[str, ...] = (
    "Woodlanders",
    "Riverbeasts",
    "Warriors of the Mountain",
    "Birds",
    "Vermin",
    "Coldbloods",
    "Legends & Monsters",
)

#: Which side of the Redwall moral line a species sits on by default. A named
#: canon entry may override it (Veil Sixclaw, Blaggut, Romsca), which is exactly
#: why this is a per-species default and not a hard rule.
SIDES: tuple[str, ...] = ("goodbeast", "vermin", "wild")

#: Relative size tiers. Redwall scale is real and load-bearing — a badger beside
#: a Dibbun is the whole visual joke of half the books — so these map onto the
#: engine's existing ``size_scale`` machinery rather than being decorative.
SCALE_TIERS: tuple[str, ...] = ("tiny", "small", "middling", "large", "towering")

# ---------------------------------------------------------------------------
# Beast group
# ---------------------------------------------------------------------------

#: Redwall counts age in seasons, four to the year. The pool skews young-to-
#: middling because that is where the books live; "of ninety seasons" is an
#: elder, not a curiosity.
AGE_SEASONS: tuple[str, ...] = (
    "two", "three", "four", "six", "eight", "ten", "twelve", "fourteen",
    "sixteen", "eighteen", "twenty", "twenty-four", "twenty-eight", "thirty",
    "thirty-four", "forty", "forty-six", "fifty", "sixty", "seventy", "ninety",
)

LIFE_STAGES: tuple[str, ...] = (
    "Dibbun", "young", "full-grown", "seasoned", "elder",
)

#: Which life stages a season count is coherent with. The engine gates one on
#: the other so a "Dibbun of seventy seasons" cannot roll.
SEASONS_BY_LIFE_STAGE: dict[str, tuple[str, ...]] = {
    "Dibbun": ("two", "three", "four", "six"),
    "young": ("eight", "ten", "twelve", "fourteen", "sixteen"),
    "full-grown": ("eighteen", "twenty", "twenty-four", "twenty-eight", "thirty"),
    "seasoned": ("thirty-four", "forty", "forty-six", "fifty"),
    "elder": ("sixty", "seventy", "ninety"),
}

ALLEGIANCES: tuple[str, ...] = (
    "Redwall Abbey",
    "Mossflower woodlander",
    "the Long Patrol",
    "Salamandastron",
    "the Guosim shrews",
    "an otter holt",
    "the Sparra tribe",
    "a squirrel treetop clan",
    "a mole crew",
    "a searat crew",
    "a corsair ship",
    "a vermin horde",
    "a Juska tribe",
    "a Northlands warband",
    "masterless",
)

HOMELANDS: tuple[str, ...] = (
    "Mossflower Wood",
    "Redwall Abbey",
    "the Northlands",
    "the Western Plains",
    "Salamandastron",
    "the eastern shore",
    "the Great Inland Lake",
    "Southsward",
    "the Green Isle",
    "Loamhedge",
    "the River Moss",
    "the far seas",
)

#: Speech register. Rendered as its own short sentence rather than folded into a
#: feature list: a t2i model ignores it, but the JSON output feeds LLM chains
#: where a mole who does not speak molespeech is immediately wrong.
DIALECTS: tuple[str, ...] = (
    "plain Abbey speech",
    "broad molespeech",
    "hare regimental speech",
    "Guosim shrew bluster",
    "Sparra clipped speech",
    "otter riverbank drawl",
    "searat cant",
    "a Northlands growl",
    "coarse vermin snarl",
    "old formal Abbey diction",
)

ROLES: tuple[str, ...] = (
    # Abbey offices
    "Abbot", "Abbess", "Abbey Champion", "Recorder", "Friar", "Cellarhog",
    "Infirmary Keeper", "Gatekeeper", "Bellringer", "Abbey Dibbun",
    # Woodland and clan
    "Foremole", "Skipper of Otters", "Guosim Log-a-Log", "treetop scout",
    "hedgehog wanderer", "travelling bard",
    # Mountain and Patrol
    "Badger Lord", "Badger Mother", "Long Patrol Colonel", "Long Patrol runner",
    "galloper", "mountain forge-smith",
    # Vermin
    "vermin warlord", "horde captain", "searat corsair", "slavemaster",
    "vermin seer", "tracker", "assassin",
    # Unaligned
    "wanderer", "healer", "cook", "farmer", "fisher", "warrior",
)

TEMPERAMENTS: tuple[str, ...] = (
    "steady and kind", "quick-tempered", "sly", "brave to a fault", "cautious",
    "cheerful", "gruff but warm", "solemn", "greedy", "cruel", "wary",
    "boisterous", "gentle", "cunning", "loyal", "reckless", "patient",
    "vain", "melancholy", "iron-willed",
)

# ---------------------------------------------------------------------------
# Species & Anatomy group
# ---------------------------------------------------------------------------

#: Pelt colours. The engine's existing "material noun" escape hatch matches a
#: value ending in skin/fur/scales/hide, so anything here that is a bare colour
#: gets " fur" supplied by the prose layer and anything ending in a material
#: noun is left alone. Both forms are deliberately present.
PELT_COLORS: tuple[str, ...] = (
    "warm brown", "dark brown", "russet brown", "chestnut", "sandy fawn",
    "golden brown", "dusty grey", "slate grey", "smoke grey", "iron grey",
    "silver grey", "coal black", "sooty black", "snow white", "cream",
    "pale gold", "foxy red", "rust red", "ginger", "tawny", "umber",
    "grizzled grey-and-brown", "salt-and-pepper", "black-and-white",
    "filthy grey-brown", "sea-bleached tan", "moss-stained brown",
    # -- 1.0.2: plumage colours the bird species needed ------------------
    "kingfisher blue", "bottle green", "bronze-sheened black",
)

#: Colours that are *not* natural pelt. The Natural-only scope filters these
#: out; Full spectrum lets them through. Marlfox dye, Doomwyte paint, a
#: Juska tribe's markings.
UNNATURAL_PELT_COLORS: tuple[str, ...] = (
    "dyed woad blue", "dyed blood red", "chalk white", "ochre-daubed",
    "soot-blackened", "tattooed green", "ash grey and dyed", "verdigris green",
)

PELT_PATTERNS: tuple[str, ...] = (
    "no pattern", "banded", "brindled", "piebald", "dark-tipped",
    "pale-bellied", "streaked along the flanks", "mottled", "frost-tipped",
    "white-blazed at the chest", "dark-stockinged on all four paws",
    "dark-masked across the eyes", "ticked with silver",
    "roan-flecked", "barred along the back", "pale-ringed at the throat",
    "dappled", "grizzled at the shoulders", "dark-saddled across the back",
    "one white forepaw", "faintly striped", "sun-bleached along the spine",
)

PELT_CONDITIONS: tuple[str, ...] = (
    "sleek and well-kept", "glossy", "thick and winter-heavy", "roughened",
    "weather-beaten", "matted", "scruffy", "battle-worn", "sea-salted",
    "dust-dulled", "silky", "patchy with age",
    "rain-plastered", "singed along one side", "close-cropped", "wind-ruffled",
    "oiled and gleaming", "smoke-stained", "burr-tangled", "freshly groomed",
)

MARKINGS: tuple[str, ...] = (
    # Ear damage lives in EARS, not here: carrying "a notched ear" in both pools
    # let one beast roll it twice and be described as notch-eared in two
    # different sentences.
    "no markings", "an old scar across the muzzle",
    "a white streak where a wound healed", "a missing eye",
    "burn scarring along one flank", "clan tattoos on the forearms",
    "a brand on the shoulder", "warpaint daubed across the face",
    "a chipped claw", "a crooked, badly-set foreleg",
    "a bald patch where fur never regrew", "ink-blue tribal whorls on the arms",
    "a slave brand burned into the shoulder", "a torn and mended lip",
    "one forepaw missing two claws", "a pale birthmark across the brow",
    "soot rubbed into the fur in bands", "a knotted rope-scar at the throat",
    "an eye clouded milky white", "a stump where a tail-tip was taken",
    "dye-stained paws", "a row of small clan nicks along one arm",
)

TAILS: tuple[str, ...] = (
    "a long thin tail", "a thick rudder tail", "a great bushy brush",
    "a short stub of a tail", "a whip-thin tail", "a curled tail",
    "a scarred and half-docked tail", "a heavy scaled tail",
    "a plumed tail carried high", "no tail to speak of",
    "a ragged, half-chewed brush", "a tail kinked by an old break",
    "a sleek tapering tail", "a tail thick with winter fur",
    "a tail bound in cord against the cold", "a stub bandaged at the tip",
)

EARS: tuple[str, ...] = (
    "small round ears", "tall upright ears", "long lop ears", "tufted ears",
    "a notched ear", "ragged torn ears", "close-set folded ears",
    "wide dish ears that turn to every sound",
    "one ear permanently cocked", "ears pierced along their whole rim",
    "short rounded ears set low", "a shredded ear-tip", "silver-frosted ear tufts",
    "ears laid flat and wary", "one ear half bitten away",
)

PAWS_CLAWS: tuple[str, ...] = (
    "neat deft paws", "broad digging claws", "webbed paws", "calloused paws",
    "long hooked claws", "small nimble paws", "heavy blunt-clawed paws",
    "scarred and thickened paws",
    "ink-stained paws", "paws hardened by rope and oar",
    "soot-blackened paws", "delicate long-fingered paws",
    "paws bound in strips of linen", "cracked and weather-split paws",
)

# ---------------------------------------------------------------------------
# Bearing group
# ---------------------------------------------------------------------------

BUILDS: tuple[str, ...] = (
    "slight", "wiry", "lean", "river-lean", "rangy", "sturdy", "solid",
    "thickset", "broad", "heavy-shouldered", "barrel-chested",
    "round and comfortable", "gaunt", "stooped", "powerfully built",
    "whip-thin", "compact and dense", "long-backed", "hollow-chested",
    "deep-chested", "spare and knotted", "softening at the middle",
)

STATURES: tuple[str, ...] = (
    "very small", "small", "short", "middling", "of middling height",
    "tall", "long-limbed", "towering",
)

CONDITIONS: tuple[str, ...] = (
    "soft from Abbey living", "well-fed", "fit", "hard-muscled",
    "road-worn", "half-starved", "battle-hardened", "stiff with age",
    "rope-callused", "sea-hardened", "convalescent and thin",
    "forge-toughened", "winter-lean", "grown heavy and slow",
)

POSTURES: tuple[str, ...] = (
    "upright and easy", "stiffly formal", "hunched", "loose and rolling",
    "coiled and ready", "leaning on a staff", "square-shouldered",
    "slouching", "wary and half-turned",
    "head cocked and listening", "weight back on the heels",
    "shoulders rolled forward", "parade-straight", "restless, never still",
)

BATTLE_SCARS: tuple[str, ...] = (
    "no battle scars", "a single old sword scar", "a web of thin blade scars",
    "deep claw-rakes", "a puckered arrow wound", "burn scarring",
    "a broken and reset limb", "rope scars from the slave benches",
    "a spear-wound puckered white", "a long healed slash",
    "a crosshatch of whip marks", "a crushed and mended shoulder",
    "an old bite-scar ringed with tooth marks", "powder-burn speckling",
    "a wound still bound in stained linen", "a scar where fur grows in backwards",
)

SCAR_PLACEMENTS: tuple[str, ...] = (
    "across the muzzle", "along one flank", "over the shoulder",
    "across the chest", "down a forearm", "around the throat",
    "across the back",
    "over one eye", "down the length of the tail", "across both paws",
    "behind one ear", "along the jaw",
)

# ---------------------------------------------------------------------------
# Head & Features group
# ---------------------------------------------------------------------------

MUZZLES: tuple[str, ...] = (
    "a short blunt muzzle", "a fine tapering muzzle", "a long narrow muzzle",
    "a broad heavy muzzle", "a sharp pointed snout", "a wide flat snout",
    "a scarred and crooked muzzle", "a greying muzzle",
    "a soot-blackened muzzle", "a muzzle white with age",
    "a short upturned snout", "a heavy jowled muzzle",
    "a muzzle seamed by an old blade", "a delicate pink-tipped snout",
    "a broken and badly-set muzzle", "a wet questing snout",
)

EYE_COLORS: tuple[str, ...] = (
    "bright black", "dark brown", "hazel", "amber", "gold", "green",
    "pale green", "grey", "ice blue", "deep blue", "yellow", "red",
    "one milky blind", "mismatched",
    "copper", "russet", "pale amber", "storm grey", "near-black",
    "flecked green-and-gold", "washed-out blue", "orange",
)

EYE_SHAPES: tuple[str, ...] = (
    "round and bright", "small and shrewd", "narrow", "wide and dark",
    "deep-set", "hooded", "slitted", "bulging",
    "heavy-lidded", "wide-spaced", "close-set", "sharp and quick",
    "half-closed and lazy", "ringed in pale fur",
)

BROWS: tuple[str, ...] = (
    "no marked brow", "heavy brows", "a scarred brow", "pale brow tufts",
    "dark brow markings", "a permanently furrowed brow",
    "a single white brow-streak", "thick bristling brows",
    "one brow split by an old cut", "brows drawn low and level",
    "fine arched brow markings", "a brow tufted like an owl's",
    "sun-bleached brow fur", "brows knotted in a permanent scowl",
)

WHISKERS: tuple[str, ...] = (
    "no whiskers to speak of", "long white whiskers", "short stiff whiskers",
    "drooping grey whiskers", "singed whiskers", "sparse whiskers",
    "a fine spray of silver whiskers", "thick bristling whiskers",
    "whiskers curled at the ends", "one side of the whiskers burned short",
    "whiskers stained yellow", "immensely long trailing whiskers",
    "neat clipped whiskers", "whiskers gone stiff and brittle",
    "whiskers beaded with river water", "a single crooked whisker",
)

TEETH: tuple[str, ...] = (
    "even teeth", "prominent front teeth", "a chipped tooth",
    "broken yellow teeth", "long stained fangs", "needle-sharp teeth",
    "worn-down old teeth", "a gap-toothed grin",
    "one gold-capped tooth", "small neat white teeth",
    "a snaggled overbite", "teeth filed to points",
    "a missing eyetooth", "tusks worn smooth with age",
    "teeth crusted and neglected", "a single long yellowed incisor",
)

HEAD_SHAPES: tuple[str, ...] = (
    "a small rounded head", "a narrow wedge of a head", "a broad blunt head",
    "a heavy square head", "a fine-boned head", "a flat wide head",
    "a domed forehead over a narrow face", "a long tapering skull",
    "a blocky scarred head", "a delicate pointed head",
    "a heavy-browed head", "a neat symmetrical head",
    "a lopsided head, healed crooked", "a broad-cheeked head",
)

JAWS: tuple[str, ...] = (
    "a delicate jaw", "a firm jaw", "a heavy jaw", "a jutting underbite",
    "a slack jaw", "a scarred jaw",
    "a lantern jaw", "a jaw wired crooked by an old break",
    "a narrow receding jaw", "a broad powerful jaw",
    "a jaw held permanently clenched", "a soft rounded jaw",
)

# ---------------------------------------------------------------------------
# Garb group
# ---------------------------------------------------------------------------

#: Garb styles replace the human pack's 14 contemporary ``outfit_style`` values.
#: Each one must have a matching bucket in :data:`GARB_DESCRIPTIONS` — the
#: validator asserts the two agree in both directions.
GARB_STYLES: tuple[str, ...] = (
    # -- Abbey ---------------------------------------------------------------
    "Abbey habit",
    "Abbey working dress",
    "Recorder's robe",
    "infirmary dress",
    "cellarer's leathers",
    "Friar's kitchen dress",
    "festival best",
    # -- Mossflower ----------------------------------------------------------
    "woodlander homespun",
    "mole tunnelling smock",
    "herbalist's gathering gear",
    "hunting leathers",
    "wanderer's patchwork",
    "travelling gear",
    "bardic motley",
    # -- Water ---------------------------------------------------------------
    "Guosim kilt",
    "Guosim river rig",
    "otter holt rig",
    "Rhulain sea dress",
    # -- Mountain ------------------------------------------------------------
    "Long Patrol tunic",
    "Long Patrol field kit",
    "Long Patrol mess dress",
    "mountain war dress",
    "Salamandastron forge gear",
    # -- Vermin --------------------------------------------------------------
    "vermin rags",
    "horde war gear",
    "corsair plunder",
    "Juska tribal dress",
    "plundered finery",
    "Northlands furs",
    "slave rags",
    # -- 1.7.0 additions. Appended, not slotted into their sections above: the
    # -- order is the dropdown order, and old entries keep their place.
    "Abbey gatekeeper's coat",
    "beekeeper's smock",
    "orchard harvest dress",
    "miller's whites",
    "squirrel treetop gear",
    "tinker's pack-coat",
    "pilgrim's robe",
    "winter wools",
    "marsh reed-weave",
    "seer's tatters",
    "desert traveller's wraps",
    "fisher's oilskins",
    "highland tartan",
    "Southsward court dress",
    "horde captain's coat",
    "corsair captain's coat",
)

#: Era styles (``data/eras.py``) come after every Redwall one. The ``era``
#: control keeps them out of a Redwall roll.
GARB_STYLES += tuple(style for garb in era_additions("garb") for style in garb)

#: Garment corpus per style, split into a female bucket, a male bucket and a
#: unisex bucket that both draw from. Redwall garb is barely gendered -- a habit
#: is a habit -- so unisex carries most of the weight.
#:
#: **This is a garment-only corpus**, the same contract ``data/fields.py``
#: documents for ``OUTFIT_DESCRIPTIONS`` and ``tests/validate_data.py`` enforces:
#:
#: * **No leading article.** The engine prefixes the colour adjective and then
#:   articles the whole phrase, so a baked-in "a" produces "a moss-green a habit".
#: * **No colour word.** Colour is the ``garb_color`` field's axis. A garment that
#:   names its own hue contradicts the field half the time.
#: * **Nothing another field owns** -- no belt, girdle or sash (``girdle``), no
#:   hood, cap or helm (``headgear``), no boots or pawwraps (``pawwear``), no
#:   cloak or mantle (``cloak``), no mail or breastplate (``armour``), no
#:   jewellery (the Adornment group). Fabrics *are* allowed and welcome.
#:
#: The engine composes: ``{colour adj} {garment}{fabric tail}``
#:   -> "moss-green habit worn thin at the elbows, in coarse wool"
GARB_DESCRIPTIONS: dict[str, dict[str, tuple[str, ...]]] = {

    # -- Abbey ---------------------------------------------------------------
    "Abbey habit": {
        "female": ("long flowing habit", "habit with wide draping sleeves",
                   "habit taken in at the waist with a cord"),
        "male": ("plain floor-length habit", "heavy habit with deep sleeves",
                 "habit cut square across the shoulders"),
        "unisex": ("homespun habit", "habit worn thin at the elbows",
                   "habit patched at the hem", "simple ankle-length habit",
                   "habit with the sleeves turned back twice",
                   "habit gone shapeless with washing",
                   "novice's habit, still stiff and new",
                   "habit with a leaf embroidered at the breast",
                   "habit darned at both knees"),
    },
    "Abbey working dress": {
        "female": ("linen shift under a flour-dusted apron",
                   "short kirtle with rolled sleeves",
                   "work dress with the skirt pinned up out of the way"),
        "male": ("homespun smock over loose breeches",
                 "sleeveless shirt and a canvas apron",
                 "shirt with both sleeves cut away at the shoulder"),
        "unisex": ("plain tunic under a work apron",
                   "rolled shirtsleeves and a stained apron",
                   "short working smock", "patched tunic and breeches",
                   "smock stiff with dried whitewash",
                   "tunic with the front tucked into the waistband",
                   "work clothes worn soft and shapeless",
                   "smock with mending patches at both elbows",
                   "shirt and breeches dusted to the knee with flour"),
    },
    "Recorder's robe": {
        "female": ("scholar's robe with wide reading sleeves",
                   "long robe with a writing-board pocket at the hip"),
        "male": ("plain scholar's robe", "robe cut narrow for a desk"),
        "unisex": ("robe with ink worn into the cuffs",
                   "long robe hung with a scribe's pen-case",
                   "robe with a quill tucked behind the collar",
                   "reading robe gone shiny at the elbows",
                   "robe with the hem frayed from library ladders",
                   "robe cut plain, with deep sleeve pockets",
                   "robe stained faintly along the writing sleeve",
                   "robe worn over a plain shift for warmth"),
    },
    "infirmary dress": {
        "female": ("infirmary shift under a clean pinafore",
                   "long healer's dress with the sleeves bound back"),
        "male": ("healer's smock over plain breeches",
                 "infirmary tunic with the sleeves tied above the elbow"),
        "unisex": ("plain infirmary smock",
                   "healer's dress hung about with small pouches",
                   "smock boiled and boiled again until it is soft",
                   "infirmary apron over a plain tunic",
                   "smock with herb stains at the pockets",
                   "healer's dress cut loose to kneel in",
                   "clean smock with the front still creased from folding",
                   "infirmary tunic worn under a wide bibbed apron"),
    },
    "cellarer's leathers": {
        "female": ("leather bib-apron over a short work dress",
                   "cellar leathers laced up the side"),
        "male": ("heavy leather apron over shirtsleeves",
                 "cellarer's jerkin and stout breeches"),
        "unisex": ("cellar leathers dark with spilled ale",
                   "leather apron scarred by cask hoops",
                   "shirt and leather apron, both smelling of hops",
                   "worn leathers with a bung-mallet loop at the hip",
                   "apron of thick hide, stiff as a board",
                   "leathers patched with a lighter hide at the knee",
                   "cellarer's rig with the sleeves gone entirely",
                   "leather apron worn shiny across the belly"),
    },
    "Friar's kitchen dress": {
        "female": ("kitchen dress under a broad bibbed apron",
                   "cook's dress with the sleeves pinned back"),
        "male": ("cook's smock and loose kitchen breeches",
                 "kitchen tunic under a scorched apron"),
        "unisex": ("apron dusted to the elbows with flour",
                   "kitchen smock with a scorch mark at the hem",
                   "cook's apron hung with a ladle and a tasting spoon",
                   "smock worn over a shirt gone soft with steam",
                   "kitchen dress with a cloth tucked at the waist",
                   "apron with the strings wound twice and knotted in front",
                   "cook's rig, spotless at dawn and ruined by noon",
                   "smock with the sleeves rolled past the elbow"),
    },
    "festival best": {
        "female": ("Nameday gown with a wide embroidered hem",
                   "best dress, kept folded in lavender all year"),
        "male": ("best tunic with braid at the collar and cuffs",
                 "feast-day coat with the buttons polished"),
        "unisex": ("Nameday clothes, brought out once a season",
                   "best tunic with a border of stitched leaves",
                   "feast clothes pressed flat under a mattress",
                   "finery a size too small and worn anyway",
                   "best clothes with a ribbon stitched at the shoulder",
                   "festival dress embroidered with acorns and vines",
                   "good tunic worn over a fresh linen shirt",
                   "feast-day best, mended invisibly at the seam"),
    },

    # -- Mossflower ----------------------------------------------------------
    "woodlander homespun": {
        "female": ("homespun dress over a linen shift",
                   "long homespun skirt and a laced bodice"),
        "male": ("homespun tunic and breeches",
                 "loose shirt and patched trousers"),
        "unisex": ("patched woollen tunic", "plain homespun jerkin",
                   "weathered field dress", "rough tunic worn soft with use",
                   "homespun worn thin across the shoulders",
                   "tunic mended so often the mending is the garment",
                   "loose smock over leggings",
                   "hand-me-down clothes, cut down twice already",
                   "homespun with the hem let out and let out again"),
    },
    "mole tunnelling smock": {
        "female": ("short digging smock over stout leggings",
                   "tunnelling dress cut clear of the knee"),
        "male": ("heavy digging smock and short breeches",
                 "tunneller's jerkin worn over bare fur"),
        "unisex": ("digging smock caked to the elbow",
                   "tunnelling rig of doubled sacking",
                   "smock with reinforced patches at both shoulders",
                   "work smock cut short so it cannot snag",
                   "tunneller's clothes the colour of the soil they work",
                   "smock with a candle-loop stitched at the chest",
                   "digging gear worn shiny at the knees and elbows",
                   "sacking smock tied close at every opening"),
    },
    "herbalist's gathering gear": {
        "female": ("gathering dress with deep skirt pockets",
                   "field dress hung about with drying bunches"),
        "male": ("gatherer's tunic sewn with a dozen pockets",
                 "short field coat with wide flapped pockets"),
        "unisex": ("gathering clothes fragrant with cut herbs",
                   "tunic with pockets that never quite empty",
                   "field gear stained at every seam by what it carries",
                   "smock with drying stems tucked through the front lacing",
                   "gathering rig with a sickle-sheath stitched at the thigh",
                   "clothes worn loose for stooping and kneeling",
                   "field dress with the hem soaked through with dew",
                   "tunic sewn over with small cloth bags"),
    },
    "hunting leathers": {
        "female": ("close-cut hunting leathers over a linen shirt",
                   "stalking dress of soft silent hide"),
        "male": ("hunting jerkin and close breeches of worn hide",
                 "tracker's leathers cut for a long walk"),
        "unisex": ("soft leathers that make no sound in cover",
                   "hunting rig rubbed with fat against the wet",
                   "leathers with a fletching-pouch stitched at the hip",
                   "stalking clothes worn smooth and shapeless",
                   "hide jerkin laced close at the throat",
                   "tracker's gear patched with a paler hide",
                   "leathers cut short at the arm for a bowstring",
                   "hunting clothes that smell of woodsmoke and pine"),
    },
    "wanderer's patchwork": {
        "female": ("skirt pieced from a dozen mismatched scraps",
                   "patchwork dress with no two panels alike"),
        "male": ("coat pieced together from whatever came to paw",
                 "patchwork tunic over odd trousers"),
        "unisex": ("clothes assembled from other clothes",
                   "patchwork worn over patchwork",
                   "coat of squares, each from a different road",
                   "rig sewn from three ruined garments",
                   "patched clothing with one sleeve longer than the other",
                   "wanderer's motley, honestly come by",
                   "layered scraps stitched with sail-twine",
                   "patchwork gone soft and shapeless with walking"),
    },
    "travelling gear": {
        "female": ("practical travelling dress cut clear of the ground",
                   "long road-dress with the skirt split for walking"),
        "male": ("road-worn tunic and hard-wearing breeches",
                 "travelling coat cut short at the thigh"),
        "unisex": ("travel-stained tunic and breeches",
                   "hard-wearing road clothes",
                   "layered travelling rig", "clothes cut for long walking",
                   "road gear with every seam double-stitched",
                   "travelling clothes worn in every weather there is",
                   "dust-dulled rig that has crossed two counties",
                   "practical clothes chosen for warmth over looks",
                   "road-worn gear with a mended tear at the shoulder"),
    },
    "bardic motley": {
        "female": ("motley gown in clashing panels",
                   "performer's dress hung with small ribbons"),
        "male": ("parti-coloured tunic and hose",
                 "player's coat with absurdly long tails"),
        "unisex": ("bright mismatched motley", "player's rig, loud on purpose",
                   "motley with bells stitched along the seams",
                   "performer's clothes cut for a leap and a tumble",
                   "harlequin panels in four different fabrics",
                   "showy rig that looks better at a distance",
                   "motley with one sleeve deliberately wrong",
                   "player's dress patched in colours that fight"),
    },

    # -- Water ---------------------------------------------------------------
    "Guosim kilt": {
        "female": ("short river-kilt over a laced bodice",
                   "kilt and a sleeveless shirt"),
        "male": ("short kilt and a bare chest", "river-kilt and an open shirt"),
        "unisex": ("plain Guosim kilt", "short kilt cut for wading",
                   "kilt of coarse cloth, wet to the hem",
                   "river-kilt with the pleats gone slack",
                   "kilt worn with the shirt knotted at the waist",
                   "shrew kilt in a clan check",
                   "short kilt and nothing above it worth the name",
                   "kilt hemmed short for a boat deck"),
    },
    "Guosim river rig": {
        "female": ("river rig of kilt and cropped shirt",
                   "boat clothes cut short at every hem"),
        "male": ("logboat rig, shirtless above the kilt",
                 "river clothes with the sleeves gone"),
        "unisex": ("boat rig that dries in an hour",
                   "river clothes permanently damp at the hem",
                   "rig cut short so nothing catches on a paddle",
                   "logboat gear worn thin across the shoulders",
                   "shrew river rig, all knots and short hems",
                   "boat clothes bleached pale by sun and water",
                   "rig with a bailing-cloth tucked at the waist",
                   "river gear that has never been fully dry"),
    },
    "otter holt rig": {
        "female": ("short river tunic over bare fur",
                   "sleeveless holt dress cut above the knee"),
        "male": ("short river tunic and nothing else worth mentioning",
                 "cut-down breeches and bare chest"),
        "unisex": ("light river rig", "short tunic that dries fast",
                   "cut-down breeches", "holt clothes worn wet half the day",
                   "sleeveless rig cut for swimming",
                   "short tunic with the sides slit for a rudder tail",
                   "river gear that has never seen an iron",
                   "holt rig of oiled hide, shed at the water's edge"),
    },
    "Rhulain sea dress": {
        "female": ("long sea-dress with a slit for wading",
                   "island dress woven in a clan pattern"),
        "male": ("islander's tunic woven in a clan pattern",
                 "sea rig of tunic and cut-off breeches"),
        "unisex": ("island weave, stiff with salt",
                   "sea dress patterned in running waves",
                   "clan-woven rig worn loose in the heat",
                   "island clothes bleached by sun and spray",
                   "tunic woven with a spiral border",
                   "sea rig cut generous and belted down",
                   "island weave gone soft after a hundred washings",
                   "clan cloth wrapped and pinned rather than sewn"),
    },

    # -- Mountain ------------------------------------------------------------
    "Long Patrol tunic": {
        "female": ("regimental tunic, tailored close",
                   "Patrol tunic worn over a pressed shirt"),
        "male": ("regimental tunic buttoned to the throat",
                 "Patrol tunic with braid at the cuff"),
        "unisex": ("smart regimental tunic", "Patrol tunic, pressed flat",
                   "tunic with regimental facings at the collar",
                   "service tunic kept immaculate on principle",
                   "regimentals with the seams pressed to a knife-edge",
                   "tunic with a campaign flash at the shoulder",
                   "Patrol dress worn as though inspection were imminent",
                   "tunic with the buttons burnished to a shine"),
    },
    "Long Patrol field kit": {
        "female": ("field tunic and hard-wearing breeches",
                   "campaign rig cut for a long march"),
        "male": ("field tunic with the sleeves rolled",
                 "campaign kit, dusty to the waist"),
        "unisex": ("service kit worn hard", "field rig, dust to the knee",
                   "campaign clothes faded three shades by sun",
                   "field tunic with a mended tear across the back",
                   "marching kit stripped of everything inessential",
                   "service dress worn thin at both elbows",
                   "field rig that has slept in the open for a month",
                   "campaign tunic with the collar left open"),
    },
    "Long Patrol mess dress": {
        "female": ("mess dress with regimental braid at the shoulder",
                   "formal Patrol gown cut severe and plain"),
        "male": ("mess jacket cut short and sharp",
                 "formal regimentals with a stiff collar"),
        "unisex": ("mess dress, immaculate and slightly uncomfortable",
                   "formal regimentals kept for the anniversary dinner",
                   "dress uniform with piping down every seam",
                   "mess kit worn once a season and guarded all year",
                   "formal tunic with the regimental device at the breast",
                   "dress regimentals pressed within an inch of their life",
                   "mess jacket with braid looped at the shoulder",
                   "formal kit that no one can eat comfortably in"),
    },
    "mountain war dress": {
        "female": ("war dress of layered hide and cloth",
                   "battle rig cut close and short"),
        "male": ("heavy war rig of hide over wool",
                 "battle dress layered thick at the shoulder"),
        "unisex": ("mountain war rig", "layered battle dress",
                   "war clothes cut for reach and nothing else",
                   "fighting rig scorched along one side",
                   "war dress of doubled hide, stiff and unlovely",
                   "battle clothes that have been repaired in the field",
                   "war rig with the arms left entirely free",
                   "fighting dress worn under harness for years"),
    },
    "Salamandastron forge gear": {
        "female": ("forge dress of scarred hide, sleeves bound tight",
                   "smith's rig cut clear of the fire"),
        "male": ("heavy forge apron over bare fur",
                 "smith's leathers burned through in a dozen places"),
        "unisex": ("forge leathers pocked with spark burns",
                   "smith's rig, singed at every edge",
                   "forge clothes that smell permanently of hot iron",
                   "leathers stiff and shining with old scale",
                   "smith's gear with one sleeve cut away for the hammer arm",
                   "forge apron pocked where sparks have landed",
                   "work leathers darkened all over by forge smoke",
                   "smith's dress cut short so nothing trails in the coals"),
    },

    # -- Vermin --------------------------------------------------------------
    "vermin rags": {
        "female": ("filthy rags belted at the waist",
                   "torn shift over scavenged scraps"),
        "male": ("rags and scavenged scraps",
                 "torn shirt hanging open over bare fur"),
        "unisex": ("verminous rags", "battered fighting rags",
                   "clothes rotted to strips",
                   "rags layered against the cold and never washed",
                   "scavenged scraps held together with wire",
                   "filthy castoffs three sizes wrong",
                   "rags stiff with old grease",
                   "torn clothing knotted rather than sewn"),
    },
    "horde war gear": {
        "female": ("horde war rig of scavenged hide",
                   "battle gear taken piece by piece off the dead"),
        "male": ("heavy horde rig, mismatched and filthy",
                 "war gear assembled from three armies"),
        "unisex": ("scavenged war rig", "horde gear, none of it matching",
                   "battle clothes daubed with a captain's mark",
                   "war rig hung with grisly trophies",
                   "gear that fitted someone else better",
                   "horde dress patched with hide from something unidentified",
                   "war clothes stiff with things best not named",
                   "fighting rig lashed together with cord and spite"),
    },
    "corsair plunder": {
        "female": ("stolen silk over sailcloth breeches",
                   "plundered gown cut short for the deck"),
        "male": ("looted brocade coat over bare fur",
                 "sailcloth breeches and an open shirt"),
        "unisex": ("sailcloth breeches and a plundered shirt",
                   "looted coat worn open",
                   "salt-stiff sailcloth and stolen finery",
                   "stolen finery over sea rags",
                   "plunder worn all at once, none of it matching",
                   "fine coat ruined by a season at sea",
                   "stolen shirt with the previous owner's mending still in it",
                   "deck clothes over stolen silk, salt-ruined"),
    },
    "Juska tribal dress": {
        "female": ("tribal dress of pieced hide and woven cord",
                   "Juska rig hung with painted tokens"),
        "male": ("tribal rig of hide strips and knotted cord",
                 "Juska dress cut open across the chest for the paint"),
        "unisex": ("tribal clothing marked with clan devices",
                   "hide rig knotted rather than stitched",
                   "Juska dress cut to show the tribe-marks beneath",
                   "nomad clothes worn loose over painted fur",
                   "tribal rig fringed along every edge",
                   "pieced hide dress hung with small painted discs",
                   "clan dress worn open at the shoulder",
                   "nomad rig of hide and braided grass cord"),
    },
    "plundered finery": {
        "female": ("stolen court gown, mud to the knee",
                   "looted brocade dress worn without ceremony"),
        "male": ("stolen noble's coat over filthy fur",
                 "looted doublet with the lacing torn out"),
        "unisex": ("finery plainly taken from someone finer",
                   "court clothes worn in a swamp",
                   "brocade ruined by a single campaign",
                   "stolen silks over stolen linen over dirt",
                   "noble dress with the previous owner's blood still on it",
                   "looted finery worn with obvious pride",
                   "embroidered coat with a spear-hole in the back",
                   "grand clothes that have never once been cleaned"),
    },
    "Northlands furs": {
        "female": ("heavy furs over a long woollen dress",
                   "layered pelts belted close against the cold"),
        "male": ("thick fur rig over doubled wool",
                 "heavy pelts worn shaggy side out"),
        "unisex": ("layered furs and coarse wool",
                   "northern rig built entirely against cold",
                   "shaggy pelts worn until they moult",
                   "furs stitched hide to hide with sinew",
                   "heavy northern dress, warm and appalling to be near",
                   "pelt rig with the fur worn inward",
                   "furs matted flat across the shoulders",
                   "northern clothes bulked out with fleece beneath"),
    },
    "slave rags": {
        "female": ("thin shift barely covering", "worn slave shift, hem in strips"),
        "male": ("torn breeches and nothing above",
                 "ragged slave scraps"),
        "unisex": ("thin slave rags", "worn scraps, hem in strips",
                   "rags issued once and never replaced",
                   "shapeless sacking with holes cut for the arms",
                   "clothing worn down to threads and habit",
                   "rags marked with a master's tally-daub",
                   "coarse sacking that has never fitted anyone",
                   "scraps kept on only against the weather"),
    },

    # -- 1.7.0 additions ----------------------------------------------------
    "Abbey gatekeeper's coat": {
        "female": ("long gatehouse coat over a plain kirtle",
                   "keeper's coat with deep record pockets"),
        "male": ("long gatehouse coat over shirt and breeches",
                 "heavy keeper's coat cut square at the knee"),
        "unisex": ("gatekeeper's long coat",
                   "coat with a ring of keys sewn at the breast",
                   "dusty gatehouse coat with ink on both cuffs",
                   "keeper's coat worn shiny at the elbows",
                   "long coat with a ledger pocket inside",
                   "gatehouse coat buttoned to the chin",
                   "old keeper's coat two sizes too generous",
                   "long coat smelling of lamp oil and old paper"),
    },
    "beekeeper's smock": {
        "female": ("long beekeeper's smock gathered at the wrists",
                   "loose hive-smock over a plain shift"),
        "male": ("beekeeper's smock over tucked breeches",
                 "loose hive-smock tied close at the ankles"),
        "unisex": ("beekeeper's smock",
                   "smock spotted with old wax",
                   "loose smock tied shut at every opening",
                   "hive-smock smelling of smoke and honey",
                   "smock with a smoker's scorch down one side",
                   "pale smock drawn tight at the throat",
                   "hive-smock stiff with propolis",
                   "loose smock worn for the orchard hives"),
    },
    "orchard harvest dress": {
        "female": ("kilted-up harvest skirt and a loose blouse",
                   "picking dress with a gathering pocket at the front"),
        "male": ("harvest shirt open at the neck over patched breeches",
                 "picker's smock with a gathering pouch at the front"),
        "unisex": ("harvest clothes stained with fruit",
                   "picking smock with deep front pockets",
                   "loose shirt and breeches rolled to the knee",
                   "orchard clothes sticky to the elbow",
                   "harvest smock with straw caught in the weave",
                   "old clothes kept for the apple-picking",
                   "smock with a gathering-bag slung across the chest",
                   "sun-faded harvest rig"),
    },
    "miller's whites": {
        "female": ("flour-dusted working dress with rolled sleeves",
                   "mill dress with the skirt tied up clear of the stones"),
        "male": ("flour-dusted shirt and loose mill breeches",
                 "sleeveless mill shirt and sacking breeches"),
        "unisex": ("miller's smock thick with flour",
                   "mill clothes pale with dust",
                   "smock with meal ground into every seam",
                   "sacking smock tied at the wrists",
                   "loose mill shirt and short breeches",
                   "smock dusted to the shoulder",
                   "working clothes that shed flour at every step",
                   "mill rig mended with sack-thread"),
    },
    "squirrel treetop gear": {
        "female": ("close-fitted climbing tunic with split skirts",
                   "short treetop dress laced down the back"),
        "male": ("close-fitted climbing jerkin and short breeches",
                 "sleeveless bark-stained tunic"),
        "unisex": ("treetop climbing rig",
                   "short tunic that catches on nothing",
                   "close-laced jerkin stained with bark and sap",
                   "climbing clothes with no loose ends",
                   "leaf-stained tunic cut short at the thigh",
                   "jerkin with a quiver loop at the shoulder",
                   "treetop rig worn smooth by branches",
                   "light tunic with rope coiled across the chest"),
    },
    "tinker's pack-coat": {
        "female": ("many-pocketed coat over a travelling skirt",
                   "long pack-coat hung with tin pans"),
        "male": ("many-pocketed coat over patched breeches",
                 "long pack-coat hung with pots and ladles"),
        "unisex": ("tinker's coat of a hundred pockets",
                   "coat that clinks at every step",
                   "long coat with tools in every pocket",
                   "road-worn coat mended with three kinds of thread",
                   "pack-coat with a pan riveted to the back",
                   "coat sewn with loops for hammers and shears",
                   "pedlar's coat hung about with ribbons and wire",
                   "long coat smelling of solder and woodsmoke"),
    },
    "pilgrim's robe": {
        "female": ("plain pilgrim's robe with a rope-tied waist",
                   "long dusty robe with the hem let down"),
        "male": ("plain pilgrim's robe kilted to the knee",
                 "long dusty robe with one sleeve mended"),
        "unisex": ("coarse pilgrim's robe",
                   "robe pale with road dust",
                   "long robe frayed to threads at the hem",
                   "travel-stained robe with a begging pouch",
                   "robe patched from older robes",
                   "simple robe faded by a whole summer's walking",
                   "robe with a scallop shell sewn at the shoulder",
                   "long robe of sacking worn soft"),
    },
    "winter wools": {
        "female": ("thick knitted dress over layered petticoats",
                   "quilted winter gown with padded sleeves"),
        "male": ("thick knitted jersey over padded breeches",
                 "quilted winter coat and doubled hose"),
        "unisex": ("heavy knitted winter rig",
                   "layers of wool one over another",
                   "thick jersey with the cuffs turned back",
                   "padded coat stuffed with fleece",
                   "winter clothes worn three layers deep",
                   "knitted tunic with a rolled collar",
                   "quilted coat fastened with toggles",
                   "bulky wool rig that steams by the fire"),
    },
    "marsh reed-weave": {
        "female": ("wrap of plaited reed over bare fur",
                   "skirt of hanging rushes and a woven bodice"),
        "male": ("kilt of plaited reed and nothing above it",
                 "vest of woven rushes over bare fur"),
        "unisex": ("tunic woven from marsh reed",
                   "rig of plaited rushes, still damp",
                   "reed-weave smock stained with bog water",
                   "marsh dress of knotted sedge",
                   "woven rush tunic shedding fibres",
                   "garment plaited from river-reed and mud-dried",
                   "loose reed-weave hung with drying weed",
                   "sedge tunic that rustles at every step"),
    },
    "seer's tatters": {
        "female": ("layered ragged robes sewn with charms",
                   "long tattered gown hung with feathers and bones"),
        "male": ("layered ragged robes sewn with charms",
                 "tattered robe hung with knucklebones"),
        "unisex": ("seer's robe of many layers",
                   "ragged robe stitched with painted symbols",
                   "trailing tatters hung with small skulls",
                   "robe sewn from a dozen older garments",
                   "tattered robe smelling of herb-smoke",
                   "layered rags daubed with ash signs",
                   "long ragged robe that drags in the dust",
                   "robe hung with dried herbs and bird claws"),
    },
    "desert traveller's wraps": {
        "female": ("loose wound robe covering everything but the eyes",
                   "long sand-robe gathered at wrist and ankle"),
        "male": ("loose wound robe over baggy breeches",
                 "long sand-robe kilted up for walking"),
        "unisex": ("loose desert robes",
                   "sun-bleached wound wrappings",
                   "long robe worn loose against the heat",
                   "layered wraps stiff with dust",
                   "robe wound twice about the body",
                   "pale loose robe with the sleeves tied back",
                   "desert rig that leaves only the muzzle bare",
                   "dust-coloured wrappings mended at every fold"),
    },
    "fisher's oilskins": {
        "female": ("oilskin smock over a short kirtle",
                   "waxed fishing dress with the skirt hitched high"),
        "male": ("oilskin smock over rolled breeches",
                 "waxed fishing jerkin and bare legs"),
        "unisex": ("fisher's oilskin smock",
                   "waxed smock glittering with scales",
                   "oilskin rig stiff with salt",
                   "smock reeking of tar and herring",
                   "waxed jerkin mended with net twine",
                   "fishing clothes never quite dry",
                   "oilskin smock with a gutting knife sheathed at the chest",
                   "tarred fishing rig patched with sailcloth"),
    },
    "highland tartan": {
        "female": ("great tartan pleated into a long skirt over a linen blouse",
                   "pleated tartan gown pinned at the breast"),
        "male": ("great tartan pleated into a kilt over a loose shirt",
                 "pleated tartan kilt and a sleeveless jerkin"),
        "unisex": ("great pleated tartan",
                   "clan tartan wrapped and pinned",
                   "heavy tartan kilted to the knee",
                   "tartan worn over a loose linen shirt",
                   "weathered clan tartan smelling of peat smoke",
                   "pleated tartan with a fighting fold thrown back",
                   "great tartan that doubles as a blanket",
                   "highland rig of pleated wool"),
    },
    "Southsward court dress": {
        "female": ("long court gown with trailing sleeves",
                   "stiff brocade gown laced at the bodice"),
        "male": ("court doublet with slashed sleeves over fine hose",
                 "long-skirted court coat over a ruffled shirt"),
        "unisex": ("court dress heavy with embroidery",
                   "fine robe of state worn only on feast days",
                   "brocade court coat with a high collar",
                   "velvet court robe trailing on the flagstones",
                   "courtier's finery cut to be looked at",
                   "stiff court dress that creaks when it bows",
                   "quilted silk court coat",
                   "robe of state gone a little moth-eaten"),
    },
    "horde captain's coat": {
        "female": ("long officer's coat cut down to fit",
                   "captain's coat worn open over a laced bodice"),
        "male": ("long officer's coat with the buttons torn off",
                 "captain's coat worn open over a bare chest"),
        "unisex": ("horde captain's long coat",
                   "coat taken off a dead officer and never cleaned",
                   "greatcoat hung with looted braid",
                   "long coat with rank marks slashed into the sleeve",
                   "captain's coat stiff with old blood at the cuffs",
                   "officer's coat mended in the field with wire",
                   "long coat with a fur collar gone bald",
                   "war-stained greatcoat worn like a banner"),
    },
    "corsair captain's coat": {
        "female": ("frock coat with turned-back cuffs over silk breeches",
                   "long sea-coat worn over a laced shirt"),
        "male": ("frock coat with turned-back cuffs over striped breeches",
                 "long sea-coat worn over a ruffled shirt"),
        "unisex": ("captain's frock coat crusted with salt",
                   "long sea-coat heavy with tarnished braid",
                   "brocade coat faded by sun and spray",
                   "frock coat with brass buttons, half of them missing",
                   "captain's coat with deep turned cuffs",
                   "long coat lined with stolen silk",
                   "sea-coat slashed and mended across the back",
                   "quarterdeck coat smelling of rum and gunwale tar"),
    },
}

for _era_garb in era_additions("garb"):
    GARB_DESCRIPTIONS.update(_era_garb)

#: ``garb_color`` value -> the adjective form used in front of a garment phrase.
#: Every option needs an entry: a missing key silently drops the colour from the
#: prose, which is the exact bug class the human pack's PALETTE_ADJECTIVES exists
#: to prevent.
GARB_COLOR_ADJECTIVES: dict[str, str] = {
    "undyed": "undyed",
    "moss green": "moss-green",
    "forest green": "forest-green",
    "russet": "russet",
    "brown": "brown",
    "dark brown": "dark-brown",
    "grey": "grey",
    "charcoal": "charcoal",
    "black": "black",
    "cream": "cream",
    "ochre": "ochre",
    "rust red": "rust-red",
    "deep red": "deep-red",
    "faded blue": "faded-blue",
    "woad blue": "woad-blue",
    "mustard": "mustard",
    "plum": "plum",
    "sea-bleached": "sea-bleached",
    # -- 1.7.0 additions ----------------------------------------------------
    "heather purple": "heather-purple",
    "saffron": "saffron",
    "madder red": "madder-red",
    "slate blue": "slate-blue",
    "sage green": "sage-green",
    "chalk white": "chalk-white",
    "walnut brown": "walnut-brown",
    "dove grey": "dove-grey",
}

for _colour in era_pool_values("garb_color"):
    GARB_COLOR_ADJECTIVES[_colour] = _colour.replace(" ", "-")

GARB_COLORS: tuple[str, ...] = tuple(GARB_COLOR_ADJECTIVES)

#: ``garb_fabric`` value -> the tail appended after a garment phrase, already
#: carrying its leading space, or "" to say nothing.
#:
#: **Every tail uses "in", never "with"** -- garment phrases often end in their
#: own "with ..." clause ("habit with wide draping sleeves"), and a stacked
#: "with" reads "...with wide draping sleeves with coarse wool". Same wart the
#: human pack's PATTERN_TAILS note describes. ``plain`` is deliberately silent:
#: it is the default reading of any garment.
GARB_FABRIC_TAILS: dict[str, str] = {
    "plain": "",
    "homespun": " in homespun",
    "coarse wool": " in coarse wool",
    "linen": " in linen",
    "quilted": " in quilted cloth",
    "oiled hide": " in oiled hide",
    "tanned leather": " in tanned leather",
    "sailcloth": " in sailcloth",
    "ring-mail": " over ring-mail",
    "patched": " in patched cloth",
    "embroidered": " in embroidered cloth",
    "fur-trimmed": " trimmed with fur",
    # -- 1.7.0 additions ----------------------------------------------------
    "waxed canvas": " in waxed canvas",
    "felted wool": " in felted wool",
    "heavy knit": " in heavy knit",
    "hessian": " in hessian",
    "worn velvet": " in worn velvet",
    "checked weave": " in checked weave",
}

for _era_tails in era_additions("fabric_tails"):
    GARB_FABRIC_TAILS.update(_era_tails)

GARB_FABRICS: tuple[str, ...] = tuple(GARB_FABRIC_TAILS)

CLOAKS: tuple[str, ...] = (
    "no cloak", "a short hooded cloak", "a long travelling cloak",
    "a fur-trimmed mantle", "a tattered half-cape", "an oiled rain cloak",
    "a clan-checked plaid", "a heavy war cloak pinned at the shoulder",
    "a moth-eaten fur mantle", "a short shoulder-cape of oiled hide",
    "a long cloak lined with rabbit fur", "a ragged blanket worn as a cloak",
    "a fine embroidered mantle", "a sea-cloak stiff with salt",
    "a patched grey pilgrim cloak", "a wolfskin thrown across the shoulders",
    "a cloak of woven reeds", "a hooded mantle of undyed wool",
    # -- 1.7.0 additions --
    "a feathered cloak of gull plumage",
    "a cloak of stitched leaves",
    "a hooded cloak of mole-grey felt",
    "a boat-cloak of tarred canvas",
    "a half-cloak fastened with a bone toggle",
    "a quilted winter cloak",
    "a threadbare cloak gone green with age",
    "a short riding cape with a stand collar",
)

HEADGEAR: tuple[str, ...] = (
    "no headgear", "a deep hood", "a woollen cap", "a straw sun hat",
    "a knotted headscarf", "an iron war-helm", "a battered open helmet",
    "a circlet of woven willow", "a feathered corsair hat",
    "a mole's digging cap",
    "a leather skullcap", "a horned war-helm", "a crown of plaited rushes",
    "a wide felt travelling hat", "a mail coif", "a bandana knotted at the nape",
    "a crested parade helm", "a fur-lined winter cap",
    "a barbute with a narrow eye-slit", "a garland of dried flowers",
    "a hood thrown back on the shoulders", "a rusted pot worn as a helmet",
    # -- 1.7.0 additions --
    "a beekeeper's veiled hat",
    "a flat baker's cap dusted with flour",
    "a highland bonnet with a sprig pinned to it",
    "a tarred sou'wester",
    "a tricorne gone soft with sea-spray",
    "a wreath of autumn leaves",
    "a quilted arming cap",
    "a headcloth hung with charms",
)

PAWWEAR: tuple[str, ...] = (
    "bare paws", "soft hide pawwraps", "woven grass sandals",
    "stout travelling boots", "tall sea boots", "studded war boots",
    "cloth bindings", "a single boot and one bare paw",
    "clogs of carved beech", "rope-soled slippers",
    "fur-lined winter boots", "sandals cut from old harness leather",
    "mud-caked field boots", "worn deck shoes",
    "buckled marching boots", "felted overshoes",
    # -- 1.7.0 additions --
    "wooden pattens",
    "waxed fisher's boots",
    "soft felt house-shoes",
    "laced highland brogues",
    "wrapped desert sandals",
    "bark-soled treetop slippers",
)

GIRDLES: tuple[str, ...] = (
    "no girdle", "a corded rope girdle", "a broad leather belt",
    "a woven grass girdle", "a studded war belt", "a bright silk sash",
    "a bandolier of pouches", "a knotted cloth sash",
    "a belt of linked bronze plates", "a plaited leather cord",
    "a wide sash wound three times about the waist",
    "a belt hung with keys", "a harness of crossed straps",
    "a girdle of braided river-reed", "a scarred war-belt with a great buckle",
    "a cord strung with small bones", "a sash of stolen brocade",
    "a plain hemp rope knotted at the hip",
    # -- 1.7.0 additions --
    "a tool belt hung with hammers",
    "a fisher's belt strung with cork floats",
    "a sash of clan plaid",
    "a belt of knotted bowstrings",
    "a cord hung with dried herbs",
    "a wide baldric with a brass buckle",
)

# ---------------------------------------------------------------------------
# Arms & Gear group
# ---------------------------------------------------------------------------

#: Weapon families. ``data/species.py`` opts a species into a family by name,
#: which keeps the 55-entry table readable and guarantees every weapon here is
#: reachable by at least one species -- an unreachable value is a dead pool
#: entry the coverage-floor test fails on.
WEAPON_FAMILIES: dict[str, tuple[str, ...]] = {
    # Tools that became weapons, which is how most woodlanders arm themselves.
    "farm": (
        "a hayfork", "a threshing flail", "a sharpened hoe",
        "a woodcutter's axe", "an iron-shod walking staff",
        "a pruning hook on a long haft", "a scythe blade rehafted short",
        "a cellarer's mallet",
    ),
    # Bows and the beasts who draw them.
    "bow": (
        "a shortbow", "a hunting bow", "a recurve of horn and yew",
        "a crossbow of carved beech",
    ),
    # Slings, the mouse and shrew weapon of choice.
    "sling": (
        "a plaited sling", "a sling of iron shot",
        "a pouch-sling of river stones",
    ),
    # What only a large beast can swing.
    "heavy": (
        "a two-handed greatsword", "a bearded axe", "a long-hafted war axe",
        "a war pick", "a mace of black iron", "a halberd", "a war lance",
        "a great iron-bound maul",
    ),
    # Vermin arms: crude, scavenged, badly kept.
    "crude": (
        "a jagged-edged shortsword", "a rusty falchion", "a serrated cutlass",
        "a knotted rope-club", "a bone dagger",
        "a shard of black glass on a haft", "a length of chain",
        "a sharpened iron bar",
    ),
    # Vermin arms: cruel by design rather than by neglect.
    "cruel": (
        "a barbed trident", "a chain and hook", "a poisoned dart tube",
        "a spiked flail on a chain", "a many-thonged whip", "a weighted net",
        "a hooked flesh-rake", "a sickle ground to a needle point",
    ),
    # Shipboard weapons, corsair and searat.
    "naval": (
        "a boarding axe", "a marlin-spike", "a grappling hook on a line",
        "a belaying pin", "a barbed harpoon", "a gaff on a short pole",
    ),
    # Riverbeast arms.
    "water": (
        "a fishing spear", "a boat pole shod with iron", "a barbed harpoon",
        "an eel-gig of three prongs",
    ),
    # Tunnel arms.
    "dig": ("an iron digging spade", "a pick of hammered iron"),
    # Weapons that are part of the beast.
    "natural_bird": ("raking talons", "a heavy beak", "a stooping dive"),
    "natural_cold": ("venomed fangs", "crushing coils", "a whipping tail"),
}

#: Weapons authored before the families existed. Kept as their own block so the
#: originals stay visible next to the additions.
_CORE_WEAPONS: tuple[str, ...] = (
    "no weapon", "bare paws",
    # woodlander
    "a short sword", "a long sword", "a sling", "a javelin", "a longbow",
    "a quarterstaff", "a rapier", "a dagger", "a cudgel", "digging claws",
    "a boat hook", "a hunting spear",
    # mountain
    "a sabre", "a battleaxe", "a war hammer", "a double-headed axe",
    "a great war-club", "a broadsword",
    # vermin
    "a cutlass", "a scimitar", "an iron flail", "a poisoned blade",
    "a boarding pike", "a spiked mace", "a curved dagger", "a whip",
    "a hooked spear", "throwing knives", "a bolas",
    # beast-natural
    "hooked claws", "a heavy beak",
)


def _ordered_unique(*groups: tuple[str, ...]) -> tuple[str, ...]:
    """Concatenate, preserving first-seen order and dropping repeats."""
    seen: dict[str, None] = {}
    for group in groups:
        for value in group:
            seen.setdefault(value, None)
    return tuple(seen)


#: The master weapon pool. ``data/species.py`` allow-lists a subset per species
#: and the complement is generated as exclusion rules, so every value here must
#: be reachable by at least one species or the pool has a dead entry.
WEAPONS: tuple[str, ...] = _ordered_unique(
    _CORE_WEAPONS, *(WEAPON_FAMILIES[k] for k in sorted(WEAPON_FAMILIES)))

SIDEARMS: tuple[str, ...] = (
    "no sidearm", "a belt dagger", "a skinning knife", "a hand sling",
    "a throwing dirk", "a short club", "a garrotte cord", "a hidden blade",
    "a hatchet at the hip", "a pair of throwing spikes",
    "a bone-handled paring knife", "a weighted cosh",
    "a boot knife", "a short gutting blade", "a knuckle-duster of cast bronze",
    "a whittling knife on a thong",
    # -- 1.0.2 --------------------------------------------------------------
    "a hooked gutting knife", "a pair of bone stilettos",
    "a sling-pouch of shot", "a short brass-bound club",
    "a needle-thin poniard", "a corsair's knuckle-hook",
    "a sharpened tent-peg", "a chisel worn at the belt",
    "an awl on a leather loop", "a small hatchet in a back-sheath",
    "a dart-tube of hollow reed", "a whittled hardwood dirk",
    "a fish-gutting knife", "a punch-dagger strapped to the paw",
    "a razor bound in cloth", "a broken blade reground short",
)

ARMOUR: tuple[str, ...] = (
    "no armour", "a leather jerkin", "a studded leather jerkin",
    "a short mail shirt", "ring-mail", "a scavenged breastplate",
    "banded plate", "a scale corselet", "a padded gambeson",
    "a boiled-leather cuirass", "a mail shirt worn through at the shoulder",
    "overlapping bronze scales", "a breastplate beaten from a cook-pot",
    "shoulder plates lashed on with cord", "a quilted jack sewn with iron rings",
    "a half-suit of blackened plate", "bark-and-hide armour",
    "a corselet of stitched horn",
    # -- 1.0.2 --------------------------------------------------------------
    "a brigandine of cloth over riveted plates",
    "lamellar of laced leather plates", "a knee-length mail hauberk",
    "a jack of plates", "a coat sewn with overlapping tin scraps",
    "a cuirass of stitched turtle shell", "a mail vest green with age",
    "a corselet of woven willow withies",
    "a scale shirt of hammered fish-scale bronze",
    "a breastplate chased with an Abbey leaf",
    "mismatched half-armour taken off three dead beasts",
    "a hide coat sewn with bone plates",
    "a rusted mail hood and shoulders", "a war-harness of studded straps",
    "plate greaves and a plain cuirass",
    "an ill-fitting suit taken off a bigger beast",
    "a burnished bronze breastplate", "blackened splint armour",
    "a padded arming coat", "ring-sewn leather",
    "a hardened clay-and-hide vest", "a shoulder-guard of layered bark",
    "a corselet of dark green enamelled scales",
    "a chest-plate beaten flat and left unpolished",
    "a mail shirt worn under a plain tunic",
    "a great plate harness sized for a badger",
    # -- 1.8.0 additions --
    "a laminated cuirass of lacquered hide strips",
    "a mirror-plate harness of four polished discs",
    "a mail byrnie with a gilded collar",
    "a corselet of overlapping iron leaves",
    "a sea-raider's cuirass crusted with barnacles",
    "a cuirass of hammered copper gone green",
    "a full harness of fluted plate",
    "a moulded bronze cuirass",
    "a coat of horn scales sewn to leather",
    "a splinted hauberk with plate shoulders",
    "a coat of layered hardened-leather scales",
    "an officer's gorget and polished breastplate",
    "a rusted breast-and-back strapped at the sides",
    "a coat of plates riveted inside heavy cloth",
    "a quilted linen aketon",
    "a buff-leather war-coat",
    "a vest of knotted rope",
    "a cuirass of woven rushes and pitch",
    "an eelskin jerkin",
    "a jerkin sewn with river-mussel shells",
    "a vest of layered sailcloth stiffened with tar",
    "a single pauldron and vambrace on the sword arm",
    "a corselet of plaited leather thongs",
    "a fleece-lined hide war-coat",
    "a breastplate of carved driftwood",
    "a gorget and a pair of leather spaulders",
)

SHIELDS: tuple[str, ...] = (
    "no shield", "a small round buckler", "a woven willow shield",
    "an iron-rimmed round shield", "a battered kite shield",
    "a scavenged plank shield",
    "a bark targe", "a shield painted with a clan device",
    "a heavy oaken shield studded with nails", "a wicker parrying shield",
    "a shield split and bound with wire", "a bronze-faced round shield",
    "a shield made from a barrel lid",
    # -- 1.0.2 --------------------------------------------------------------
    "a leaf-shaped targe", "a shield of woven reed and hide",
    "a great tower shield of lashed planks",
    "a small buckler of hammered tin",
    "a shield faced with a beast's skull",
    "a heater shield painted with an Abbey leaf",
    "a black shield with a red eye daubed on",
    "a shield of layered bark and pitch",
    "a warped shield mended with tar", "a hide-covered war-shield",
    "a shield of turtle shell", "a plundered shield of foreign make",
    "a shield hung with knotted clan cords",
    # -- 1.8.0 additions --
    "a round limewood shield with an iron boss",
    "a crescent shield of hide on a wicker frame",
    "a tall pavise propped on a spike",
    "a spiked fist-buckler",
    "a coracle carried as a shield",
    "a shield of riveted copper gone green",
    "a long oval shield of painted hide",
    "a driftwood shield bound in rope",
    "a shield rimmed with pike teeth",
    "a cauldron lid gripped by its handle",
)

CARRIED_ITEMS: tuple[str, ...] = (
    "nothing in paw", "a lantern", "a pilgrim staff", "a rolled scroll",
    "a wooden bowl", "a flagon of October Ale", "a candied chestnut",
    "a bunch of herbs", "a coil of rope", "a fishing net", "a hand drum",
    "a bundle of arrows", "a sack of plunder", "a cracked ship's bell",
    "a lit torch", "a wheel of cheese", "a clay jar stoppered with wax",
    "a bound chronicle", "a bird's egg cupped in both paws",
    "a knotted tally-cord", "a hunk of bread and a wedge of cheese",
    "a small caged cricket", "a fishing spear", "a wooden practice sword",
    "a basket of hazelnuts", "a smoking taper", "a folded map of hide",
)

# ---------------------------------------------------------------------------
# Adornment group
# ---------------------------------------------------------------------------

MEDALLIONS: tuple[str, ...] = (
    "no medallion", "a plain pewter medallion", "an Abbey medallion on a thong",
    "a warrior's engraved medal", "a carved wooden pendant",
    "a pierced coin on a cord", "a shell strung on sinew",
    "a heavy gold locket, plainly stolen",
    "a bronze torc at the throat", "a badge of office on a chain",
    "an amber bead on a leather cord", "a flat river stone drilled and hung",
    "a boar's tooth on a thong", "a silver crescent pendant",
    "a tarnished medal won long ago", "a clan token of plaited hair",
    "a tiny iron key worn at the neck", "a pendant of green sea-glass",
)

EAR_RINGS: tuple[str, ...] = (
    "no ear-rings", "a single brass ear-ring", "a row of brass rings in one ear",
    "heavy gold hoops", "a bone toggle through the ear",
    "a thin silver ring", "notched rings marking kills",
    "a dangling feather on a wire", "a pair of small copper hoops",
    "an ear-cuff of hammered bronze", "a single pearl drop",
    "rings enough to weigh the ear down", "a red bead on a hook",
)

ARM_RINGS: tuple[str, ...] = (
    "no arm-ring", "a plain copper arm-ring", "a broad bronze armlet",
    "twisted silver wire at the wrist", "a leather bracer",
    "a bracer of scavenged coins",
    "a wide cuff of studded hide", "a band of plaited grass at the elbow",
    "an iron manacle never struck off", "a coiled serpent armlet",
    "bracers scored with tally-marks", "a beaded wrist-cord",
    "a splint-bracer of bound withies",
)

TAIL_RINGS: tuple[str, ...] = (
    "no tail-ring", "a brass ring on the tail", "a beaded tail-braid",
    "a bone ring at the tail-tip", "cord bindings along the tail",
    "a silver band near the root of the tail", "a tail bound in dyed thread",
    "small bells knotted into the tail", "a copper spiral down the tail",
    "a leather sheath on the tail-tip", "clan beads worked into the brush",
)

CHARMS: tuple[str, ...] = (
    "no charm", "a bundle of dried herbs at the belt", "a rat-skull fetish",
    "a knotted luck-cord", "a smooth river stone on a thong",
    "a sprig of rowan pinned at the breast", "a string of small bones",
    "a seer's rattle",
    "a dried adder's head on a cord", "a pouch of grave-earth",
    "a lock of another beast's fur", "a hare's foot worn smooth",
    "a bundle of gull feathers", "a wax seal hung on a ribbon",
    "a corn dolly tucked in the belt", "a shard of mirror on a thong",
    "a tiny carved figure of Martin", "a knot of red thread at the wrist",
)

PIERCINGS: tuple[str, ...] = (
    "no piercings", "a nose ring", "a pierced lip", "studs along one ear",
    "a bone pin through the ear",
    "a ring through the septum", "a row of studs along the brow",
    "a thorn worn through the ear-tip", "a heavy nose-stud of bronze",
    "twin rings at the lower lip", "a pierced and ringed nostril",
)

# ---------------------------------------------------------------------------
# Setting & Shot group
# ---------------------------------------------------------------------------

#: Locations, grouped into families because ``location`` is a family-weighted
#: field: without the split, the Abbey's forty rooms would swamp the eight
#: Salamandastron ones and every third character would be standing in a kitchen.
LOCATION_FAMILIES: "OrderedDict[str, dict]" = OrderedDict([
    ("Abbey interior", {"weight": 5, "variants": [
        "the Great Hall of Redwall Abbey",
        "Cavern Hole, warm with firelight",
        "the Abbey kitchens amid steam and copper",
        "the Abbey infirmary with its rows of herb jars",
        "the gatehouse study, buried in scrolls",
        "the Abbey wine cellars",
        "the long dormitory under the rafters",
        "the belfry beneath the Joseph Bell",
        "the Abbey library",
        "the tapestry alcove before Martin's likeness",
        "the refectory at the long trestle tables",
        "a spiral stair inside the Abbey wall",
        "the cellarer's store among the barrels",
        "a narrow Abbey corridor by candlelight",
        "the Abbey scullery, knee-deep in pots",
        "a storeroom hung with drying herbs",
        "the Abbey bathhouse, steam on the stone",
        "the schoolroom where the Dibbuns are taught",
        "a shuttered cell above the gate",
        "the undercroft, cold and vaulted",
        "the Abbey bakehouse at first light",
    ]}),
    ("Abbey grounds", {"weight": 5, "variants": [
        "the north rampart walltop of Redwall",
        "the Abbey orchard in full leaf",
        "the Abbey pond, still and green",
        "the vegetable beds behind the Abbey",
        "the great front gates of Redwall",
        "the Abbey lawns",
        "the strawberry patch",
        "the beehives at the orchard edge",
        "the herb garden",
        "the Abbey graveyard under the yews",
        "the walltop steps",
        "the gatehouse doorway",
        "the orchard in blossom, petals everywhere",
        "the well in the Abbey yard",
        "the south wallgate, half open",
        "the compost heaps behind the kitchens",
        "the Abbey pond frozen hard",
        "a corner of the lawn set for a feast",
        "the walltop in driving rain",
    ]}),
    ("Mossflower Wood", {"weight": 6, "variants": [
        "a sunlit clearing in Mossflower Wood",
        "a deep beech grove",
        "the path through Mossflower, rutted and green",
        "a ditch beside the woodland path",
        "a stream ford under alders",
        "a fallen oak thick with moss",
        "a bramble tunnel",
        "the edge of the wood where the fields begin",
        "a badger's abandoned hollow",
        "a squirrel drey high in the canopy",
        "a mole tunnel mouth in a bank",
        "a hazel thicket",
        "a fern hollow",
        "the woods after rain, everything dripping",
        "a clearing ringed with standing stones",
        "a charcoal burner's clearing",
        "an ancient hollow yew",
        "a woodland pool ringed with kingcups",
        "a deer track through bracken",
        "the wood in deep snow",
        "a lightning-split ash",
        "a bank of primroses in early spring",
        "a tangle of blackthorn in flower",
        "the canopy walkway between two oaks",
        "a woodcutter's abandoned hut",
    ]}),
    ("River and marsh", {"weight": 4, "variants": [
        "the bank of the River Moss",
        "a reed bed at the water's edge",
        "a log raft on slow water",
        "a weir with white water below",
        "the marshes, flat and misted",
        "a willow leaning over the current",
        "a shingle bar mid-river",
        "an otter holt entrance below the bank",
        "a rope ferry crossing",
        "the Great Inland Lake at dusk",
        "a stone millrace",
        "a flooded water-meadow",
        "a heron's pool at dawn",
        "the riverbank in spate, brown and roaring",
        "a fish trap staked in the shallows",
        "a punt drawn up in the reeds",
    ]}),
    ("Salamandastron", {"weight": 3, "variants": [
        "the forge deep inside Salamandastron",
        "the Badger Lord's chamber",
        "a corridor cut through the mountain rock",
        "the Long Patrol barracks",
        "the mountain's western gallery above the sea",
        "the armoury, racked with spears",
        "the mess hall at Salamandastron",
        "the mountain's outer steps",
        "the mountain's beacon platform",
        "a store cut deep in the rock",
        "the great map chamber",
        "a narrow stair down to the sea gate",
        "the mountain infirmary",
    ]}),
    ("Shore and sea", {"weight": 4, "variants": [
        "the tideline below Salamandastron",
        "high dunes with the marram blowing",
        "a beached longboat, ribs to the sky",
        "the deck of a corsair ship",
        "a rocky cove at low tide",
        "a sea cave with the swell booming",
        "a shingle beach under grey cloud",
        "the rail of a ship at open sea",
        "a wrecked hull half-buried in sand",
        "a cliff path above the breakers",
        "a tidal pool crowded with anemones",
        "the shore under a hard frost",
        "a rope-and-plank jetty",
        "a corsair ship's crowded hold",
        "a bonfire on the sand at night",
        "the strand littered with driftwood",
    ]}),
    ("Ruins and vermin ground", {"weight": 4, "variants": [
        "the ruined nave of St. Ninian's church",
        "the broken walls of Kotir",
        "a vermin camp of hide tents",
        "a warlord's tent hung with trophies",
        "a slave pit dug into clay",
        "a rough stockade of sharpened stakes",
        "a burnt-out farmstead",
        "the ruins of Loamhedge",
        "a cave mouth stinking of smoke",
        "a gibbet at a crossroads",
        "a collapsed tower half swallowed by ivy",
        "a torch-lit tunnel under a fortress",
        "a horde's cookfire ringed with stolen pots",
        "a pit fighting ring scraped in the dirt",
        "a watchtower of lashed timber",
        "an abandoned quarry",
    ]}),
    ("Wild country", {"weight": 4, "variants": [
        "the Western Plains under open sky",
        "a Northlands moor, heather to the horizon",
        "a snowbound pass",
        "a chalk escarpment above the flatlands",
        "a lonely stone bridge",
        "an old drove road",
        "a frozen tarn",
        "a hillside of gorse in flower",
        "a bare ridge with the wind up",
        "a scrubby heath at dusk",
        "a lonely standing stone on the downs",
        "a dry riverbed in high summer",
        "a rope bridge over a gorge",
        "a pine forest, dark and silent",
        "a peat bog with the mist lying low",
        "a cliff-top with gulls wheeling below",
    ]}),
])

#: Era places (``data/eras.py``) join as families of their own, after the
#: Redwall ones, so family-weighted picking and the Scene Sheet both see them.
ERA_INDOOR_LOCATIONS: list[str] = []
for _era_families in era_additions("location_families"):
    for _family_name, _family in _era_families.items():
        LOCATION_FAMILIES[_family_name] = {
            "weight": _family["weight"], "variants": list(_family["variants"])}
        if _family["indoor"]:
            ERA_INDOOR_LOCATIONS += _family["variants"]

#: Flat view of every location, in family order.
LOCATIONS: tuple[str, ...] = tuple(
    v for fam in LOCATION_FAMILIES.values() for v in fam["variants"]
)

#: Locations that read as interiors. Feeds the ``location_setting`` control and
#: the location x lighting coherence rules — no open-sky sunlight in a cellar.
INDOOR_LOCATIONS: frozenset[str] = frozenset(
    LOCATION_FAMILIES["Abbey interior"]["variants"]
    + LOCATION_FAMILIES["Salamandastron"]["variants"]
    + ["a warlord's tent hung with trophies", "a cave mouth stinking of smoke",
       "the ruined nave of St. Ninian's church", "a sea cave with the swell booming"]
    + ERA_INDOOR_LOCATIONS
)

OUTDOOR_LOCATIONS: frozenset[str] = frozenset(LOCATIONS) - INDOOR_LOCATIONS

#: The "studio backdrop" equivalent. The control is worth keeping — a plain
#: ground is genuinely useful for a reference sheet — but a photographic
#: cyclorama is not a Redwall object, so these are plain surfaces instead.
STUDIO_BACKDROPS: tuple[str, ...] = (
    "a plain limewashed wall",
    "an undyed linen backdrop",
    "a plain dark ground",
    "a bare stone wall",
    "a plain parchment-coloured ground",
)

#: The full ``location`` option pool. Backdrops are appended rather than folded
#: into a family: they are reachable only through the ``location_setting``
#: control, so giving them a family would put them in the random rotation.
#: ``tests/validate_data.py`` asserts STUDIO_BACKDROPS is a subset of this.
LOCATION_OPTIONS: tuple[str, ...] = LOCATIONS + STUDIO_BACKDROPS

#: Lighting, minus the human pack's nine modern entries (neon, club strobe,
#: fluorescent, LED and friends) and plus the firelight the Abbey runs on.
LIGHTING_FAMILIES: "OrderedDict[str, dict]" = OrderedDict([
    ("Daylight", {"weight": 5, "variants": [
        "golden hour sunlight", "late afternoon warm sunlight", "soft morning light",
        "harsh overhead midday sun", "overcast diffused daylight",
        "hazy overcast winter light", "sun rays through broken cloud cover",
        "dappled sunlight through forest canopy", "snow-reflected daylight",
        "soft overcast golden light", "diffused skylight from above",
    ]}),
    ("Edge of day", {"weight": 3, "variants": [
        "blue hour twilight", "pre-dawn darkness with ambient glow",
        "rim lighting from a setting sun", "moonlight with cool blue tones",
        "backlit against a bright doorway", "dramatic stormy sky light",
    ]}),
    ("Fire and flame", {"weight": 4, "variants": [
        "warm candlelight", "flickering firelight from a hearth",
        "guttering torchlight", "warm lantern light", "rushlight glow",
        "the red glare of a forge", "fire and flame warm flicker",
        "a single candle held close",
    ]}),
    ("Shaped light", {"weight": 3, "variants": [
        "soft window light from the side", "light through a narrow window slit",
        "light through stained glass casting colours",
        "low key moody single light source", "dramatic chiaroscuro side lighting",
        "high key bright even lighting", "harsh angled light casting long hard shadows",
        "fog-diffused half-light",
    ]}),
])

for _era_families in era_additions("lighting_families"):
    for _family_name, _family in _era_families.items():
        LIGHTING_FAMILIES[_family_name] = {
            "weight": _family["weight"], "variants": list(_family["variants"])}

LIGHTING: tuple[str, ...] = tuple(
    v for fam in LIGHTING_FAMILIES.values() for v in fam["variants"]
)

#: Poses. Every value must complete "{subject} is {pose}" — the grammar rule the
#: existing ``PoseGrammarTests`` pins, carried over unchanged.
POSE_FAMILIES: "OrderedDict[str, dict]" = OrderedDict([
    ("Standing", {"weight": 4, "variants": [
        "standing squarely, paws at the sides", "standing with the head turned aside",
        "standing at ease", "standing with the chin lifted",
        "standing braced against the wind", "standing with one paw on a hip",
    ]}),
    ("Martial", {"weight": 4, "variants": [
        "raising a weapon overhead", "standing on guard",
        "lunging with the blade extended", "shielding the face with one arm",
        "drawing a weapon", "planting a weapon point-down and leaning on it",
        "roaring a warcry", "crouched and ready to spring",
    ]}),
    ("At rest", {"weight": 3, "variants": [
        "seated on a bench", "seated cross-legged on the floor",
        "leaning against a doorframe", "kneeling",
        "seated with the elbows on the knees", "sprawled comfortably",
    ]}),
    ("Working", {"weight": 3, "variants": [
        "carrying a load on one shoulder", "reaching up to a shelf",
        "stirring a pot", "digging", "hauling on a rope", "writing at a desk",
        "tending a fire",
    ]}),
    ("Moving", {"weight": 3, "variants": [
        "striding forward", "running flat out", "climbing a rope",
        "wading through shallow water", "creeping low and silent",
        "turning sharply as if called",
    ]}),
    ("Expressive", {"weight": 2, "variants": [
        "laughing with the head thrown back", "pointing off into the distance",
        "raising a flagon in salute", "beckoning",
        "folding the arms and glaring", "bowing low",
    ]}),
])

POSES: tuple[str, ...] = tuple(
    v for fam in POSE_FAMILIES.values() for v in fam["variants"]
)

#: Poses that need something a costume may have taken away. Same mechanism as
#: the human pack's hair/garment/hand gates, retargeted.
HAND_OCCUPIED_POSES: frozenset[str] = frozenset({
    "raising a weapon overhead", "lunging with the blade extended", "drawing a weapon",
    "planting a weapon point-down and leaning on it", "carrying a load on one shoulder",
    "stirring a pot", "hauling on a rope", "writing at a desk", "climbing a rope",
    "raising a flagon in salute", "tending a fire", "pointing off into the distance",
    "beckoning",
})

#: Poses that require a weapon actually being carried.
WEAPON_DEPENDENT_POSES: frozenset[str] = frozenset({
    "raising a weapon overhead", "lunging with the blade extended", "drawing a weapon",
    "planting a weapon point-down and leaning on it",
})

#: Poses that need furniture or a fixture the location must supply.
FURNITURE_DEPENDENT_POSES: frozenset[str] = frozenset({
    "seated on a bench", "leaning against a doorframe", "reaching up to a shelf",
    "stirring a pot", "writing at a desk", "tending a fire", "climbing a rope",
})

#: Poses that show the face, so a full mask makes them read oddly.
FACE_DEPENDENT_POSES: frozenset[str] = frozenset({
    "laughing with the head thrown back", "roaring a warcry", "folding the arms and glaring",
})

EXPRESSIONS: tuple[str, ...] = (
    "neutral", "level and unhurried", "a warm smile", "a broad grin",
    "laughing", "solemn", "stern", "fierce", "wary", "sly", "kindly",
    "weary", "determined", "startled", "curious", "grim", "smug",
    "mournful", "gentle", "cold and appraising", "wide-eyed", "scowling",
)

MOODS: tuple[str, ...] = (
    "cheerful", "sorrowful", "mysterious", "self-assured", "dreamy", "tense",
    "tranquil", "carefree", "intense", "joyful", "lighthearted", "somber",
    "grim", "peaceful", "fierce", "triumphant", "enigmatic", "moody",
    "nostalgic", "restless", "foreboding", "hushed", "commanding", "uncanny",
)

SEASONS: tuple[str, ...] = ("spring", "summer", "autumn", "winter")

#: Camera vocabulary is domain-neutral and survives the pivot verbatim.
#: How the finished image is laid out. A CONTROL, not a described trait -- see
#: the `render_layout` note in nodes/identity_forge.py. "Turnaround sheet"
#: replaces the entire Setting & Shot tail rather than adding to it.
RENDER_LAYOUTS: tuple[str, ...] = ("Single image", "Turnaround sheet")

SHOT_TYPES: tuple[str, ...] = (
    "extreme close-up on the face", "close-up portrait", "medium close-up from the chest up",
    "medium shot from the waist up", "full body shot",
    "full body shot with environment visible", "wide shot with subject at center",
    "wide shot with subject off-center", "extreme wide establishing shot",
    "straight-on eye level", "slightly above eye level", "high angle looking down",
    "steep overhead bird's-eye view", "low angle looking up", "worm's-eye view from ground",
    "slight Dutch angle", "three-quarter angle facing left", "three-quarter angle facing right",
    "side profile", "from slightly behind and to the side", "view from directly behind",
    "telephoto compressed perspective",
)

COMPOSITIONS: tuple[str, ...] = (
    "the subject on a rule-of-thirds line",
    "centered symmetry",
    "the subject small against open negative space",
    "a tight crop and little headroom",
    "leading lines drawing the eye to the subject",
    "a low horizon line and open sky above",
    "a high horizon line and a sliver of sky",
    "the subject filling most of the frame",
)

#: Shots too wide to read a tiny beast, and too tight to show a towering one.
#: Feeds the scale-coherence pool filter.
SHOTS_TOO_WIDE_FOR_TINY: frozenset[str] = frozenset({
    "extreme wide establishing shot", "wide shot with subject at center",
    "wide shot with subject off-center", "steep overhead bird's-eye view",
})

SCALE_SHOWING_SHOTS: frozenset[str] = frozenset({
    "full body shot", "full body shot with environment visible",
    "wide shot with subject at center", "wide shot with subject off-center",
    "low angle looking up", "worm's-eye view from ground",
    "extreme wide establishing shot",
})


# ---------------------------------------------------------------------------
# Identity extras (1.0.1)
# ---------------------------------------------------------------------------

#: The layer worn OVER the garb. A garment phrase describes one layer only, so
#: without this a tabard or a working apron could not be expressed at all.
SURCOATS: tuple[str, ...] = (
    "no over-layer", "a plain working apron", "a leather smith's apron",
    "a heraldic tabard", "a sleeveless surcoat", "a knotted shawl",
    "a fleece over-vest", "a quilted jerkin worn open",
    "a tabard bearing a clan device", "a stained cook's apron",
    "a short poncho of oiled hide", "a mantle of overlapping leaves",
    "a sash-cloth worn across one shoulder", "a ragged over-tunic",
    "a herald's parti-coloured tabard", "an infirmary apron hung with pouches",
    # -- 1.7.0 additions --
    "a fisher's oilskin over-smock",
    "a flour-sack apron",
    "a quilted winter waistcoat",
    "a plaid over-wrap pinned at the chest",
    "a hide jerkin sewn with pockets",
    "a long sleeveless coat of patchwork",
)

#: What rides on the back. Changes a silhouette more than most face fields do.
BACK_CARRIED: tuple[str, ...] = (
    "nothing on the back", "a quiver of arrows", "a laden travelling pack",
    "a rolled bedroll", "a slung round shield", "a bundle of javelins",
    "a coil of climbing rope", "a wicker creel", "a battered lute",
    "a clan banner on a short pole", "a sheathed longsword across the back",
    "a bulging herb-satchel", "a woven basket of provisions",
    "a bound sheaf of scrolls", "a slung war-horn", "a small keg roped on",
    "a folded net", "a pilgrim's shell-marked scrip",
)

#: The clan or office token. Redwall runs on allegiance and nothing else in the
#: pack showed it at a glance.
BADGES: tuple[str, ...] = (
    "no badge", "an Abbey leaf-and-bell badge", "a Long Patrol shoulder flash",
    "a Guosim clan knot", "a holt-mark burned into a leather tag",
    "a Salamandastron flame token", "a horde captain's iron sigil",
    "a corsair crew's brand", "a Juska tribe cord of dyed beads",
    "a Foremole's badge of office", "a Recorder's quill pinned at the breast",
    "a champion's oak-leaf clasp", "a slave-master's tally ring",
    "a Sparra feather-token", "a mole crew's dig-mark",
    "a plain wooden pilgrim token",
)

#: Forearm and paw bindings, distinct from `pawwear`, which is feet. Half the
#: fighters in the books are described with their paws bound.
PAWWRAPS: tuple[str, ...] = (
    "no paw wraps", "linen strips bound to the wrist",
    "oiled leather forearm wraps", "hide bracers laced tight",
    "cord wound from paw to elbow", "fingerless mitts of coarse wool",
    "wraps stiff with dried blood", "clean white bandaging on one paw",
    "braided grass cords at both wrists", "tar-blackened rope wraps",
    "studded leather paw-guards", "wraps of dyed clan cloth",
    # -- 1.7.0 additions --
    "knitted wrist-warmers",
    "wraps of waxed fishing line",
    "long gauntlets of soft hide",
    "cuffs of clan plaid",
)

# ---------------------------------------------------------------------------
# Costume wildcard slots (replaces data/templates.py COSTUME_SLOTS)
# ---------------------------------------------------------------------------

#: Wildcard pools for slotted role costumes. The human pack's neon, denim,
#: team-colour and medical-scrub pools are gone; what replaces them is what a
#: Redwall dyer could actually produce plus what a corsair could actually steal.
COSTUME_SLOTS: dict[str, list[str]] = {
    "color": ["moss green", "forest green", "russet", "chestnut brown", "ochre",
              "rust red", "deep red", "woad blue", "charcoal", "cream", "undyed",
              "mustard", "plum", "slate grey"],
    "dark_color": ["black", "charcoal", "midnight blue", "deep brown", "blood red",
                   "sooty grey", "dark green"],
    "earth_tone": ["moss green", "russet brown", "tan", "olive", "ochre",
                   "forest green", "bark brown", "fawn", "clay red"],
    "abbey_color": ["moss green", "russet", "undyed cream", "soft brown",
                    "dark green", "oatmeal"],
    "plunder_color": ["gold-shot crimson", "stolen purple", "sea-green silk",
                      "tarnished gold", "peacock blue", "bright saffron"],
    "metal": ["gold", "silver", "bronze", "brass", "copper", "blackened steel",
              "pewter", "burnished iron"],
    "gem": ["emerald", "ruby", "amber", "jet", "river pearl", "moonstone",
            "garnet", "amethyst"],
    "fabric": ["homespun", "coarse wool", "linen", "quilted wool", "felted wool",
               "sailcloth", "tanned hide"],
    "fine_fabric": ["silk", "velvet", "brocade", "damask", "fine linen"],
    "fur": ["fox fur", "wolf pelt", "shaggy hide", "white winter fur", "otter pelt"],
    "flower": ["rose", "primrose", "bluebell", "dog rose", "meadowsweet",
               "rowan sprig", "heather"],
    "accent": ["gold thread", "silver wire", "clan embroidery", "polished studs",
               "carved bone toggles", "knotwork stitching"],
    "warpaint": ["ochre", "chalk white", "soot black", "blood red", "woad blue"],
}


# ---------------------------------------------------------------------------
# Era values (data/eras.py)
# ---------------------------------------------------------------------------
# Appended to the flat pools last of all, so nothing above that is derived from
# a Redwall pool (the weapon families, the pose gates) ever sees an era value.
CLOAKS += era_pool_values("cloak")
HEADGEAR += era_pool_values("headgear")
PAWWEAR += era_pool_values("pawwear")
GIRDLES += era_pool_values("girdle")
SURCOATS += era_pool_values("surcoat")
PAWWRAPS += era_pool_values("pawwraps")
WEAPONS += era_pool_values("weapon")
SIDEARMS += era_pool_values("sidearm")
ARMOUR += era_pool_values("armour")
SHIELDS += era_pool_values("shield")
CARRIED_ITEMS += era_pool_values("carried_item")
BACK_CARRIED += era_pool_values("back_carried")
MEDALLIONS += era_pool_values("medallion")
EAR_RINGS += era_pool_values("ear_rings")
ARM_RINGS += era_pool_values("arm_ring")
TAIL_RINGS += era_pool_values("tail_ring")
CHARMS += era_pool_values("charm")
PIERCINGS += era_pool_values("piercings")
BADGES += era_pool_values("badge")
