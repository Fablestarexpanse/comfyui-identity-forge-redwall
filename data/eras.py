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

# ---------------------------------------------------------------------------
# Modern and Sci-fi (1.10.0)
# ---------------------------------------------------------------------------
# Same contract as the 1930s. Three things carry over from what that era
# taught: every place names its own period (a bare "kitchen" renders as
# whatever the model likes), nothing is shod, and war damage is banned.

def _garb(*styles):
    """``(name, female pair, male pair, six unisex)`` rows -> the garb table."""
    return OrderedDict((name, {"female": f, "male": m, "unisex": u})
                       for name, f, m, u in styles)


_MODERN_GARB = _garb(
    ("modern streetwear",
     ("oversized sweatshirt over cycling shorts", "cropped puffer jacket over a ribbed vest top"),
     ("zip-up sweatshirt and loose cargo trousers", "graphic T-shirt under an open bomber jacket"),
     ("present-day streetwear", "baggy sweatshirt and joggers",
      "logo T-shirt, track jacket and cargo trousers",
      "layered streetwear with a drawstring at the waist",
      "bomber jacket, plain tee and tapered joggers",
      "oversized tee hanging to the thigh over loose trousers")),
    ("modern business suit",
     ("tailored trouser suit with a silk shell top", "fitted blazer over a pencil skirt"),
     ("slim two-piece suit with a narrow tie", "suit jacket, open collar and pressed trousers"),
     ("present-day business suit", "off-the-peg office suit a little tight at the shoulder",
      "sharp suit with a lanyard and a pass card",
      "conference suit creased from an early flight",
      "two-piece suit with the jacket slung over one shoulder",
      "interview suit worn with a fresh shirt")),
    ("modern office casual",
     ("knitted jumper over a midi skirt", "loose blouse tucked into tapered trousers"),
     ("button-down shirt and chinos", "polo shirt and pressed trousers"),
     ("present-day office casual", "fine-knit jumper over a collared shirt",
      "rolled shirtsleeves and chinos with a lanyard",
      "quilted gilet over a checked shirt",
      "cardigan, plain shirt and neat trousers",
      "open-necked shirt and trousers with a pass card clipped on")),
    ("modern denim and tee",
     ("high-waisted jeans and a tucked-in band T-shirt", "denim dungaree dress over a striped top"),
     ("straight-leg jeans and a plain T-shirt", "ripped jeans and a faded band T-shirt"),
     ("present-day jeans and a T-shirt", "faded jeans and a washed-out tee",
      "denim jacket over a plain tee and jeans",
      "jeans with a phone in the back pocket and a crumpled T-shirt",
      "checked flannel shirt open over a tee and jeans",
      "cut-off denim shorts and a loose vest top")),
    ("modern athletic kit",
     ("racerback sports top and running leggings", "tennis dress with a zip-neck top"),
     ("running vest and split shorts", "football shirt and long shorts"),
     ("present-day running kit", "tracksuit with side stripes",
      "compression top and training shorts", "cycling jersey and padded shorts",
      "gym vest and joggers with a towel round the neck",
      "team jersey with a number on the back")),
    ("modern hiking gear",
     ("waterproof shell jacket over walking leggings", "fleece pullover and zip-off walking trousers"),
     ("waterproof shell jacket over walking trousers", "base layer, gilet and walking shorts"),
     ("present-day hiking gear", "breathable rain shell and trekking trousers",
      "insulated down jacket over thermal layers",
      "mud-spattered walking gear with a map pocket",
      "soft-shell jacket with reflective piping",
      "quick-dry shirt and zip-off trekking trousers")),
    ("modern hi-vis workwear",
     ("reflective work jacket over a polo shirt and cargo trousers", "site coveralls with reflective bands"),
     ("reflective work jacket over a T-shirt and cargo trousers", "site coveralls with knee-pad pockets"),
     ("present-day high-visibility workwear", "reflective-banded site jacket and work trousers",
      "road crew's reflective coveralls", "warehouse polo shirt and cargo trousers with a radio clip",
      "courier's weatherproof jacket with reflective stripes",
      "builder's work trousers with holster pockets and a dusty tee")),
    ("modern biker leathers",
     ("fitted motorcycle jacket over armoured riding jeans", "one-piece racing leathers unzipped to the collarbone"),
     ("heavy motorcycle jacket over riding jeans", "one-piece racing leathers with knee sliders"),
     ("present-day motorcycle leathers", "scuffed biker jacket with a club patch on the back",
      "armoured riding jacket and kevlar-lined jeans",
      "road-worn leathers smelling of exhaust",
      "cut-off denim vest over a leather riding jacket",
      "touring jacket with zipped vents and reflective panels")),
    ("modern evening wear",
     ("slip dress with thin straps", "sequinned cocktail dress"),
     ("slim dinner suit with an open collar", "velvet blazer over a roll-neck"),
     ("present-day evening wear", "premiere-night formal wear",
      "cocktail-party clothes with a wristband from the door",
      "sleek formal wear for a gallery opening",
      "wedding-guest finery", "club-night clothes that catch the light")),
    ("modern festival wear",
     ("crochet top and cut-off shorts with glitter on the fur", "floaty sundress over cycling shorts"),
     ("open short-sleeved shirt over swim shorts", "tie-dye vest and baggy shorts"),
     ("present-day music-festival clothes", "rain poncho over a vest and shorts",
      "mesh top and shorts with a stack of festival wristbands",
      "tie-dye tee and patched shorts",
      "loud patterned shirt and shorts, mud to the knee",
      "fishnet vest and cargo shorts")),
    ("modern hospital scrubs",
     ("V-neck scrub top and drawstring scrub trousers", "scrub tunic with a fob watch pinned on"),
     ("V-neck scrub top and drawstring scrub trousers", "scrub top under an open clinical coat"),
     ("present-day hospital scrubs", "creased scrubs at the end of a night shift",
      "scrubs with pens in the chest pocket and an ID card",
      "paramedic's uniform shirt and cargo trousers",
      "surgical scrubs with a mask tucked in the pocket",
      "dental nurse's tunic and trousers")),
    ("modern police uniform",
     ("patrol shirt with shoulder epaulettes and cargo trousers", "uniform fleece over a wicking patrol shirt"),
     ("patrol shirt with shoulder epaulettes and cargo trousers", "uniform jumper with reinforced elbows"),
     ("present-day police patrol uniform", "patrol uniform with a radio on the shoulder",
      "wicking uniform shirt and utility trousers",
      "traffic officer's reflective uniform jacket",
      "uniform shirt with a body camera at the chest",
      "community officer's fleece and patrol trousers")),
    ("modern skater layers",
     ("baggy tee over a long-sleeved top and wide jeans", "oversized flannel shirt over a crop top and baggy shorts"),
     ("baggy tee over a long-sleeved top and wide jeans", "flannel shirt tied at the waist over long shorts"),
     ("present-day skater clothes", "scuffed baggy jeans and a skate-brand tee",
      "long shorts and a tee two sizes too big",
      "layered tees with a beanie stuffed in the pocket",
      "ripped wide-leg trousers and a faded sweatshirt",
      "workwear trousers worn low with a boxy tee")),
    ("modern loungewear",
     ("matching jogger set with a cropped top", "long cardigan over leggings"),
     ("joggers and a worn-in sweatshirt", "pyjama trousers and an old tee"),
     ("present-day loungewear", "soft joggers and a stretched jumper",
      "dressing gown over pyjamas", "faded pyjama set with a mug stain",
      "fleece lounge set for a day on the sofa",
      "old sweatshirt and shorts for a lazy Sunday")),
)

