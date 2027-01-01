"""Eras: the same beasts in another period's clothes, gear and places.

The ``era`` control on the main node defaults to :data:`ERA_DEFAULT`, under
which nothing in this file is ever drawn, so every seed rolls exactly what it
rolled before eras existed.

**How an era works.** Each era owns a set of values per field. They are appended
to the ordinary option pools (``data/redwall_pools.py`` does that), so they are
real dropdown values and can be locked like any other. The engine's pool builder
then filters by era *before* drawing:

* under the default era, every era-owned value is removed, leaving the pool as
  it was;
* under another era, a field the era names keeps only that era's own values,
  the older values it lists under ``shared``, and the field's "absent" value
  (``no cloak``); a field the era does not name is left alone.

An empty tuple under ``pools`` means "nothing of this kind in this era": the
field resolves to its absent value (no shields in the 1930s).

**Adding an era** is one more entry in :data:`ERAS`, with the same keys. Append
it after the existing ones: the order feeds the dropdown order of every field.

This module imports nothing from the pack, so the pools can import it.
"""
from __future__ import annotations

from collections import OrderedDict

#: The control's default. Not an entry in :data:`ERAS`: it is the absence of one.
ERA_DEFAULT = "Redwall"
#: Control value that picks an era per seed, the default included. Not
#: "Random": that word is the field widgets' reserved sentinel and the
#: validator rejects it in any pool.
ERA_RANDOM = "Any era"