_SCIFI_GARB = _garb(
    ("sci-fi starship crew uniform",
     ("fitted crew tunic with a rank stripe at the cuff", "high-collared duty jumpsuit with a comm badge"),
     ("crew tunic with a rank stripe at the cuff", "high-collared duty jumpsuit with a comm badge"),
     ("futuristic starship crew uniform", "two-tone bridge uniform with a division flash",
      "duty jumpsuit with magnetic seals down the front",
      "crew uniform with a ship's patch on the shoulder",
      "off-duty crew fatigues with the collar open",
      "pressed dress uniform with piped seams")),
    ("sci-fi spacer's flight suit",
     ("padded flight suit with hose couplings at the hip", "flight suit rolled to the waist over a vest"),
     ("padded flight suit with hose couplings at the hip", "flight suit rolled to the waist over a vest"),
     ("futuristic spacer's flight suit", "patched flight suit covered in mission patches",
      "pressure-rated flight suit with a neck ring",
      "oil-streaked freighter pilot's suit",
      "quilted flight suit with umbilical ports",
      "flight suit with checklists strapped to the thigh")),
    ("sci-fi colony workwear",
     ("dust-sealed work smock over thermal leggings", "patched settler's coveralls with a water tube at the collar"),
     ("dust-sealed work jacket over thermal trousers", "patched settler's coveralls with a water tube at the collar"),
     ("futuristic colony settler's workwear", "terraformer's coveralls caked in alien dust",
      "hydroponics overalls with sample pouches",
      "homesteader's layers cut from salvaged sailcloth",
      "ration-issue work clothes with a colony stamp",
      "insulated frontier work suit with heated seams")),
    ("sci-fi cyberpunk streetwear",
     ("cropped transparent raincoat over a circuit-print bodysuit", "asymmetric jacket with glowing piping over mesh leggings"),
     ("high-collared jacket with glowing piping over a mesh tee", "sleeveless techwear vest and strapped trousers"),
     ("futuristic cyberpunk streetwear", "techwear layers hung with straps and buckles",
      "holographic windbreaker over a ribbed bodysuit",
      "street clothes wired with light-up thread",
      "armoured courier jacket and strapped cargo trousers",
      "back-alley fashion with a data port at the collar")),
    ("sci-fi corporate executive wear",
     ("seamless high-collared suit with a holographic lapel pin", "sculpted tunic dress with a stiff collar"),
     ("seamless high-collared suit with a holographic lapel pin", "collarless long jacket over a fitted tunic"),
     ("futuristic corporate executive suit", "megacorporation boardroom suit without a single seam",
      "minimalist suit with a glowing access stripe at the cuff",
      "tailored tunic suit with a company sigil at the throat",
      "liquid-smooth formal suit that shifts sheen as it moves",
      "director's long tunic with concealed fastenings")),
    ("sci-fi bounty hunter's gear",
     ("scarred armoured vest over a long-sleeved undersuit", "weathered duster over a plated bodysuit"),
     ("scarred armoured vest over a long-sleeved undersuit", "weathered duster over mismatched plating"),
     ("futuristic bounty hunter's gear", "mismatched plating strapped over a flight suit",
      "tracker's rig hung with restraints and tool pouches",
      "battered hunter's kit hung with power cells",
      "scavenged plating over a hard-worn undersuit",
      "hunter's layered gear with a target display on the forearm")),
    ("sci-fi station mechanic's coveralls",
     ("grease-marked coveralls with tool loops and a tied-off sleeve", "utility vest over a thermal undersuit"),
     ("grease-marked coveralls with tool loops", "utility vest over a thermal undersuit"),
     ("futuristic station mechanic's coveralls", "engineering coveralls scorched by plasma welding",
      "reactor-crew overalls with a dosimeter badge",
      "tool-hung coveralls with magnetic knee pads",
      "maintenance jumpsuit stained with coolant",
      "dockyard overalls with a hull-crawler harness")),
    ("sci-fi lab cleansuit",
     ("sealed laboratory cleansuit with a clear collar", "long lab coat with a glowing data strip over a tunic"),
     ("sealed laboratory cleansuit with a clear collar", "long lab coat with a glowing data strip over a tunic"),
     ("futuristic laboratory cleansuit", "sterile research smock with sample ports at the cuff",
      "xenobiologist's field coat with specimen tubes",
      "clean-room coverall with a filtered collar",
      "research station tunic with an access band",
      "medical technician's sealed tunic and trousers")),
    ("sci-fi fleet officer's dress uniform",
     ("high-collared dress tunic with braid at the shoulder", "long uniform coat with a double row of clasps"),
     ("high-collared dress tunic with braid at the shoulder", "long uniform coat with a double row of clasps"),
     ("futuristic fleet officer's dress uniform", "admiralty dress tunic with rows of service bars",
      "starched officer's uniform with rank pips at the collar",
      "ceremonial fleet uniform with gilded shoulder boards",
      "severe command uniform buttoned to the chin",
      "parade uniform with campaign stars across the chest")),
    ("sci-fi desert wanderer's wraps",
     ("layered sand wraps over a moisture-sealed bodysuit", "loose wrap tunic with a breathing tube at the collar"),
     ("layered sand wraps over a moisture-sealed bodysuit", "loose wrap tunic with a breathing tube at the collar"),
     ("futuristic desert-world wanderer's wraps", "sun-bleached wraps over a cooling undersuit",
      "dune-crosser's layered robes with filter plugs",
      "scavenger's wraps stitched from old parachute cloth",
      "nomad's draped tunic with water tubing along the seams",
      "wind-scoured wraps bound with salvaged cable")),
    ("sci-fi pressure suit",
     ("slim vacuum suit with a ribbed neck ring", "hardshell pressure suit with a chest control panel"),
     ("slim vacuum suit with a ribbed neck ring", "hardshell pressure suit with a chest control panel"),
     ("futuristic vacuum pressure suit", "bulky spacewalk suit with a life-support pack port",
      "skin-tight mechanical-counterpressure suit",
      "emergency pressure suit, hastily sealed",
      "asteroid miner's scuffed hardsuit",
      "survey suit with a sample rack at the hip")),
    ("sci-fi sleek bodysuit",
     ("seamless bodysuit with luminous seam lines", "panelled bodysuit with a high collar"),
     ("seamless bodysuit with luminous seam lines", "panelled bodysuit with a high collar"),
     ("futuristic sleek bodysuit", "form-fitting suit of shifting hexagonal weave",
      "minimalist one-piece with a glowing spine line",
      "second-skin suit with sensor nodes at the joints",
      "smooth undersuit with a ring collar",
      "iridescent bodysuit that ripples like oil on water")),
    ("sci-fi smuggler's kit",
     ("short jacket over a loose shirt and hip-slung trousers", "sleeveless vest over a henley and piped trousers"),
     ("short jacket over a loose shirt and piped trousers", "sleeveless vest over a henley and piped trousers"),
     ("futuristic smuggler's well-worn kit", "free trader's patched jacket and spacer trousers",
      "rogue pilot's vest with hidden pockets",
      "cargo-runner's layered shirt and low-slung trousers",
      "gambler's embroidered spacer jacket",
      "drifter's mismatched ship clothes from six ports")),
    ("sci-fi noble house finery",
     ("floor-length gown with a sculpted standing collar", "layered robe of shimmering panels with a jewelled yoke"),
     ("long sculpted coat with a standing collar", "layered robe of shimmering panels with a jewelled yoke"),
     ("futuristic noble house finery", "court robes stiff with metallic embroidery",
      "ceremonial overgown on a fitted tunic, heavy with house sigils",
      "high-court formal wear with floating shoulder pieces",
      "ambassador's draped robes with a light-thread hem",
      "heir's formal tunic with a jewelled collar")),
)

_MODERN_FABRIC_BY_STYLE = {
    "modern streetwear": ("cotton jersey", "polar fleece", "stonewashed denim", "ripstop nylon"),
    "modern business suit": ("worsted suiting", "crisp poplin"),
    "modern office casual": ("crisp poplin", "worsted suiting", "cotton jersey"),
    "modern denim and tee": ("stonewashed denim", "cotton jersey"),
    "modern athletic kit": ("stretch lycra", "cotton jersey"),
    "modern hiking gear": ("ripstop nylon", "polar fleece"),
    "modern hi-vis workwear": ("ripstop nylon", "stonewashed denim"),
    "modern biker leathers": ("biker leather",),
    "modern evening wear": ("silk crepe", "sequinned tulle"),
    "modern festival wear": ("cotton jersey", "stonewashed denim", "sequinned tulle"),
    "modern hospital scrubs": ("crisp poplin", "cotton jersey"),
    "modern police uniform": ("ripstop nylon", "crisp poplin"),
    "modern skater layers": ("stonewashed denim", "cotton jersey", "polar fleece"),
    "modern loungewear": ("polar fleece", "cotton jersey"),
}
_SCIFI_FABRIC_BY_STYLE = {
    "sci-fi starship crew uniform": ("smart-fabric", "thermal mesh"),
    "sci-fi spacer's flight suit": ("ballistic nylon", "vacuum-rated polymer"),
    "sci-fi colony workwear": ("salvaged sailcloth", "ballistic nylon", "thermal mesh"),
    "sci-fi cyberpunk streetwear": ("synth-leather", "smart-fabric", "metallic foil weave"),
    "sci-fi corporate executive wear": ("smart-fabric", "metallic foil weave"),
    "sci-fi bounty hunter's gear": ("synth-leather", "ballistic nylon", "carbon-fibre weave"),
    "sci-fi station mechanic's coveralls": ("ballistic nylon", "salvaged sailcloth"),
    "sci-fi lab cleansuit": ("smart-fabric", "vacuum-rated polymer"),
    "sci-fi fleet officer's dress uniform": ("smart-fabric", "metallic foil weave"),
    "sci-fi desert wanderer's wraps": ("salvaged sailcloth", "thermal mesh"),
    "sci-fi pressure suit": ("vacuum-rated polymer", "carbon-fibre weave"),
    "sci-fi sleek bodysuit": ("smart-fabric", "carbon-fibre weave", "metallic foil weave"),
    "sci-fi smuggler's kit": ("synth-leather", "ballistic nylon", "salvaged sailcloth"),
    "sci-fi noble house finery": ("metallic foil weave", "smart-fabric"),
}