_1930S_GARB: "OrderedDict[str, dict[str, tuple[str, ...]]]" = OrderedDict([
    ("1930s three-piece suit", {
        "female": ("tailored skirt suit with a nipped waist",
                   "fitted jacket over a long bias-cut skirt"),
        "male": ("three-piece suit with wide lapels",
                 "double-breasted suit with a folded pocket square"),
        "unisex": ("well-cut 1930s three-piece suit",
                   "business suit worn shiny at the elbows",
                   "sober office suit with a stiff collar and tie",
                   "suit a size too generous, neatly pressed",
                   "chalk-striped suit with a watch pocket",
                   "travelling suit creased from a long train ride"),
    }),
    ("1930s evening dress", {
        "female": ("floor-length bias-cut satin evening gown",
                   "backless evening gown with a beaded bodice"),
        "male": ("tailcoat, starched shirt front and bow tie",
                 "dinner jacket with satin lapels and a bow tie"),
        "unisex": ("formal 1930s evening dress",
                   "evening clothes with a flower in the buttonhole",
                   "supper-club finery, a little crumpled by midnight",
                   "opera-night evening dress",
                   "evening dress hired for the night and not quite fitting",
                   "immaculate evening clothes with mother-of-pearl studs"),
    }),
    ("1930s gangster pinstripes", {
        "female": ("pinstriped skirt suit with sharp padded shoulders",
                   "slinky dress under a pinstriped jacket"),
        "male": ("wide-shouldered pinstriped suit and a loud silk tie",
                 "double-breasted pinstriped suit with a carnation"),
        "unisex": ("flashy 1930s pinstriped suit",
                   "mobster's suit cut wide at the shoulder",
                   "pinstriped suit with a bulge under one arm",
                   "expensive suit worn with a silk shirt and a loud tie",
                   "racketeer's suit with a diamond tie-pin",
                   "loud striped suit that cost someone else a month's wages"),
    }),
    ("1930s detective's plainclothes", {
        "female": ("plain skirt suit and a sensible blouse",
                   "rumpled blouse and a long plain skirt"),
        "male": ("rumpled suit with the tie pulled loose",
                 "shirtsleeves, loosened tie and suit trousers"),
        "unisex": ("private eye's rumpled 1930s suit",
                   "cheap suit slept in at the office",
                   "plain suit with a notebook in the breast pocket",
                   "shabby suit with frayed cuffs and a crooked tie",
                   "working detective's plainclothes",
                   "creased suit smelling of stale coffee"),
    }),
    ("1930s working overalls", {
        "female": ("bib overalls over a rolled-sleeve work shirt",
                   "factory smock over a plain cotton dress"),
        "male": ("bib overalls over a collarless shirt",
                 "work shirt with rolled sleeves and heavy trousers"),
        "unisex": ("1930s factory overalls",
                   "dockworker's overalls stiff with grease",
                   "patched overalls over a vest",
                   "work clothes dusted with coal",
                   "faded overalls with a rule pocket on the leg",
                   "foundry clothes scorched at the cuffs"),
    }),
    ("1930s farmhand denims", {
        "female": ("faded cotton print dress, mended at the hem",
                   "feed-sack dress with a worn pinafore front"),
        "male": ("faded denim dungarees and a work shirt",
                 "patched denim trousers and a collarless shirt"),
        "unisex": ("dust-bowl farm clothes",
                   "sun-bleached denim dungarees",
                   "work shirt and denims pale with road dust",
                   "threadbare farm clothes patched at both knees",
                   "denims held up with one working strap",
                   "hand-me-down farm clothes washed thin"),
    }),
    ("1930s newsboy knits", {
        "female": ("knitted jumper over a pleated skirt",
                   "darned cardigan over a cotton frock"),
        "male": ("knitted pullover and knee breeches",
                 "shirt, braces and knickerbockers"),
        "unisex": ("1930s street urchin's knits",
                   "darned jumper and short trousers",
                   "paper-seller's hand-me-down woollens",
                   "patched knickerbockers and a knitted vest",
                   "outgrown jumper with the elbows out",
                   "shirt two sizes too big with the sleeves rolled"),
    }),
    ("1930s aviator's flying kit", {
        "female": ("leather flying jacket over jodhpurs",
                   "one-piece flying suit zipped to the chin"),
        "male": ("leather flying jacket over wool breeches",
                 "one-piece flying suit with map pockets"),
        "unisex": ("1930s aviator's flying suit",
                   "sheepskin-lined flying jacket and breeches",
                   "oil-spotted flying suit with a silk scarf",
                   "barnstormer's leathers",
                   "flying kit with a map stuffed in the knee pocket",
                   "weather-cracked leather flying jacket and whipcord breeches"),
    }),
    ("1930s motoring tweeds", {
        "female": ("tweed skirt suit with a fitted jacket",
                   "belted tweed jacket over a calf-length skirt"),
        "male": ("tweed jacket and plus-fours",
                 "Norfolk jacket with knee breeches"),
        "unisex": ("1930s country tweeds",
                   "heavy tweed suit smelling of petrol and dog",
                   "shooting tweeds with leather elbow patches",
                   "weekend tweeds worn for the open road",
                   "hairy tweed suit in a loud check",
                   "well-worn tweeds with a driving scarf"),
    }),
    ("1930s Sunday best", {
        "female": ("floral tea dress with a lace collar",
                   "print day dress with puffed sleeves and a cardigan"),
        "male": ("best suit, brushed and a little too tight",
                 "pressed shirt, knitted tie and a sleeveless pullover"),
        "unisex": ("1930s Sunday best",
                   "churchgoing clothes kept for once a week",
                   "best clothes, carefully mended",
                   "neat day clothes with a starched collar",
                   "respectable clothes smelling of mothballs",
                   "good clothes saved for weddings and funerals"),
    }),
    ("1930s jazz club glad rags", {
        "female": ("sequinned gown cut low at the back",
                   "fringed satin dress made for dancing"),
        "male": ("shawl-collared dinner jacket and dress trousers",
                 "wide-legged suit with a bold tie and a gardenia"),
        "unisex": ("1930s nightclub stage clothes",
                   "bandleader's sharp suit with satin stripes",
                   "glittering stage clothes under a spotlight",
                   "dance-hall finery damp from the floor",
                   "show clothes sewn with sequins",
                   "musician's suit with the collar undone"),
    }),
    ("1930s police uniform", {
        "female": ("police tunic with a long serge skirt",
                   "matron's uniform tunic buttoned to the throat"),
        "male": ("police tunic with brass buttons and serge trousers",
                 "beat constable's high-collared tunic"),
        "unisex": ("1930s police uniform",
                   "patrol uniform with a whistle chain at the breast",
                   "serge uniform tunic with a numbered collar",
                   "uniform pressed sharp enough to cut",
                   "rain-darkened constable's uniform",
                   "desk sergeant's uniform with worn cuffs"),
    }),
    ("1930s mechanic's boiler suit", {
        "female": ("boiler suit with the sleeves tied at the waist",
                   "oil-stained coveralls over a cotton vest"),
        "male": ("boiler suit unbuttoned to the chest",
                 "oil-stained coveralls with a rag in the pocket"),
        "unisex": ("1930s mechanic's boiler suit",
                   "garage coveralls oily to the elbow",
                   "boiler suit with a name stitched on the breast",
                   "grease-stiff coveralls",
                   "coveralls with a spanner in every pocket",
                   "boiler suit patched at the knees"),
    }),
    ("1930s sports flannels", {
        "female": ("pleated tennis dress and a knitted cardigan",
                   "wide-legged beach pyjamas and a striped top"),
        "male": ("cricket flannels and a cable-knit sweater",
                 "striped blazer over flannel trousers"),
        "unisex": ("1930s sports flannels",
                   "tennis flannels and an open-necked shirt",
                   "golfing plus-fours and a patterned pullover",
                   "boating blazer and flannel trousers",
                   "club sweater draped over the shoulders, flannels below",
                   "seaside clothes with a striped jersey"),
    }),
    ("1930s explorer's khakis", {
        "female": ("khaki shirt and a divided riding skirt",
                   "safari jacket over jodhpurs"),
        "male": ("khaki bush shirt and shorts",
                 "safari jacket over drill trousers"),
        "unisex": ("1930s expedition khakis",
                   "sweat-stained bush shirt and drill breeches",
                   "khaki drill suit with four bellows pockets",
                   "expedition clothes bleached by a long season out",
                   "bush jacket with cartridge loops at the chest",
                   "dusty khakis with a neckerchief"),
    }),
    ("1930s hobo's hand-me-downs", {
        "female": ("two thin dresses worn one over the other",
                   "man's jacket over a faded cotton dress"),
        "male": ("ragged jacket over a collarless shirt",
                 "threadbare suit held shut with a safety pin"),
        "unisex": ("rail-rider's layered hand-me-downs",
                   "patched jacket and trousers tied at the ankle",
                   "three worn shirts one over another",
                   "drifter's clothes stiff with road dust",
                   "threadbare suit that was good ten years ago",
                   "mismatched jacket and trousers from a mission barrel"),
    }),
])