_TIMELESS_ADORNMENT = {
    k: ERAS["1930s"]["shared"][k]
    for k in ("medallion", "ear_rings", "arm_ring", "tail_ring", "charm", "piercings")}

ERAS["Modern"] = {
    "note": "dressed in present-day modern clothes",
    "garb": _MODERN_GARB,
    "pawwear_by_style": {style: ("bare paws",) for style in _MODERN_GARB},
    "pools": {
        "garb_color": ("heather grey", "khaki", "burgundy", "teal", "coral",
                       "lilac", "lime", "hot pink", "electric blue"),
        "garb_fabric": ("stonewashed denim", "cotton jersey", "polar fleece",
                        "worsted suiting", "crisp poplin", "ripstop nylon",
                        "biker leather", "stretch lycra", "silk crepe",
                        "sequinned tulle"),
        "medallion": ("a lanyard with an ID card", "a fine gold chain",
                      "a pair of headphones round the neck",
                      "a pendant on a leather cord", "a chunky silver chain",
                      "a pair of sunglasses hung from the collar"),
        "ear_rings": ("a pair of small gold hoops", "a row of tiny ear studs",
                      "a wireless earbud in one ear", "a single dangling feather ear-ring"),
        "arm_ring": ("a smartwatch", "a fitness band", "a stack of festival wristbands",
                     "a braided friendship bracelet", "a chunky steel wristwatch",
                     "a rubber charity wristband"),
        "tail_ring": ("a hair tie looped round the tail", "a reflective band on the tail"),
        "charm": ("a bunch of keys on a carabiner", "an enamel pin on the collar",
                  "a phone in a cracked case", "a reusable coffee cup",
                  "a pair of sunglasses pushed up on the head",
                  "a travel pass on a retractable reel"),
        "piercings": ("a small nose stud", "an eyebrow bar", "a lip ring"),
        "badge": ("a name badge pinned to the chest", "a staff pass on a clip",
                  "a charity ribbon pin", "a band patch sewn on the sleeve",
                  "an embroidered company logo", "a volunteer's sticker badge"),
        "cloak": ("a padded parka with a fur-trimmed hood", "a long puffer coat",
                  "a waxed field jacket", "a bright plastic rain poncho",
                  "a tailored wool overcoat", "a denim jacket covered in patches",
                  "a lightweight running windbreaker", "a hooded duffle coat"),
        "headgear": ("a baseball cap", "a knitted beanie", "a bucket hat",
                     "a bicycle helmet", "a hard hat", "a motorcycle helmet with the visor up",
                     "a pair of over-ear headphones", "a sun visor",
                     "a woolly bobble hat", "a backwards snapback cap",
                     "a hooded sweatshirt hood pulled up", "a wide-brimmed festival hat"),
        "pawwear": (),
        "girdle": ("a canvas webbing belt", "a bum bag across the chest",
                   "a leather belt with a plain buckle", "a tool belt",
                   "a drawstring waistband", "a climbing harness"),
        "surcoat": ("a quilted gilet", "a reflective safety vest",
                    "a barista's apron", "a zip-up fleece vest",
                    "an unbuttoned checked overshirt", "a sleeveless denim vest"),
        "pawwraps": ("fingerless cycling gloves", "touchscreen gloves",
                     "padded work gloves", "a sweatband on each wrist",
                     "nitrile disposable gloves"),
        "weapon": ("a baseball bat wrapped in tape", "a crowbar", "a hockey stick",
                   "a compact pistol", "a hunting rifle with a scope",
                   "a telescopic baton", "a fire axe", "a golf club",
                   "a skateboard held like a club", "a can of pepper spray"),
        "sidearm": ("a folding pocket knife", "a multi-tool on the belt",
                    "a heavy torch", "a stun gun in a belt pouch",
                    "a box cutter"),
        "armour": ("a stab-proof vest", "a padded motocross chest guard"),
        "shield": ("a clear polycarbonate riot shield",),
        "carried_item": ("a smartphone", "a takeaway coffee cup", "a laptop bag",
                         "a skateboard", "a bag of groceries", "a camera on a strap",
                         "an electric guitar", "a folded road map",
                         "a tablet computer", "a bicycle wheeled alongside",
                         "a cardboard pizza box", "a yoga mat rolled under one arm",
                         "a set of car keys", "a paperback book", "a wheeled suitcase"),
        "back_carried": ("a nylon backpack", "a guitar in a gig bag",
                         "a courier's insulated delivery box", "a rolled sleeping mat and tent",
                         "a sports holdall on one shoulder"),
    },
    "fabric_tails": {
        "stonewashed denim": " in stonewashed denim", "cotton jersey": " in cotton jersey",
        "polar fleece": " in fleece", "worsted suiting": " in fine worsted wool",
        "crisp poplin": " in crisp poplin", "ripstop nylon": " in ripstop nylon",
        "biker leather": " in heavy leather", "stretch lycra": " in stretch lycra",
        "silk crepe": " in silk crepe", "sequinned tulle": " in sequinned tulle",
    },
    "fabric_by_style": _MODERN_FABRIC_BY_STYLE,
    "banned": ERAS["1930s"]["banned"],
    #: Peacetime: a check render put a hunting rifle and a riot helmet on a
    #: hare in a nightclub. Most present-day beasts carry no weapon at all.
    "absence": {"battle_scars": 0.9, "weapon": 0.8, "sidearm": 0.85,
                "armour": 0.93, "shield": 0.95},
    "shared": dict(_TIMELESS_ADORNMENT, **{
        "garb_color": ("grey", "charcoal", "black", "cream", "brown", "mustard",
                       "plum", "deep red", "forest green", "slate blue",
                       "chalk white", "navy", "camel", "bottle green"),
        "weapon": ("a dagger", "a cudgel", "a switchblade",
                   "a tyre iron", "a baseball bat"),
        "carried_item": ("a black umbrella", "a folded newspaper"),
        "lighting": ("neon sign glow", "a bare hanging bulb", "a single stage spotlight",
                     "shop-window light spilling onto wet pavement",
                     "slatted light through window blinds"),
        "pawwear": ("bare paws",),
    }),
    "shared_families": {"lighting": ("Daylight", "Edge of day", "Shaped light")},
    "location_families": OrderedDict([
        ("Modern city streets", {"weight": 4, "indoor": False, "variants": [
            "a present-day city street at night, wet tarmac under LED street lights and glowing shopfront signs",
            "a modern pedestrian crossing in front of a glass office tower",
            "a present-day bus shelter with a backlit advertising panel",
            "a graffiti-covered concrete skate park under a flyover",
            "a modern multi-storey car park among rows of parked hatchbacks",
            "a present-day high street outside a coffee shop with pavement tables",
            "a modern railway station concourse under a digital departure board",
            "a present-day basketball court behind a chain-link fence",
            "a modern petrol station forecourt lit by a bright canopy, beside digital fuel pumps",
            "a present-day back alley of wheelie bins, air-conditioning units and a neon takeaway sign",
            "a modern rooftop among satellite dishes and solar panels, above a skyline of glass towers",
            "a present-day street market of food trucks strung with festoon lights",
        ]}),
        ("Modern interiors", {"weight": 4, "indoor": True, "variants": [
            "a modern open-plan office of desks with twin flat-screen monitors",
            "a present-day coffee shop with an espresso machine and a chalkboard menu",
            "a modern supermarket aisle under strip lighting, between shelves of packaged food",
            "a present-day flat's living room with a flat-screen television and a sagging sofa",
            "a modern gym among treadmills and racks of dumbbells, in front of a mirrored wall",
            "a present-day underground train carriage with plastic seats and grab rails",
            "a modern kitchen with a stainless-steel fridge and a microwave oven",
            "a present-day nightclub dance floor under laser lights and a mirror ball",
            "a modern hospital corridor with a wheeled bed and wall-mounted hand sanitiser",
            "a present-day laundrette with a row of front-loading washing machines",
            "a modern airport departure lounge with rows of seats and a wall of windows onto parked jets",
            "a present-day recording studio with a mixing desk and foam-panelled walls",
            "a modern garage workshop with a hatchback on a hydraulic lift",
            "a present-day bedroom with a gaming computer, posters and fairy lights",
        ]}),
        ("Modern open country", {"weight": 2, "indoor": False, "variants": [
            "a present-day motorway lay-by beside a crash barrier and passing lorries",
            "a modern campsite of dome tents beside a parked camper van",
            "a present-day music festival field of tents before a distant lit stage",
            "a modern wind farm of tall white turbines on a grassy ridge",
            "a present-day beach car park beside a surf shack and a row of parked vans",
            "a waymarked hiking trail beside a modern fingerpost and a wooden picnic bench",
        ]}),
    ]),
    "lighting_families": OrderedDict([
        ("Modern light", {"weight": 4, "variants": [
            "cold LED street-light glow", "fluorescent strip lighting",
            "the glow of a phone screen on the face", "car headlights in the rain",
            "coloured nightclub laser light", "warm fairy-light glow",
            "flat-screen television flicker", "a ring light's even glow",
            "sodium-orange motorway lighting", "a camera flash",
        ]}),
    ]),
    "indoor_only_lighting": ("fluorescent strip lighting", "coloured nightclub laser light",
                             "flat-screen television flicker", "a ring light's even glow"),
    "outdoor_only_lighting": ("cold LED street-light glow", "car headlights in the rain",
                              "sodium-orange motorway lighting"),
}

ERAS["Sci-fi"] = {
    "note": "dressed in futuristic science-fiction clothing",
    "garb": _SCIFI_GARB,
    "pawwear_by_style": {style: ("bare paws",) for style in _SCIFI_GARB},
    "pools": {
        "garb_color": ("gunmetal", "hazard orange", "signal yellow", "matte white",
                       "cobalt", "chrome silver", "reactor green", "void black",
                       "oxide red"),
        "garb_fabric": ("smart-fabric", "vacuum-rated polymer", "carbon-fibre weave",
                        "metallic foil weave", "ballistic nylon", "salvaged sailcloth",
                        "synth-leather", "thermal mesh"),
        "medallion": ("a glowing data crystal on a cord", "a rebreather mask hung at the throat",
                      "a ring of access chips on a chain", "a holographic pendant",
                      "a translator collar", "an oxygen gauge on a lanyard"),
        "ear_rings": ("a comm-bead clipped to one ear", "a blinking ear cuff",
                      "a pair of tiny hologram ear studs"),
        "arm_ring": ("a wrist-mounted holographic display", "a forearm control gauntlet",
                     "a glowing identity band", "a ring of power cells on the upper arm",
                     "a medical monitor cuff", "a magnetic tool bracer"),
        "tail_ring": ("a glowing band on the tail", "a sensor ring near the tail-tip"),
        "charm": ("a palm-sized hologram projector", "a small hovering drone at the shoulder",
                  "a cracked data slate", "a vial of glowing alien sand",
                  "a deck of light-up gaming chits", "a pocket scanner"),
        "piercings": ("a chrome data port behind one ear", "a row of glowing implant studs on the brow"),
        "badge": ("a ship's mission patch", "a glowing rank insignia",
                  "a colony registration tag", "a holographic press pass",
                  "a bounty guild token", "a corporate access stripe"),
        "cloak": ("a long spacer's duster", "a hooded stealth cloak that bends the light",
                  "a silver thermal survival cape", "a high-collared officer's greatcoat",
                  "a transparent storm slicker", "a patched cargo-hauler's jacket",
                  "a sand-scoured desert mantle", "a quilted cold-world parka with a sealed hood"),
        "headgear": ("a clear bubble helmet", "a visored flight helmet",
                     "a pair of glowing data goggles", "a sleek comm headset",
                     "a breathing mask with twin filters", "a peaked fleet officer's cap",
                     "a hooded sand cowl with goggles", "a welding visor flipped up",
                     "a cybernetic eyepiece", "a holographic visor",
                     "a hardshell helmet with a cracked faceplate",
                     "a circlet of fine sensor wire"),
        "pawwear": (),
        "girdle": ("a utility belt of sealed pouches", "a low-slung holster belt",
                   "a magnetic tool belt", "a power-cell bandolier across the chest",
                   "a wide sash clasped with a house sigil", "a safety tether harness"),
        "surcoat": ("a plated tactical vest", "a sleeveless engineer's utility vest",
                    "a long sleeveless over-robe with luminous trim",
                    "a padded thermal vest", "a rank tabard over the uniform",
                    "a scavenger's poncho of patched solar cloth"),
        "pawwraps": ("sealed pressure gloves", "fingerless tech gloves with contact pads",
                     "a cybernetic forepaw of brushed steel", "insulated reactor gauntlets",
                     "holographic interface rings on the fingers"),
        "weapon": ("a laser pistol", "a plasma rifle", "an energy sword with a humming blade",
                   "a stun baton crackling with charge", "a heavy blaster carbine",
                   "a pulse rifle", "a long-barrelled sniper's beam rifle",
                   "a vibro-knife", "a shock staff", "a plasma cutting torch",
                   "a wrist-mounted dart launcher", "a sonic disruptor"),
        "sidearm": ("a holdout blaster in an ankle holster", "a mono-edged boot knife",
                    "a stun grenade on the belt", "a palm-sized needle gun",
                    "a collapsible shock baton", "a laser scalpel"),
        "armour": ("a plated combat hardsuit", "a light scout's carapace vest",
                   "a powered exoskeleton frame", "scavenged ceramic plating",
                   "a sleek energy-dispersal breastplate"),
        "shield": ("a hard-light energy buckler", "a folding ballistic shield",
                   "a wrist-mounted deflector field"),
        "carried_item": ("a data slate", "a hand scanner", "a toolkit of glowing instruments",
                         "a sealed sample canister", "a holographic star chart",
                         "a coil of fibre-optic cable", "a ration pack",
                         "a small repair droid under one arm", "a portable beacon",
                         "a helmet carried under one arm", "a crate of power cells",
                         "a medical scanner", "a glowing alien plant in a jar",
                         "a welding torch", "a cup of steaming synth-caf"),
        "back_carried": ("a life-support backpack", "a compact jetpack",
                         "a survey kit with a folded antenna", "a rifle in a back scabbard",
                         "an oxygen tank on a harness"),
    },
    "fabric_tails": {
        "smart-fabric": " in smooth smart-fabric",
        "vacuum-rated polymer": " in vacuum-rated polymer",
        "carbon-fibre weave": " in carbon-fibre weave",
        "metallic foil weave": " in metallic foil weave",
        "ballistic nylon": " in ballistic nylon",
        "salvaged sailcloth": " in salvaged solar sailcloth",
        "synth-leather": " in synthetic leather", "thermal mesh": " in thermal mesh",
    },
    "fabric_by_style": _SCIFI_FABRIC_BY_STYLE,
    "banned": ERAS["1930s"]["banned"],
    "absence": {"battle_scars": 0.85},
    "shared": {
        "garb_color": ("grey", "charcoal", "black", "cream", "deep red",
                       "slate blue", "chalk white", "navy", "teal"),
        "weapon": ("a dagger",),
        "medallion": ("a tiny iron key worn at the neck",),
        "ear_rings": ("a thin silver ring",),
        "piercings": ("studs along one ear",),
        "lighting": ("neon sign glow",),
        "pawwear": ("bare paws",),
    },
    "shared_families": {"lighting": ("Daylight", "Edge of day", "Shaped light")},
    "location_families": OrderedDict([
        ("Sci-fi ships and stations", {"weight": 4, "indoor": True, "variants": [
            "the bridge of a starship, ringed with glowing consoles before a wide viewport of stars",
            "a starship corridor of ribbed bulkheads and floor-level light strips",
            "a space station observation deck under a great window onto a ringed planet",
            "a cramped starship engine room around a glowing reactor core",
            "a spaceport cantina crowded with alien patrons under holographic signs",
            "a futuristic laboratory of glass specimen tanks and hovering displays",
            "a cargo bay of stacked containers beside a parked shuttle",
            "a starship medical bay with a scanning bed and floating readouts",
            "a space station hydroponics deck of racked plants under grow lights",
            "a freighter cockpit of switches and worn pilot seats, stars through the canopy",
            "a cryosleep bay lined with frosted stasis pods",
            "a futuristic holding cell behind a shimmering energy barrier",
            "a space station market ring of stalls under a curved ceiling",
            "a hangar deck beside a row of sleek starfighters",
        ]}),
        ("Sci-fi cities", {"weight": 3, "indoor": False, "variants": [
            "a rain-soaked cyberpunk street at night, crowded with neon holograms and flying cars overhead",
            "a futuristic city skywalk between gleaming towers, with air traffic streaming past",
            "a neon-lit alley market of robot vendors and steaming food stalls",
            "a spaceport landing pad beside a steaming freighter, under a sky with two moons",
            "a futuristic rooftop garden above a megacity of mile-high spires",
            "a maglev train platform under a glass canopy, in a city of floating billboards",
            "the undercity of a megacity, among dripping pipes and flickering holographic adverts",
            "a domed colony plaza under an artificial sky, around a holographic fountain",
        ]}),
        ("Sci-fi frontier worlds", {"weight": 3, "indoor": False, "variants": [
            "an alien desert of red dunes under twin suns, beside a half-buried starship wreck",
            "a frontier colony of prefabricated habitat domes on a dusty alien plain",
            "an alien jungle of giant glowing fungi and bioluminescent vines",
            "an ice planet's frozen plain beside a crashed escape pod",
            "an asteroid mining outpost under a black sky full of stars",
            "a moon's cratered surface beside a landed survey craft, a blue planet low on the horizon",
            "a scrapyard of dismantled starships on a rust-stained world",
            "a terraforming station on a cliff above an alien sea, under a ringed gas giant",
        ]}),
    ]),
    "lighting_families": OrderedDict([
        ("Sci-fi light", {"weight": 4, "variants": [
            "cold console glow", "holographic display light", "red alert lighting",
            "the glow of a reactor core", "twin-sun daylight",
            "starlight through a viewport", "flickering emergency lighting",
            "neon hologram glow reflected in puddles", "a ship's landing lights",
            "bioluminescent glow",
        ]}),
    ]),
    "indoor_only_lighting": ("cold console glow", "red alert lighting",
                             "the glow of a reactor core", "starlight through a viewport",
                             "flickering emergency lighting"),
    "outdoor_only_lighting": ("twin-sun daylight", "neon hologram glow reflected in puddles",
                              "a ship's landing lights"),
}