_SUITING = ("tweed", "pinstripe", "flannel", "serge", "gabardine", "herringbone")
_WORKWEAR = ("worn denim", "corduroy", "serge", "flannel", "tweed")
_FINERY = ("satin", "velvet", "crepe de chine")
_1930S_FABRIC_BY_STYLE: dict[str, tuple[str, ...]] = {
    "1930s three-piece suit": _SUITING,
    "1930s evening dress": _FINERY,
    "1930s gangster pinstripes": ("pinstripe", "serge", "gabardine"),
    "1930s detective's plainclothes": _SUITING,
    "1930s working overalls": _WORKWEAR,
    "1930s farmhand denims": _WORKWEAR,
    "1930s newsboy knits": _WORKWEAR + ("herringbone",),
    "1930s aviator's flying kit": ("gabardine", "corduroy", "serge"),
    "1930s motoring tweeds": ("tweed", "herringbone", "corduroy", "gabardine"),
    "1930s Sunday best": _SUITING + ("crepe de chine",),
    "1930s jazz club glad rags": _FINERY + ("pinstripe",),
    "1930s police uniform": ("serge", "gabardine"),
    "1930s mechanic's boiler suit": _WORKWEAR,
    "1930s sports flannels": ("flannel", "gabardine", "tweed"),
    "1930s explorer's khakis": ("gabardine", "corduroy", "flannel"),
    "1930s hobo's hand-me-downs": _WORKWEAR + ("herringbone",),
}

#: No footwear in this era: shoes on a digitigrade paw render as one shoe and one
#: bare foot, or a paw bursting through the toe, so every style goes bare-pawed.
#: Same contract as ``PAWWEAR_BY_STYLE``; a later era may fill it in.
_1930S_PAWWEAR_BY_STYLE: dict[str, tuple[str, ...]] = {
    style: ("bare paws",) for style in _1930S_GARB}