# ---------------------------------------------------------------------------
# Gear by style
# ---------------------------------------------------------------------------
# ``style_kinds`` says what sort of outfit each style is; ``gear_kinds`` says
# which sorts a piece of gear suits. A style never rolls gear that shares no
# kind with it: without this a hare in evening wear drew a motorcycle helmet
# and a reflective safety vest. Gear not listed suits everything.

def _kinds(table: str) -> "dict[str, tuple[str, ...]]":
    """``"value: kind kind"`` lines -> ``{value: (kind, ...)}``."""
    rows = (line.rsplit(":", 1) for line in table.strip().splitlines())
    return {value.strip(): tuple(kinds.split()) for value, kinds in rows}


ERAS["1930s"]["style_kinds"] = _kinds("""
1930s three-piece suit: smart
1930s evening dress: formal
1930s gangster pinstripes: smart
1930s detective's plainclothes: smart
1930s working overalls: work
1930s farmhand denims: work country
1930s newsboy knits: street
1930s aviator's flying kit: flying
1930s motoring tweeds: country
1930s Sunday best: smart
1930s jazz club glad rags: formal smart
1930s police uniform: uniform
1930s mechanic's boiler suit: work
1930s sports flannels: sport
1930s explorer's khakis: expedition country
1930s hobo's hand-me-downs: rough street
""")
ERAS["1930s"]["gear_kinds"] = {
    "headgear": _kinds("""
a fedora pulled low: smart rough
a flat tweed cap: work country street rough
a bowler hat: smart
a cloche hat: smart formal country
a straw boater: sport smart country
a newsboy cap: street work rough
a leather flying helmet with goggles pushed up: flying
a silk top hat: formal
a beret tilted to one side: street sport smart
a pith helmet: expedition
a headscarf knotted under the chin: work country street rough
a battered trilby: smart rough street
a peaked police cap: uniform
a wide-brimmed sun hat with a ribbon: country sport expedition smart
"""),
    "cloak": _kinds("""
a belted trench coat: smart street
a long wool overcoat: smart formal uniform street
a fur-collared evening coat: formal
a leather motoring duster: country flying
a rubberised mackintosh: smart work country uniform street expedition sport
a sheepskin flying jacket: flying
a short evening cape lined with silk: formal
a shabby greatcoat two sizes too big: rough street work
"""),
    "surcoat": _kinds("""
a knitted sleeveless pullover: smart sport street country rough
a buttoned waistcoat with a watch chain: smart formal
a shopkeeper's long apron: work street
a mechanic's oil-stained apron: work
a fur stole: formal
a cardigan worn unbuttoned: smart country street rough sport
"""),
    "pawwraps": _kinds("""
kid leather gloves: smart formal uniform country
long satin evening gloves: formal
fingerless wool gloves: rough street work
leather driving gauntlets: country flying work
"""),
}

ERAS["Modern"]["style_kinds"] = _kinds("""
modern streetwear: street
modern business suit: smart
modern office casual: smart casual
modern denim and tee: casual street
modern athletic kit: sport
modern hiking gear: outdoor
modern hi-vis workwear: work
modern biker leathers: biker
modern evening wear: night
modern festival wear: festival
modern hospital scrubs: medical
modern police uniform: uniform
modern skater layers: street
modern loungewear: home
""")
ERAS["Modern"]["gear_kinds"] = {
    "headgear": _kinds("""
a baseball cap: street casual sport work festival outdoor
a knitted beanie: street casual outdoor work home
a bucket hat: street festival casual outdoor
a bicycle helmet: sport
a hard hat: work
a motorcycle helmet with the visor up: biker
a pair of over-ear headphones: street casual sport home smart
a sun visor: sport festival
a woolly bobble hat: casual outdoor home
a backwards snapback cap: street festival
a hooded sweatshirt hood pulled up: street home sport
a wide-brimmed festival hat: festival
"""),
    "cloak": _kinds("""
a padded parka with a fur-trimmed hood: street casual outdoor work
a long puffer coat: street casual smart
a waxed field jacket: outdoor casual smart
a bright plastic rain poncho: festival outdoor
a tailored wool overcoat: smart night
a denim jacket covered in patches: street casual festival biker
a lightweight running windbreaker: sport outdoor street
a hooded duffle coat: casual smart
"""),
    "surcoat": _kinds("""
a quilted gilet: smart casual outdoor
a reflective safety vest: work uniform
a barista's apron: casual work
a zip-up fleece vest: outdoor casual home work medical
an unbuttoned checked overshirt: casual street festival
a sleeveless denim vest: biker street festival
"""),
    "pawwraps": _kinds("""
fingerless cycling gloves: sport biker street
touchscreen gloves: street casual smart outdoor
padded work gloves: work biker outdoor
a sweatband on each wrist: sport festival street
nitrile disposable gloves: medical work
"""),
    "back_carried": _kinds("""
a courier's insulated delivery box: street work casual
a rolled sleeping mat and tent: outdoor festival
a sports holdall on one shoulder: sport street casual home
"""),
}