ERAS: "OrderedDict[str, dict]" = OrderedDict([
    ("1930s", {
        #: One clause for the prose, so the image model reads the period even
        #: when the garment phrase does not spell it out.
        "note": "dressed in the fashion of the 1930s",
        "garb": _1930S_GARB,
        "pawwear_by_style": _1930S_PAWWEAR_BY_STYLE,
        #: New values per field. ``()`` = nothing of this kind in this era.
        "pools": {
            "garb_color": ("navy", "camel", "oxblood", "bottle green",
                           "dove blue", "tobacco brown"),
            "garb_fabric": ("tweed", "pinstripe", "flannel", "serge",
                            "gabardine", "corduroy", "herringbone", "worn denim",
                            "satin", "velvet", "crepe de chine"),
            # Adornment. A horde beast wears a rat-skull fetish and a nose
            # ring; a 1930s one wears a pocket watch and a lodge pin.
            "medallion": ("a pocket watch on a chain",
                          "a cameo brooch at the throat", "a string of pearls",
                          "a saint's medal on a fine chain",
                          "a small enamelled locket", "a whistle on a lanyard"),
            "ear_rings": ("a pair of clip-on pearl ear-rings",
                          "small paste-diamond ear studs",
                          "long art deco drop ear-rings"),
            "arm_ring": ("a slim gold bangle", "a stack of celluloid bangles",
                         "sleeve garters at the elbow", "a charm bracelet",
                         "a mourning band on the sleeve",
                         "cufflinks at the wrist"),
            "tail_ring": ("a silk ribbon tied at the tail-tip",
                          "a neat bow on the tail"),
            "charm": ("a pair of dice on a key chain",
                      "a carnation in the buttonhole",
                      "a silver cigarette case",
                      "a press card tucked in the breast pocket",
                      "a fountain pen clipped in the pocket",
                      "a lucky silver dollar"),
            "piercings": (),
            "badge": ("a union button on the lapel", "a tin sheriff's star",
                      "a brass lodge pin", "a veteran's ribbon bar",
                      "a club crest on the breast pocket",
                      "a railway porter's number badge"),
            "cloak": ("a belted trench coat", "a long wool overcoat",
                      "a fur-collared evening coat", "a leather motoring duster",
                      "a rubberised mackintosh", "a sheepskin flying jacket",
                      "a short evening cape lined with silk",
                      "a shabby greatcoat two sizes too big"),
            "headgear": ("a fedora pulled low", "a flat tweed cap", "a bowler hat",
                         "a cloche hat", "a straw boater", "a newsboy cap",
                         "a leather flying helmet with goggles pushed up",
                         "a silk top hat", "a beret tilted to one side",
                         "a pith helmet", "a headscarf knotted under the chin",
                         "a battered trilby", "a peaked police cap",
                         "a wide-brimmed sun hat with a ribbon"),
            "pawwear": (),
            "girdle": ("a narrow leather belt with a square buckle",
                       "a pair of button braces", "a silk cummerbund",
                       "a shoulder holster harness", "a Sam Browne belt",
                       "a length of twine for a belt"),
            "surcoat": ("a knitted sleeveless pullover",
                        "a buttoned waistcoat with a watch chain",
                        "a shopkeeper's long apron",
                        "a mechanic's oil-stained apron", "a fur stole",
                        "a cardigan worn unbuttoned"),
            "pawwraps": ("kid leather gloves", "long satin evening gloves",
                         "fingerless wool gloves", "leather driving gauntlets",
                         "a wristwatch on a leather strap"),
            "weapon": ("a snub-nosed revolver", "a tommy gun",
                       "a pump-action shotgun", "a bolt-action rifle",
                       "a blackjack", "a switchblade", "a set of brass knuckles",
                       "a sawn-off shotgun", "a tyre iron", "a sword cane",
                       "a baseball bat", "a police truncheon"),
            "sidearm": ("a derringer tucked in a sleeve", "a straight razor",
                        "a pocket pistol in a shoulder holster",
                        "a flick knife up the sleeve", "a sap in the back pocket",
                        "a hatpin as long as a paw"),
            "armour": (),
            "shield": (),
            "carried_item": ("a folded newspaper", "a battered suitcase",
                             "a violin case", "a pocket watch on a chain",
                             "a press camera with a flashbulb", "a lunch pail",
                             "a bunch of flowers wrapped in paper",
                             "a walking cane with a silver top", "a saxophone",
                             "a black umbrella", "a ledger and a pencil",
                             "a wrench and an oily rag",
                             "a wicker shopping basket", "a hip flask",
                             "a stack of newspapers under one arm"),
            "back_carried": ("a canvas rucksack", "a bedroll tied with string",
                             "a guitar slung on a strap", "a parachute pack",
                             "a mail sack"),
        },
        #: ``garb_fabric`` value -> the tail after a garment phrase.
        "fabric_tails": {
            "tweed": " in tweed", "pinstripe": " in pinstriped wool",
            "flannel": " in flannel", "serge": " in serge",
            "gabardine": " in gabardine", "corduroy": " in corduroy",
            "herringbone": " in herringbone wool", "worn denim": " in worn denim",
            "satin": " in satin", "velvet": " in velvet",
            "crepe de chine": " in crepe de chine",
        },
        #: Cloth each style may be cut from; the rest of the era's fabrics are
        #: excluded for it. Without this an evening dress rolled worn denim.
        "fabric_by_style": _1930S_FABRIC_BY_STYLE,
        #: Older values this era never rolls in a field it does not otherwise
        #: own: the war damage and clan marks of a beast raised in a horde. The
        #: pools were written for Mossflower, where a torn ear is local colour;
        #: on a hare in an evening gown it reads as a mistake. A user can still
        #: lock any of them.
        "banned": {
            "battle_scars": (
                "a single old sword scar", "a web of thin blade scars",
                "deep claw-rakes", "a puckered arrow wound", "burn scarring",
                "a broken and reset limb", "rope scars from the slave benches",
                "a spear-wound puckered white", "a crosshatch of whip marks",
                "a crushed and mended shoulder", "powder-burn speckling",
                "a wound still bound in stained linen"),
            "markings": (
                "an old scar across the muzzle",
                "a white streak where a wound healed",
                "a missing eye", "burn scarring along one flank",
                "clan tattoos on the forearms", "a brand on the shoulder",
                "warpaint daubed across the face",
                "a crooked, badly-set foreleg",
                "ink-blue tribal whorls on the arms",
                "a slave brand burned into the shoulder",
                "a torn and mended lip", "one forepaw missing two claws",
                "soot rubbed into the fur in bands",
                "a knotted rope-scar at the throat",
                "an eye clouded milky white",
                "a stump where a tail-tip was taken",
                "a row of small clan nicks along one arm"),
            "tail": (
                "a scarred and half-docked tail", "a ragged, half-chewed brush",
                "a tail kinked by an old break", "a stub bandaged at the tip"),
            "ears": ("ragged torn ears", "a shredded ear-tip",
                     "one ear half bitten away"),
            "paws_claws": ("scarred and thickened paws",),
            "brow": ("a scarred brow",),
            "whiskers": ("one side of the whiskers burned short",),
            "head_shape": ("a blocky scarred head",
                           "a lopsided head, healed crooked"),
            "jaw": ("a scarred jaw", "a jaw wired crooked by an old break"),
            "teeth": ("broken yellow teeth", "teeth filed to points",
                      "teeth crusted and neglected"),
            "muzzle": ("a scarred and crooked muzzle",
                       "a muzzle seamed by an old blade",
                       "a broken and badly-set muzzle"),
        },
        #: ``{field: chance the field is rolled absent}``, replacing the engine's
        #: own figure for this era. Scars are rare in peacetime.
        "absence": {"battle_scars": 0.9},
        #: Older values this era keeps, per field.
        "shared": {
            "garb_color": ("grey", "charcoal", "black", "cream", "brown",
                           "dark brown", "mustard", "plum", "deep red",
                           "forest green", "slate blue", "walnut brown",
                           "dove grey", "chalk white"),
            "weapon": ("a dagger", "a cudgel", "bare paws"),
            "medallion": ("a plain pewter medallion", "a pierced coin on a cord",
                          "a tiny iron key worn at the neck",
                          "a tarnished medal won long ago"),
            "ear_rings": ("a single brass ear-ring", "a thin silver ring",
                          "a single pearl drop", "a pair of small copper hoops"),
            "arm_ring": ("twisted silver wire at the wrist",
                         "a beaded wrist-cord"),
            "tail_ring": ("a brass ring on the tail",
                          "a silver band near the root of the tail"),
            "charm": ("a knotted luck-cord",
                      "a sprig of rowan pinned at the breast",
                      "a knot of red thread at the wrist"),
            "piercings": ("studs along one ear",),
            "pawwear": ("bare paws",),
        },
        #: Families whose every older value this era keeps, per family-weighted
        #: field. Daylight is daylight in any century; firelight is not listed.
        "shared_families": {
            "lighting": ("Daylight", "Edge of day", "Shaped light"),
        },
        "location_families": OrderedDict([
            ("1930s city streets", {"weight": 4, "indoor": False, "variants": [
                "a rain-slicked 1930s city street at night, lined with boxy black motorcars",
                "a cobbled alley behind a 1930s jazz club, under an iron fire escape",
                "a 1930s newsstand on a busy street corner, hung with broadsheet newspapers",
                "a 1930s dockside wharf among wooden crates and steam cranes",
                "a 1930s railway platform wreathed in steam from a waiting locomotive",
                "a riveted iron elevated-train trestle above a 1930s street",
                "a 1930s market street of barrows and handcarts under striped awnings",
                "a Depression-era breadline outside a soup kitchen",
                "a 1930s tenement rooftop among wooden water tanks and brick chimneys",
                "a 1930s roadside filling station with tall glass-globe hand pumps on a dusty highway",
                "a 1930s fairground midway of canvas booths strung with bare bulbs",
                "a 1930s tram stop under a cast-iron street lamp",
            ]}),
            ("1930s interiors", {"weight": 4, "indoor": True, "variants": [
                "a smoky Prohibition speakeasy behind a false wall",
                "a 1930s detective's office with slatted blinds and a candlestick telephone",
                "a 1930s diner counter with chrome stools and a brass cash register",
                "an art deco hotel lobby with a brass revolving door",
                "an art deco picture palace foyer",
                "a 1930s newspaper pressroom of clattering typewriters and linotype machines",
                "a 1930s jazz club stage before an upright piano and a double bass",
                "a 1930s barbershop with a row of leather chairs and a striped pole",
                "a 1930s boarding-house kitchen with a cast-iron range and an enamel sink",
                "a 1930s garage workshop with a vintage motorcar on blocks",
                "a 1930s railway dining car panelled in polished wood",
                "a 1930s bank vault with its great round steel door standing open",
                "a 1930s radio studio with a hanging ribbon microphone",
                "an art deco ballroom under a chandelier",
            ]}),
            ("1930s open country", {"weight": 2, "indoor": False, "variants": [
                "a Dust Bowl farm road beside a broken fence and a clapboard farmhouse",
                "a 1930s grass airfield beside a canvas-winged biplane",
                "a Depression-era hobo camp beside a rail yard of wooden boxcars",
                "a 1930s seaside pier with a wooden helter-skelter",
                "a country lane beside a parked 1930s roadster",
                "a wheat field beside a 1930s steam threshing machine",
            ]}),
        ]),
        "lighting_families": OrderedDict([
            ("Electric light", {"weight": 4, "variants": [
                "neon sign glow", "a bare hanging bulb",
                "gaslight from a street lamp", "green-shaded desk lamp light",
                "motorcar headlamps cutting through fog",
                "flickering picture-house projector light",
                "a single stage spotlight", "warm tungsten lamplight",
                "shop-window light spilling onto wet pavement",
                "slatted light through window blinds",
            ]}),
        ]),
        "indoor_only_lighting": (
            "a bare hanging bulb", "green-shaded desk lamp light",
            "flickering picture-house projector light", "a single stage spotlight",
            "warm tungsten lamplight", "slatted light through window blinds"),
        "outdoor_only_lighting": (
            "gaslight from a street lamp", "motorcar headlamps cutting through fog",
            "shop-window light spilling onto wet pavement"),
    }),
])

#: The ``era`` control's options, default first.
ERA_OPTIONS: tuple[str, ...] = (ERA_DEFAULT, *ERAS, ERA_RANDOM)


def era_additions(key: str) -> "list":
    """Every era's entry under ``key``, in era order. For the pools to append."""
    return [era[key] for era in ERAS.values() if key in era]


def era_pool_values(field: str) -> tuple[str, ...]:
    """Values every era adds to ``field``, in era order, for appending to its pool."""
    return tuple(v for era in ERAS.values() for v in era["pools"].get(field, ()))