ERAS["Sci-fi"]["style_kinds"] = _kinds("""
sci-fi starship crew uniform: fleet
sci-fi spacer's flight suit: pilot spacer
sci-fi colony workwear: frontier work
sci-fi cyberpunk streetwear: street
sci-fi corporate executive wear: corp
sci-fi bounty hunter's gear: rogue
sci-fi station mechanic's coveralls: work
sci-fi lab cleansuit: lab
sci-fi fleet officer's dress uniform: fleet officer
sci-fi desert wanderer's wraps: desert frontier
sci-fi pressure suit: vac
sci-fi sleek bodysuit: sleek
sci-fi smuggler's kit: rogue spacer
sci-fi noble house finery: noble
""")
ERAS["Sci-fi"]["gear_kinds"] = {
    "headgear": _kinds("""
a clear bubble helmet: vac pilot
a visored flight helmet: pilot rogue vac
a pair of glowing data goggles: street work lab rogue sleek
a sleek comm headset: fleet corp pilot lab sleek spacer
a breathing mask with twin filters: frontier desert work street rogue
a peaked fleet officer's cap: officer
a hooded sand cowl with goggles: desert frontier
a welding visor flipped up: work
a cybernetic eyepiece: street rogue corp sleek lab
a holographic visor: street corp sleek fleet lab
a hardshell helmet with a cracked faceplate: vac rogue frontier
a circlet of fine sensor wire: noble sleek corp
"""),
    "cloak": _kinds("""
a long spacer's duster: rogue spacer frontier
a hooded stealth cloak that bends the light: rogue street sleek
a silver thermal survival cape: frontier vac desert pilot
a high-collared officer's greatcoat: officer noble
a transparent storm slicker: street frontier work
a patched cargo-hauler's jacket: work spacer rogue frontier
a sand-scoured desert mantle: desert
a quilted cold-world parka with a sealed hood: frontier work lab
"""),
    "surcoat": _kinds("""
a plated tactical vest: rogue fleet street
a sleeveless engineer's utility vest: work spacer frontier pilot
a long sleeveless over-robe with luminous trim: noble corp lab
a padded thermal vest: frontier work spacer desert
a rank tabard over the uniform: fleet officer noble
a scavenger's poncho of patched solar cloth: desert frontier rogue
"""),
    "pawwraps": _kinds("""
sealed pressure gloves: vac pilot lab
fingerless tech gloves with contact pads: street work rogue spacer
insulated reactor gauntlets: work
holographic interface rings on the fingers: corp noble sleek lab fleet
"""),
}

#: The ``era`` control's options, default first.
ERA_OPTIONS: tuple[str, ...] = (ERA_DEFAULT, *ERAS, ERA_RANDOM)


def era_additions(key: str) -> "list":
    """Every era's entry under ``key``, in era order. For the pools to append."""
    return [era[key] for era in ERAS.values() if key in era]


def era_pool_values(field: str) -> tuple[str, ...]:
    """Values every era adds to ``field``, in era order, for appending to its pool."""
    return tuple(v for era in ERAS.values() for v in era["pools"].get(field, ()))
