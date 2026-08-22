"""Named canon beasts of Redwall.

The node this feeds was the human pack's Cosplayer layer, and it keeps that
``node_id`` so saved workflows still load -- but the semantics have changed. A
cosplayer *wears a costume*; a canon beast **is the beast**, so the entry
carries the character's own species, pelt and gear rather than an outfit worn
over a randomized person.

Schema per entry (keyed by character name)::

    "Matthias": {
        "franchise":  "Redwall",        # the novel; the category above it is the arc
        "gender":     "Male",           # the character's sex
        "species":    "mouse",          # must be a data/species.py entry
        "costume":    "a green Abbey habit belted with rope, ...",
        "signature":  {"eye_color": "dark brown"},   # field map, validated
        "physique":   {"build": "wiry", "stature": "middling"},
        "prop":       "the sword of Martin, held two-pawed",   # optional, free-form
        "mask":       "...",            # optional; requires covers_face
        "covers_face": True,            # optional
        "size_scale": "giant",          # optional; requires scale_prose
        "scale_prose": "...",           # optional; locked into `stature`
        "costumes":   [...],            # optional alternate looks
    }

Curation rules:

* ``species`` is what makes this roster different from a costume list, and it is
  what the constraint engine keys every weapon, dialect and allegiance rule off.
  Get it right and most of the rest follows for free.
* ``signature`` / ``physique`` values must be real options of real fields.
  Free-form fields (``outfit_description``, ``prop``) are not allowed there.
* ``costume`` is free-form prose and DOES carry its article, unlike the garment
  corpus in ``data/fields.py`` -- it is a finished costume, not a phrase to
  compose onto.
* A ``mask`` needs ``covers_face``; a ``scale_prose`` needs ``size_scale``.
  ``tests/validate_data.py`` enforces both.

The roster grows one book at a time (Phase 7 of the pivot). Every one of the
twenty-two novels has entries; the deeper books have more.
"""
from __future__ import annotations

COSPLAYERS: dict[str, dict] = {

    # ===================== Redwall =====================================
    "Matthias": {
        "franchise": "Redwall", "gender": "Male", "species": "mouse",
        "costume": "a green Abbey habit belted with a plain rope girdle, the sleeves "
                   "rolled back to the elbow, worn over a plain undertunic",
        "signature": {"eye_color": "dark brown", "role": "Abbey Champion",
                      "allegiance": "Redwall Abbey"},
        "physique": {"build": "wiry", "stature": "middling", "condition": "fit"},
        "prop": "the great sword of Martin the Warrior, held two-pawed",
        "costumes": ["a green Abbey habit belted with rope, worn by a young novice "
                     "with the hem still too long",
                     {"costume": "a battered warrior's harness of hardened leather over "
                                 "a torn green undertunic, buckled across the chest",
                      "signature": {"expression": "determined"}}],
    },
    "Cornflower": {
        "franchise": "Redwall", "gender": "Female", "species": "mouse",
        "costume": "a soft blue-grey homespun dress with a laced bodice and an apron "
                   "of undyed linen, sleeves pushed to the elbow",
        "signature": {"eye_color": "hazel", "allegiance": "Redwall Abbey"},
        "physique": {"build": "slight", "stature": "small"},
        "prop": "a wide basket of new-baked scones under a cloth",
    },
    "Methuselah": {
        "franchise": "Redwall", "gender": "Male", "species": "mouse",
        "costume": "a much-patched grey habit worn thin at the elbows, with a pair of "
                   "small round spectacles pushed up on the brow",
        "signature": {"role": "Recorder", "allegiance": "Redwall Abbey",
                      "life_stage": "elder"},
        "physique": {"build": "gaunt", "stature": "small"},
        "prop": "a cracked stone tablet and a stub of charcoal",
    },
    "Constance": {
        "franchise": "Redwall", "gender": "Female", "species": "badger",
        "costume": "a plain undyed working smock stretched across enormous shoulders, "
                   "with the sleeves torn away entirely",
        "signature": {"role": "Badger Mother", "allegiance": "Redwall Abbey"},
        "physique": {"build": "heavy-shouldered", "stature": "towering",
                     "condition": "hard-muscled"},
        "prop": "a long ash pole used as a quarterstaff",
        "size_scale": "giant",
        "scale_prose": "towering and slab-shouldered, filling a doorway",
    },
    "Basil Stag Hare": {
        "franchise": "Redwall", "gender": "Male", "species": "hare",
        "costume": "a faded green campaign tunic with tarnished brass buttons and one "
                   "elbow neatly darned, worn with loose marching breeches",
        "signature": {"role": "galloper", "allegiance": "the Long Patrol",
                      "dialect": "hare regimental speech"},
        "physique": {"build": "rangy", "stature": "long-limbed"},
        "prop": "a half-eaten candied chestnut and a look of injured innocence",
    },
    "Jess Squirrel": {
        "franchise": "Redwall", "gender": "Female", "species": "squirrel",
        "costume": "a short russet climbing tunic cut close to the body, with a coil "
                   "of thin rope looped across one shoulder",
        "signature": {"allegiance": "Mossflower woodlander"},
        "physique": {"build": "wiry", "condition": "fit"},
        "prop": "a coil of woven rope",
    },
    "Cluny the Scourge": {
        "franchise": "Redwall", "gender": "Male", "species": "rat",
        "costume": "black rags belted with a broad war-belt, under a battered "
                   "breastplate of scavenged iron plates lashed together",
        "signature": {"role": "vermin warlord", "allegiance": "a vermin horde",
                      "pelt_color": "filthy grey-brown", "pelt_condition": "matted",
                      "eye_color": "one milky blind", "temperament": "cruel",
                      "expression": "cold and appraising"},
        "physique": {"build": "gaunt", "stature": "towering",
                     "condition": "battle-hardened"},
        "prop": "a long war-banner topped with a ferret's skull",
        "mask": "a single burning yellow eye, the other lost behind a ragged socket, "
                "above a long cruel muzzle full of broken yellow teeth",
        "covers_face": True,
        "size_scale": "giant",
        "scale_prose": "towering and slab-shouldered, filling a doorway",
    },
    "Redtooth": {
        "franchise": "Redwall", "gender": "Male", "species": "rat",
        "costume": "greasy sailcloth rags with a stolen brass buckle at the belt",
        "signature": {"role": "horde captain", "allegiance": "a vermin horde",
                      "teeth": "broken yellow teeth"},
        "physique": {"build": "wiry"},
    },
    "Sela": {
        "franchise": "Redwall", "gender": "Female", "species": "fox",
        "costume": "a threadbare cloak of stitched hide over a healer's apron hung "
                   "with small pouches",
        "signature": {"role": "healer", "allegiance": "masterless",
                      "temperament": "cunning"},
        "physique": {"build": "lean"},
        "prop": "a satchel of dried herbs and small clay jars",
    },
    "Abbot Mortimer": {
        "franchise": "Redwall", "gender": "Male", "species": "mouse",
        "costume": "a deep green Abbey habit of fine homespun with wide sleeves and "
                   "a corded girdle",
        "signature": {"role": "Abbot", "allegiance": "Redwall Abbey",
                      "life_stage": "elder", "temperament": "steady and kind"},
        "physique": {"build": "round and comfortable", "stature": "small"},
    },
    "Warbeak": {
        "franchise": "Redwall", "gender": "Female", "species": "sparrow",
        "costume": "a narrow band of woven grass worn as a warrior's circlet, and "
                   "nothing else",
        "signature": {"allegiance": "the Sparra tribe",
                      "dialect": "Sparra clipped speech"},
        "physique": {"build": "slight", "stature": "very small"},
        "size_scale": "tiny",
        "scale_prose": "tiny, no taller than a beaker",
    },

    # ===================== Mossflower ==================================
    "Martin the Warrior": {
        "franchise": "Mossflower", "gender": "Male", "species": "mouse",
        "costume": "a warrior's harness of dark hardened leather buckled over a "
                   "short undyed tunic, with worn hide bindings on the paws",
        "signature": {"eye_color": "grey", "role": "warrior",
                      "allegiance": "Mossflower woodlander",
                      "temperament": "iron-willed", "expression": "determined"},
        "physique": {"build": "lean", "stature": "middling",
                     "condition": "battle-hardened"},
        "prop": "a bright straight-bladed sword with a red pommel stone",
        "costumes": ["a slave's threadbare wrap with a rusted iron collar still "
                     "riveted at the throat",
                     "a warrior's harness of dark hardened leather over a short "
                     "undyed tunic, a travelling cloak thrown back from the shoulders"],
    },
    "Gonff": {
        "franchise": "Mossflower", "gender": "Male", "species": "mouse",
        "costume": "a bright patchwork jerkin in mismatched scraps with far too many "
                   "hidden pockets, over close-cut breeches",
        "signature": {"role": "travelling bard", "temperament": "cheerful",
                      "expression": "a broad grin"},
        "physique": {"build": "slight", "stature": "small"},
        "prop": "a small stolen lute and an entirely innocent expression",
    },
    "Bella of Brockhall": {
        "franchise": "Mossflower", "gender": "Female", "species": "badger",
        "costume": "a heavy quilted robe of undyed wool, wide enough for badger "
                   "shoulders, with deep sleeves",
        "signature": {"life_stage": "elder", "allegiance": "Mossflower woodlander"},
        "physique": {"build": "broad", "stature": "tall"},
        "prop": "a thick bound chronicle held open on one forearm",
    },
    "Tsarmina": {
        "franchise": "Mossflower", "gender": "Female", "species": "wildcat",
        "costume": "a long war-cloak of dark fur clasped at the throat, over a "
                   "close-fitted corselet of overlapping bronze scales",
        "signature": {"role": "vermin warlord", "allegiance": "a vermin horde",
                      "eye_color": "green", "temperament": "cruel",
                      "expression": "scowling"},
        "physique": {"build": "powerfully built", "stature": "tall"},
        "prop": "a long straight sword held loosely at the side",
    },
    "Lady Amber": {
        "franchise": "Mossflower", "gender": "Female", "species": "squirrel",
        "costume": "a short forest-green tunic cut for climbing, with a quiver "
                   "strapped flat against the back",
        "signature": {"allegiance": "a squirrel treetop clan", "role": "treetop scout"},
        "physique": {"build": "wiry", "condition": "fit"},
        "prop": "a tall yew longbow, unstrung and used as a staff",
    },
    "Boar the Fighter": {
        "franchise": "Mossflower", "gender": "Male", "species": "badger",
        "costume": "a forge-blackened war harness of riveted plates over bare fur, "
                   "scorched along one side",
        "signature": {"role": "Badger Lord", "allegiance": "Salamandastron",
                      "condition": "battle-hardened"},
        "physique": {"build": "heavy-shouldered", "stature": "towering"},
        "prop": "a huge single-bladed war axe resting head-down on the stone",
        "size_scale": "giant",
        "scale_prose": "towering and slab-shouldered, filling a doorway",
    },
    "Log-a-Log Big Club": {
        "franchise": "Mossflower", "gender": "Male", "species": "shrew",
        "costume": "a bold checked kilt in clan weave with a wide belt of plaited "
                   "leather, and a bare chest",
        "signature": {"role": "Guosim Log-a-Log", "allegiance": "the Guosim shrews",
                      "dialect": "Guosim shrew bluster"},
        "physique": {"build": "sturdy", "stature": "very small"},
        "prop": "a heavy knotted club",
        "size_scale": "tiny",
        "scale_prose": "tiny, no taller than a beaker",
    },

    # ===================== Mattimeo ====================================
    "Mattimeo": {
        "franchise": "Mattimeo", "gender": "Male", "species": "mouse",
        "costume": "a torn green tunic with a rusted slave collar riveted at the "
                   "throat and a length of broken chain still hanging from it",
        "signature": {"allegiance": "Redwall Abbey", "life_stage": "young",
                      "expression": "determined"},
        "physique": {"build": "slight", "condition": "half-starved"},
    },
    "Slagar the Cruel": {
        "franchise": "Mattimeo", "gender": "Male", "species": "fox",
        "costume": "a full-length motley cloak of clashing patches hung with tiny "
                   "bells that ring with every movement",
        "signature": {"role": "slavemaster", "allegiance": "a vermin horde",
                      "temperament": "cruel"},
        "physique": {"build": "lean", "stature": "tall"},
        "mask": "a hood of bright silk drawn close over a ruined muzzle, showing "
                "only two glittering eyes through its slits",
        "covers_face": True,
        "prop": "a coiled bolas of weighted cords",
    },
    "Orlando the Axe": {
        "franchise": "Mattimeo", "gender": "Male", "species": "badger",
        "costume": "a broad war-kilt of thick hide over bare fur, with heavy "
                   "leather bracers on both forearms",
        "signature": {"allegiance": "Mossflower woodlander", "temperament": "brave to a fault"},
        "physique": {"build": "barrel-chested", "stature": "towering"},
        "prop": "an enormous double-bladed war axe carried over one shoulder",
        "size_scale": "giant",
        "scale_prose": "towering and slab-shouldered, filling a doorway",
    },
    "Auma": {
        "franchise": "Mattimeo", "gender": "Female", "species": "badger",
        "costume": "a simple undyed working smock cut wide across the shoulders",
        "signature": {"allegiance": "Redwall Abbey", "life_stage": "young",
                      "temperament": "steady and kind"},
        "physique": {"build": "sturdy", "stature": "tall"},
    },
    "Jabez Stump": {
        "franchise": "Mattimeo", "gender": "Male", "species": "hedgehog",
        "costume": "a stout leather working apron scorched at the hem, over a "
                   "coarse woollen shirt",
        "signature": {"allegiance": "Mossflower woodlander", "temperament": "gruff but warm"},
        "physique": {"build": "thickset", "stature": "small"},
    },

    # ===================== Mariel of Redwall ===========================
    "Mariel Gullwhacker": {
        "franchise": "Mariel of Redwall", "gender": "Female", "species": "mouse",
        "costume": "a ragged sea-bleached wrap belted with knotted cord, the whole "
                   "of it stiff with salt",
        "signature": {"allegiance": "masterless", "pelt_condition": "sea-salted",
                      "temperament": "quick-tempered", "expression": "fierce"},
        "physique": {"build": "wiry", "condition": "half-starved"},
        "prop": "a length of knotted rope with a heavy iron ring at its end",
    },
    "Dandin": {
        "franchise": "Mariel of Redwall", "gender": "Male", "species": "mouse",
        "costume": "a plain green Abbey tunic worn travel-stained and belted with "
                   "a strip of hide",
        "signature": {"allegiance": "Redwall Abbey", "life_stage": "young"},
        "physique": {"build": "slight"},
        "prop": "a short sword with a plain crossguard",
    },
    "Joseph the Bellmaker": {
        "franchise": "Mariel of Redwall", "gender": "Male", "species": "mouse",
        "costume": "a heavy scorched leather apron over a coarse shirt with the "
                   "sleeves rolled past the elbow",
        "signature": {"allegiance": "Redwall Abbey", "temperament": "patient"},
        "physique": {"build": "thickset", "condition": "hard-muscled"},
        "prop": "a long-handled casting ladle",
    },
    "Gabool the Wild": {
        "franchise": "Mariel of Redwall", "gender": "Male", "species": "searat",
        "costume": "a plundered coat of gold-shot crimson worn open over bare fur, "
                   "with a broad sash of stolen silk knotted at the waist",
        "signature": {"role": "searat corsair", "allegiance": "a corsair ship",
                      "dialect": "searat cant", "ear_rings": "heavy gold hoops",
                      "temperament": "cruel", "expression": "a broad grin"},
        "physique": {"build": "powerfully built", "stature": "tall"},
        "prop": "a curved cutlass with a gold-wound grip",
    },
    "Rawnblade Widestripe": {
        "franchise": "Mariel of Redwall", "gender": "Male", "species": "badger",
        "costume": "a war harness of blackened plates buckled over bare fur, with "
                   "heavy bracers to the elbow",
        "signature": {"role": "Badger Lord", "allegiance": "Salamandastron"},
        "physique": {"build": "heavy-shouldered", "stature": "towering"},
        "prop": "a two-handed greatsword carried point-down",
        "size_scale": "giant",
        "scale_prose": "towering and slab-shouldered, filling a doorway",
    },

    # ===================== Salamandastron ==============================
    "Urthstripe the Strong": {
        "franchise": "Salamandastron", "gender": "Male", "species": "badger",
        "costume": "a broad studded war-belt over bare striped fur, with heavy "
                   "leather bracers scored by old blade cuts",
        "signature": {"role": "Badger Lord", "allegiance": "Salamandastron",
                      "condition": "battle-hardened", "temperament": "iron-willed"},
        "physique": {"build": "barrel-chested", "stature": "towering"},
        "prop": "a long spear with a leaf-shaped head",
        "size_scale": "giant",
        "scale_prose": "towering and slab-shouldered, filling a doorway",
    },
    "Ferahgo the Assassin": {
        "franchise": "Salamandastron", "gender": "Male", "species": "weasel",
        "costume": "a close-cut jerkin of pale hide with a dozen sheathed knives "
                   "strapped flat across the chest",
        "signature": {"role": "assassin", "allegiance": "a vermin horde",
                      "pelt_color": "cream", "temperament": "cunning",
                      "expression": "sly"},
        "physique": {"build": "lean", "condition": "fit"},
        "prop": "a slim throwing knife turned over in one paw",
    },
    "Mara": {
        "franchise": "Salamandastron", "gender": "Female", "species": "badger",
        "costume": "a short working tunic of undyed wool belted with plaited cord",
        "signature": {"allegiance": "Salamandastron", "life_stage": "young"},
        "physique": {"build": "sturdy", "stature": "tall"},
    },
    "Samkim": {
        "franchise": "Salamandastron", "gender": "Male", "species": "squirrel",
        "costume": "a russet climbing tunic with a quiver strapped across the back",
        "signature": {"allegiance": "Redwall Abbey", "life_stage": "young"},
        "physique": {"build": "wiry"},
        "prop": "a longbow held loosely at the side",
    },

    # ===================== Martin the Warrior ==========================
    "Rose of Noonvale": {
        "franchise": "Martin the Warrior", "gender": "Female", "species": "mouse",
        "costume": "a simple sea-worn shift of undyed linen, mended at the shoulder",
        "signature": {"allegiance": "masterless", "temperament": "gentle",
                      "expression": "a warm smile"},
        "physique": {"build": "slight", "stature": "small"},
    },
    "Felldoh": {
        "franchise": "Martin the Warrior", "gender": "Male", "species": "squirrel",
        "costume": "a bare-chested fighting rig with a broad belt and hide "
                   "bindings wrapped up both forearms",
        "signature": {"temperament": "reckless", "expression": "fierce",
                      "condition": "hard-muscled"},
        "physique": {"build": "powerfully built"},
        "prop": "a short throwing javelin balanced in one paw",
    },
    "Brome": {
        "franchise": "Martin the Warrior", "gender": "Male", "species": "mouse",
        "costume": "a plain travelling tunic with a healer's satchel slung across "
                   "the body",
        "signature": {"role": "healer", "life_stage": "young",
                      "temperament": "cautious"},
        "physique": {"build": "slight"},
        "prop": "a satchel of bandage linen and small stoppered jars",
    },
    "Badrang the Tyrant": {
        "franchise": "Martin the Warrior", "gender": "Male", "species": "stoat",
        "costume": "a scavenged corselet of overlapping iron plates over black "
                   "rags, with a heavy studded war-belt",
        "signature": {"role": "vermin warlord", "allegiance": "a vermin horde",
                      "temperament": "cruel"},
        "physique": {"build": "lean", "condition": "battle-hardened"},
        "prop": "a long straight sword with a plain iron guard",
    },

    # ===================== Lord Brocktree =============================
    "Lord Brocktree": {
        "franchise": "Lord Brocktree", "gender": "Male", "species": "badger",
        "costume": "a travel-worn war harness of dark hide with a heavy cloak "
                   "of shaggy pelt thrown back from the shoulders",
        "signature": {"role": "Badger Lord", "allegiance": "Salamandastron",
                      "temperament": "iron-willed", "condition": "road-worn"},
        "physique": {"build": "heavy-shouldered", "stature": "towering"},
        "prop": "a great battleaxe with a haft as thick as a sapling",
        "size_scale": "giant",
        "scale_prose": "towering and slab-shouldered, filling a doorway",
    },
    "Dotti": {
        "franchise": "Lord Brocktree", "gender": "Female", "species": "hare",
        "costume": "a smart green travelling tunic with polished buttons, worn "
                   "with a haversack and a great deal of dignity",
        "signature": {"allegiance": "the Long Patrol",
                      "dialect": "hare regimental speech", "temperament": "vain"},
        "physique": {"build": "rangy", "stature": "long-limbed"},
        "prop": "a small stringed dulcimer carried under one arm",
    },
    "Ungatt Trunn": {
        "franchise": "Lord Brocktree", "gender": "Male", "species": "wildcat",
        "costume": "a long robe of deep blue dyed silk over a fitted scale "
                   "corselet, hung with small charms of bone",
        "signature": {"role": "vermin warlord", "allegiance": "a vermin horde",
                      "pelt_color": "dyed woad blue", "temperament": "vain",
                      "expression": "cold and appraising"},
        "physique": {"build": "powerfully built", "stature": "tall"},
        "prop": "a long staff topped with a blue stone",
    },
    "Stiffener Medick": {
        "franchise": "Lord Brocktree", "gender": "Male", "species": "hare",
        "costume": "a sleeveless training jerkin of scuffed hide with the paws "
                   "bound in strips of linen",
        "signature": {"allegiance": "the Long Patrol",
                      "dialect": "hare regimental speech", "role": "healer"},
        "physique": {"build": "sturdy", "condition": "hard-muscled"},
    },

    # ===================== The Long Patrol ============================
    "Tammo": {
        "franchise": "The Long Patrol", "gender": "Male", "species": "hare",
        "costume": "a green Long Patrol field tunic still stiff and new, worn "
                   "with crossed webbing and a rolled blanket",
        "signature": {"allegiance": "the Long Patrol", "life_stage": "young",
                      "dialect": "hare regimental speech"},
        "physique": {"build": "rangy", "stature": "long-limbed"},
        "prop": "a slim dirk with a bone handle",
    },
    "Damug Warfang": {
        "franchise": "The Long Patrol", "gender": "Male", "species": "rat",
        "costume": "a corselet of scavenged bronze scales over dark rags, with "
                   "a heavy war-belt and bracers of studded hide",
        "signature": {"role": "vermin warlord", "allegiance": "a vermin horde",
                      "temperament": "cruel"},
        "physique": {"build": "powerfully built", "condition": "battle-hardened"},
        "prop": "a long sword with a wolf's-head pommel",
    },
    "Russa Nodrey": {
        "franchise": "The Long Patrol", "gender": "Female", "species": "squirrel",
        "costume": "a much-mended travelling tunic bleached by weather, with a "
                   "small pack slung tight against the back",
        "signature": {"allegiance": "masterless", "condition": "road-worn",
                      "temperament": "gruff but warm"},
        "physique": {"build": "wiry", "stature": "small"},
        "prop": "a polished hardwood walking stick",
    },
    "Major Perigord Habile Sinistra": {
        "franchise": "The Long Patrol", "gender": "Male", "species": "hare",
        "costume": "an immaculate green dress tunic with gold braid at the cuffs "
                   "and a sash across the chest",
        "signature": {"role": "Long Patrol Colonel", "allegiance": "the Long Patrol",
                      "dialect": "hare regimental speech", "posture": "square-shouldered"},
        "physique": {"build": "rangy", "stature": "long-limbed"},
        "prop": "a slender duelling sabre held point-down",
    },

    # ===================== Taggerung ==================================
    "Deyna the Taggerung": {
        "franchise": "Taggerung", "gender": "Male", "species": "otter",
        "costume": "a short kilt of oiled hide with tribal tattoo-work inked "
                   "the length of both forearms",
        "signature": {"allegiance": "a Juska tribe", "markings": "clan tattoos on the forearms",
                      "condition": "hard-muscled", "temperament": "wary"},
        "physique": {"build": "river-lean", "stature": "tall"},
        "prop": "a long javelin held level",
    },
    "Sawney Rath": {
        "franchise": "Taggerung", "gender": "Male", "species": "ferret",
        "costume": "a chieftain's rig of stitched hide hung with beadwork and "
                   "small bones, over bare fur",
        "signature": {"role": "horde captain", "allegiance": "a Juska tribe",
                      "temperament": "quick-tempered"},
        "physique": {"build": "lean"},
        "prop": "a long thin knife turned constantly in one paw",
    },
    "Nimbalo the Slayer": {
        "franchise": "Taggerung", "gender": "Male", "species": "mouse",
        "costume": "an outsized travelling tunic belted twice over to make it fit",
        "signature": {"allegiance": "masterless", "temperament": "boisterous",
                      "expression": "a broad grin"},
        "physique": {"build": "slight", "stature": "very small"},
        "size_scale": "tiny",
        "scale_prose": "tiny, no taller than a beaker",
    },

    # ===================== Triss ======================================
    "Triss": {
        "franchise": "Triss", "gender": "Female", "species": "squirrel",
        "costume": "a slave's threadbare wrap with an iron ring still closed "
                   "about the throat",
        "signature": {"allegiance": "masterless", "condition": "half-starved",
                      "expression": "determined"},
        "physique": {"build": "wiry"},
        "prop": "a straight sword too large for its bearer",
    },
    "Sagitar Sawfang": {
        "franchise": "Triss", "gender": "Female", "species": "rat",
        "costume": "a captain's corselet of black-lacquered plates over close-cut "
                   "dark rags",
        "signature": {"role": "horde captain", "allegiance": "a vermin horde",
                      "temperament": "cruel", "posture": "stiffly formal"},
        "physique": {"build": "lean", "condition": "battle-hardened"},
        "prop": "a barbed whip coiled at the belt",
    },
    "Scarum": {
        "franchise": "Triss", "gender": "Male", "species": "hare",
        "costume": "a rumpled field tunic with the buttons done up wrong and "
                   "crumbs down the front",
        "signature": {"allegiance": "the Long Patrol",
                      "dialect": "hare regimental speech", "temperament": "boisterous"},
        "physique": {"build": "rangy", "stature": "long-limbed"},
        "prop": "an enormous wedge of cheese, mostly eaten",
    },

    # ===================== High Rhulain ===============================
    "Tiria Wildlough": {
        "franchise": "High Rhulain", "gender": "Female", "species": "otter",
        "costume": "a short river-tunic of oiled hide with a green shoulder-cloak "
                   "pinned by a silver brooch",
        "signature": {"allegiance": "an otter holt", "dialect": "otter riverbank drawl",
                      "temperament": "brave to a fault"},
        "physique": {"build": "river-lean", "stature": "tall", "condition": "fit"},
        "prop": "a plaited sling and a pouch of smooth river stones",
    },
    "Leatho Shellhound": {
        "franchise": "High Rhulain", "gender": "Male", "species": "sea otter",
        "costume": "a salt-stiffened wrap belted at the waist, with a length of "
                   "chain still riveted to one wrist",
        "signature": {"allegiance": "masterless", "pelt_condition": "sea-salted",
                      "temperament": "boisterous"},
        "physique": {"build": "powerfully built", "condition": "hard-muscled"},
        "prop": "a heavy iron boat hook",
    },

    # ===================== Rakkety Tam ================================
    "Rakkety Tam MacBurl": {
        "franchise": "Rakkety Tam", "gender": "Male", "species": "squirrel",
        "costume": "a clan-checked plaid pinned at the shoulder over a short "
                   "leather jerkin, worn with a broad belt",
        "signature": {"allegiance": "masterless", "temperament": "loyal",
                      "condition": "battle-hardened"},
        "physique": {"build": "sturdy", "condition": "hard-muscled"},
        "prop": "a long straight claymore carried across the back",
    },
    "Gulo the Savage": {
        # A wolverine in the books, not a marten -- the whole point of him.
        "franchise": "Rakkety Tam", "gender": "Male", "species": "wolverine",
        "costume": "a heavy mantle of matted white fur over bare hide, hung with "
                   "the bones of things better not named",
        "signature": {"role": "vermin warlord", "allegiance": "a Northlands warband",
                      "dialect": "a Northlands growl", "temperament": "cruel",
                      "pelt_condition": "matted"},
        "physique": {"build": "barrel-chested", "stature": "tall"},
        "prop": "a broad-bladed axe crusted dark",
    },

    # ===================== The Sable Quean ============================
    "Vilaya the Sable Quean": {
        "franchise": "The Sable Quean", "gender": "Female", "species": "sable",
        "costume": "a long flowing robe of deep purple over a close-fitted dark "
                   "underdress, the sleeves falling past the paws",
        "signature": {"role": "vermin warlord", "allegiance": "a vermin horde",
                      "temperament": "cunning", "expression": "cold and appraising"},
        "physique": {"build": "lean", "stature": "middling"},
        "mask": "a fine dark veil drawn across the muzzle, leaving only two "
                "long calculating eyes uncovered",
        "covers_face": True,
        "prop": "a slim needle-bladed dagger, its edge dulled with poison",
    },
    "Buckler Kordyne": {
        "franchise": "The Sable Quean", "gender": "Male", "species": "hare",
        "costume": "a plain field tunic with a broad shoulder-belt and the "
                   "sleeves cut short at the elbow",
        "signature": {"allegiance": "Redwall Abbey", "life_stage": "young",
                      "dialect": "hare regimental speech"},
        "physique": {"build": "rangy", "stature": "long-limbed"},
        "prop": "a long straight blade with a plain guard",
    },

    # ===================== Marlfox ====================================
    "Mokkan": {
        "franchise": "Marlfox", "gender": "Male", "species": "Marlfox",
        "costume": "a hooded cloak of shifting grey that blurs at the edges, "
                   "over close-cut dark clothes",
        "signature": {"role": "assassin", "allegiance": "a vermin horde",
                      "pelt_color": "smoke grey", "temperament": "cunning"},
        "physique": {"build": "lean"},
        "mask": "a narrow grey fox face daubed in chalk and ochre until only the "
                "pale colourless eyes read as living",
        "covers_face": True,
        "prop": "a slim dark blade held reversed along the forearm",
    },
    # ===================== Pearls of Lutra ==============================
    "Tansy": {
        "franchise": "Pearls of Lutra", "gender": "Female", "species": "hedgehog",
        "costume": "a soft green Abbey kirtle with an apron of undyed linen, "
                   "the sleeves pushed back past the elbow",
        "signature": {"allegiance": "Redwall Abbey", "role": "Recorder",
                      "temperament": "cunning", "expression": "curious"},
        "physique": {"build": "sturdy", "stature": "small"},
        "prop": "a small drawstring pouch of river pearls",
    },
    "Abbot Durral": {
        "franchise": "Pearls of Lutra", "gender": "Male", "species": "mouse",
        "costume": "a well-worn green Abbey habit with a corded girdle and "
                   "wide sleeves gone soft with washing",
        "signature": {"allegiance": "Redwall Abbey", "role": "Abbot",
                      "life_stage": "elder", "temperament": "steady and kind"},
        "physique": {"build": "slight", "stature": "small"},
    },
    "Ublaz Mad Eyes": {
        "franchise": "Pearls of Lutra", "gender": "Male", "species": "pine marten",
        "costume": "a long robe of plundered purple silk over a fitted corselet "
                   "of overlapping gold scales, worn open at the throat",
        "signature": {"role": "vermin warlord", "allegiance": "a corsair ship",
                      "eye_color": "mismatched", "temperament": "vain",
                      "expression": "cold and appraising"},
        "physique": {"build": "lean", "stature": "tall"},
        "prop": "a slender rapier with a jewelled hilt",
    },
    "Grath Longfletch": {
        "franchise": "Pearls of Lutra", "gender": "Female", "species": "otter",
        "costume": "a short river-tunic of oiled hide with a quiver strapped "
                   "flat against the back",
        "signature": {"allegiance": "masterless", "temperament": "iron-willed",
                      "expression": "fierce"},
        "physique": {"build": "river-lean", "condition": "hard-muscled"},
        "prop": "a tall yew longbow with green-fletched arrows",
    },
    "Romsca": {
        "franchise": "Pearls of Lutra", "gender": "Female", "species": "ferret",
        "costume": "salt-stiff sailcloth breeches and a plundered shirt worn "
                   "open, with a bright stolen sash knotted at the waist",
        "signature": {"allegiance": "a corsair ship", "role": "searat corsair",
                      "temperament": "quick-tempered"},
        "physique": {"build": "wiry", "condition": "hard-muscled"},
        "prop": "a curved boarding cutlass",
    },
    "Rasconza": {
        "franchise": "Pearls of Lutra", "gender": "Male", "species": "fox",
        "costume": "a looted brocade coat worn open over bare fur, hung with "
                   "a dozen sheathed knives on crossed belts",
        "signature": {"allegiance": "a corsair ship", "role": "horde captain",
                      "temperament": "cunning", "expression": "sly"},
        "physique": {"build": "lean"},
        "prop": "a throwing knife turned over and over in one paw",
    },

    # ===================== Doomwyte =====================================
    "Bisky": {
        "franchise": "Doomwyte", "gender": "Male", "species": "mouse",
        "costume": "a plain green Abbey tunic belted with cord, travel-stained "
                   "and torn at one shoulder",
        "signature": {"allegiance": "Redwall Abbey", "life_stage": "young",
                      "temperament": "brave to a fault", "expression": "determined"},
        "physique": {"build": "slight"},
    },
    "Korvus Skurr": {
        "franchise": "Doomwyte", "gender": "Male", "species": "raven",
        "costume": "a hanging cloak of black feathers and knotted cord, strung "
                   "with small pale bones",
        "signature": {"role": "vermin warlord", "allegiance": "a vermin horde",
                      "temperament": "cruel", "expression": "cold and appraising"},
        "physique": {"build": "gaunt", "stature": "tall"},
        "mask": "a great scarred black head with a curved dagger of a beak and "
                "one eye gone milky white",
        "covers_face": True,
    },
    "Zaran the Black": {
        "franchise": "Doomwyte", "gender": "Female", "species": "squirrel",
        "costume": "close-cut black climbing clothes with a bandolier of "
                   "throwing blades across the chest",
        "signature": {"allegiance": "masterless", "pelt_color": "coal black",
                      "temperament": "melancholy", "expression": "grim"},
        "physique": {"build": "wiry", "condition": "hard-muscled"},
        "prop": "a long-handled throwing axe",
    },
    "Samolus Fixa": {
        "franchise": "Doomwyte", "gender": "Male", "species": "mouse",
        "costume": "a much-mended working smock hung with small tools on loops "
                   "of cord",
        "signature": {"allegiance": "Redwall Abbey", "life_stage": "seasoned",
                      "temperament": "gruff but warm"},
        "physique": {"build": "wiry", "stature": "small"},
    },
    "Aluco": {
        "franchise": "Doomwyte", "gender": "Male", "species": "owl",
        "costume": "a broad band of plaited grass worn as a shoulder harness, "
                   "and nothing else",
        "signature": {"allegiance": "Redwall Abbey", "life_stage": "seasoned",
                      "temperament": "solemn", "expression": "level and unhurried"},
        "physique": {"build": "broad", "stature": "tall"},
    },
    "Dubbo": {
        "franchise": "Doomwyte", "gender": "Male", "species": "mole",
        "costume": "an outsized working smock with the sleeves rolled up "
                   "several times over",
        "signature": {"allegiance": "Redwall Abbey", "life_stage": "Dibbun",
                      "role": "Abbey Dibbun", "temperament": "boisterous",
                      "expression": "a broad grin"},
        "physique": {"build": "sturdy", "stature": "very small"},
        "size_scale": "tiny",
        "scale_prose": "tiny, no taller than a beaker",
    },

    # ===================== Loamhedge ====================================
    "Martha Braebuck": {
        "franchise": "Loamhedge", "gender": "Female", "species": "hare",
        "costume": "a soft blue-grey dress with a woollen blanket folded "
                   "across the lap",
        "signature": {"allegiance": "Redwall Abbey", "life_stage": "young",
                      "dialect": "hare regimental speech", "temperament": "patient",
                      "expression": "gentle"},
        "physique": {"build": "slight", "condition": "soft from Abbey living"},
        "prop": "the arms of a wheeled chair, gripped white-knuckled",
    },
    "Bragoon": {
        "franchise": "Loamhedge", "gender": "Male", "species": "otter",
        "costume": "a battered hide harness over bare fur, scarred across the "
                   "chest and cinched with a broad belt",
        "signature": {"allegiance": "masterless", "life_stage": "seasoned",
                      "dialect": "otter riverbank drawl", "temperament": "boisterous",
                      "condition": "battle-hardened"},
        "physique": {"build": "powerfully built", "stature": "tall"},
        "prop": "a heavy curved sword slung across the back",
    },
    "Saro": {
        "franchise": "Loamhedge", "gender": "Female", "species": "squirrel",
        "costume": "a short travel-worn climbing tunic in faded russet with a "
                   "small pack lashed tight at the shoulder",
        "signature": {"allegiance": "masterless", "life_stage": "seasoned",
                      "temperament": "sly", "condition": "road-worn"},
        "physique": {"build": "wiry"},
    },
    "Lonna Bowstripe": {
        "franchise": "Loamhedge", "gender": "Male", "species": "badger",
        "costume": "a broad studded war-belt over bare striped fur, with a "
                   "great quiver of arrows strapped across the back",
        "signature": {"allegiance": "masterless", "temperament": "iron-willed",
                      "condition": "battle-hardened", "expression": "grim"},
        "physique": {"build": "heavy-shouldered", "stature": "towering"},
        "prop": "an enormous yew longbow, taller than most beasts",
        "size_scale": "giant",
        "scale_prose": "towering and slab-shouldered, filling a doorway",
    },
    "Raga Bol": {
        "franchise": "Loamhedge", "gender": "Male", "species": "searat",
        "costume": "salt-stiff sailcloth and stolen finery, hung about with "
                   "gold chain and a broad plundered sash",
        "signature": {"allegiance": "a searat crew", "role": "searat corsair",
                      "dialect": "searat cant", "ear_rings": "heavy gold hoops",
                      "temperament": "cruel"},
        "physique": {"build": "powerfully built", "condition": "battle-hardened"},
        "prop": "a great curved scimitar",
    },
    "Horty Braebuck": {
        "franchise": "Loamhedge", "gender": "Male", "species": "hare",
        "costume": "a rumpled green field tunic with the buttons fastened "
                   "wrong and crumbs down the front",
        "signature": {"allegiance": "Redwall Abbey", "life_stage": "young",
                      "dialect": "hare regimental speech", "temperament": "boisterous"},
        "physique": {"build": "rangy", "stature": "long-limbed"},
        "prop": "an enormous half-eaten pasty",
    },

    # ===================== Outcast of Redwall ===========================
    "Veil Sixclaw": {
        "franchise": "Outcast of Redwall", "gender": "Male", "species": "ferret",
        "costume": "a plain Abbey tunic worn resentfully, too short in the "
                   "sleeve and belted with a scrap of cord",
        "signature": {"allegiance": "Redwall Abbey", "life_stage": "young",
                      "temperament": "sly", "expression": "scowling"},
        "physique": {"build": "wiry", "stature": "short"},
        "prop": "a six-clawed paw held half-hidden at the side",
    },
    "Sunflash the Mace": {
        "franchise": "Outcast of Redwall", "gender": "Male", "species": "badger",
        "costume": "a heavy war harness of dark hide buckled over bare fur, "
                   "the plates scored by old blows",
        "signature": {"role": "Badger Lord", "allegiance": "Salamandastron",
                      "temperament": "iron-willed", "condition": "battle-hardened"},
        "physique": {"build": "barrel-chested", "stature": "towering"},
        "prop": "a great knotted mace of blackened oak",
        "size_scale": "giant",
        "scale_prose": "towering and slab-shouldered, filling a doorway",
    },
    "Swartt Sixclaw": {
        "franchise": "Outcast of Redwall", "gender": "Male", "species": "ferret",
        "costume": "scavenged mail lashed over black rags, with a heavy "
                   "studded war-belt and bracers of studded hide",
        "signature": {"role": "vermin warlord", "allegiance": "a vermin horde",
                      "temperament": "cruel", "expression": "scowling"},
        "physique": {"build": "lean", "condition": "battle-hardened"},
        "prop": "a war-spear hung with the trophies of beaten captains",
    },
    "Bryony": {
        "franchise": "Outcast of Redwall", "gender": "Female", "species": "mouse",
        "costume": "a simple green Abbey dress with a linen apron and the "
                   "sleeves rolled to the elbow",
        "signature": {"allegiance": "Redwall Abbey", "temperament": "gentle",
                      "expression": "kindly"},
        "physique": {"build": "slight", "stature": "small"},
    },
    "Skarlath": {
        "franchise": "Outcast of Redwall", "gender": "Male", "species": "kestrel",
        "costume": "a narrow strap of worked leather about one leg, and "
                   "nothing else",
        "signature": {"allegiance": "Salamandastron", "temperament": "loyal",
                      "expression": "fierce"},
        "physique": {"build": "lean", "stature": "small"},
    },
    "Nightshade": {
        "franchise": "Outcast of Redwall", "gender": "Female", "species": "fox",
        "costume": "a long ragged robe of dark stitched hide hung with feathers, "
                   "beads and small pale bones",
        "signature": {"role": "vermin seer", "allegiance": "a vermin horde",
                      "charm": "a seer's rattle", "temperament": "cunning",
                      "expression": "sly"},
        "physique": {"build": "gaunt"},
    },

    # ===================== The Legend of Luke ===========================
    "Luke the Warrior": {
        "franchise": "The Legend of Luke", "gender": "Male", "species": "mouse",
        "costume": "a warrior's harness of dark hardened leather buckled over "
                   "a short travel-worn tunic",
        "signature": {"allegiance": "masterless", "role": "warrior",
                      "temperament": "iron-willed", "expression": "grim",
                      "condition": "battle-hardened"},
        "physique": {"build": "lean", "stature": "middling"},
        "prop": "a bright straight-bladed sword with a red pommel stone",
    },
    "Vilu Daskar": {
        "franchise": "The Legend of Luke", "gender": "Male", "species": "searat",
        "costume": "a long coat of plundered crimson silk over a blackened "
                   "corselet, with a broad stolen sash",
        "signature": {"role": "searat corsair", "allegiance": "a corsair ship",
                      "dialect": "searat cant", "temperament": "cruel",
                      "expression": "cold and appraising"},
        "physique": {"build": "lean", "stature": "tall"},
        "prop": "a slim curved sword, kept unnaturally bright",
    },
    "Beau Fethringsol Cosfortingham": {
        "franchise": "The Legend of Luke", "gender": "Male", "species": "hare",
        "costume": "a threadbare green dress tunic with tarnished braid, worn "
                   "with immense and entirely unearned dignity",
        "signature": {"allegiance": "masterless", "life_stage": "elder",
                      "dialect": "hare regimental speech", "temperament": "vain",
                      "expression": "smug"},
        "physique": {"build": "rangy", "stature": "long-limbed"},
    },
    "Trimp": {
        "franchise": "The Legend of Luke", "gender": "Female", "species": "hedgehog",
        "costume": "a short travelling dress of undyed homespun with a "
                   "shoulder pack and rolled blanket",
        "signature": {"allegiance": "masterless", "temperament": "cheerful",
                      "condition": "road-worn"},
        "physique": {"build": "sturdy", "stature": "small"},
    },
    "Ranguvar Foeseeker": {
        "franchise": "The Legend of Luke", "gender": "Female", "species": "squirrel",
        "costume": "a bare-armed fighting rig of dark hide with a broad belt "
                   "and hide bindings up both forearms",
        "signature": {"allegiance": "masterless", "pelt_color": "coal black",
                      "eye_color": "red", "temperament": "reckless",
                      "expression": "fierce"},
        "physique": {"build": "powerfully built", "condition": "hard-muscled"},
        "prop": "a pair of long throwing axes",
    },
    "Dulam": {
        "franchise": "The Legend of Luke", "gender": "Male", "species": "mouse",
        "costume": "a plain sea-worn tunic and cut-down breeches, belted with "
                   "a strip of hide",
        "signature": {"allegiance": "masterless", "temperament": "cautious"},
        "physique": {"build": "slight", "condition": "half-starved"},
    },

    # ===================== The Bellmaker ================================
    "Rufe Brush": {
        "franchise": "The Bellmaker", "gender": "Male", "species": "squirrel",
        "costume": "a short climbing tunic in faded green with a coil of thin "
                   "rope across one shoulder",
        "signature": {"allegiance": "Redwall Abbey", "temperament": "loyal"},
        "physique": {"build": "wiry", "condition": "fit"},
    },
    "Finnbarr Galedeep": {
        "franchise": "The Bellmaker", "gender": "Male", "species": "sea otter",
        "costume": "a salt-stiffened wrap belted at the waist over bare fur, "
                   "scarred the length of one flank",
        "signature": {"allegiance": "masterless", "dialect": "otter riverbank drawl",
                      "pelt_condition": "sea-salted", "eye_color": "one milky blind",
                      "temperament": "boisterous"},
        "physique": {"build": "barrel-chested", "condition": "battle-hardened"},
        "prop": "a great double-bladed axe",
    },
    "Urgan Nagru": {
        "franchise": "The Bellmaker", "gender": "Male", "species": "fox",
        "costume": "the whole grey pelt of a wolf worn as a mantle, its skull "
                   "riding the shoulders, over scavenged mail",
        "signature": {"role": "vermin warlord", "allegiance": "a vermin horde",
                      "temperament": "vain", "expression": "cold and appraising"},
        "physique": {"build": "lean", "stature": "tall"},
        "prop": "a long iron-shod war-spear",
    },
    "Silvamord": {
        "franchise": "The Bellmaker", "gender": "Female", "species": "fox",
        "costume": "a fitted robe of dark plundered silk with a corselet of "
                   "small bronze scales beneath",
        "signature": {"role": "horde captain", "allegiance": "a vermin horde",
                      "temperament": "cruel", "expression": "sly"},
        "physique": {"build": "lean"},
        "prop": "a slim poisoned dagger held reversed",
    },
    "Meldrum the Magnificent": {
        "franchise": "The Bellmaker", "gender": "Male", "species": "hare",
        "costume": "a faded green dress tunic with much-polished buttons and "
                   "a shoulder sash worn very straight",
        "signature": {"allegiance": "the Long Patrol", "life_stage": "elder",
                      "dialect": "hare regimental speech", "temperament": "vain",
                      "expression": "stern"},
        "physique": {"build": "rangy", "stature": "long-limbed"},
    },
    "Hon Rosie": {
        "franchise": "The Bellmaker", "gender": "Female", "species": "hare",
        "costume": "a rumpled travelling tunic with a haversack slung across "
                   "the body",
        "signature": {"allegiance": "the Long Patrol",
                      "dialect": "hare regimental speech", "temperament": "boisterous",
                      "expression": "laughing"},
        "physique": {"build": "rangy", "stature": "long-limbed"},
    },

    # ===================== Eulalia! =====================================
    "Gorath the Flame": {
        "franchise": "Eulalia!", "gender": "Male", "species": "badger",
        "costume": "a torn farm smock stretched across enormous shoulders, "
                   "one sleeve gone entirely",
        "signature": {"allegiance": "Salamandastron", "temperament": "iron-willed",
                      "expression": "fierce", "markings": "a white streak where a wound healed"},
        "physique": {"build": "heavy-shouldered", "stature": "towering"},
        "prop": "a long-handled iron pitchfork used as a war-fork",
        "size_scale": "giant",
        "scale_prose": "towering and slab-shouldered, filling a doorway",
    },
    "Vizka Longtooth": {
        "franchise": "Eulalia!", "gender": "Male", "species": "fox",
        "costume": "a plundered coat of bright cloth worn open over a "
                   "scavenged breastplate, hung with stolen trinkets",
        "signature": {"role": "searat corsair", "allegiance": "a corsair ship",
                      "pelt_color": "pale gold", "temperament": "vain",
                      "expression": "a broad grin"},
        "physique": {"build": "powerfully built", "stature": "tall"},
        "prop": "a long iron-headed war-hammer",
    },
    "Maudie Mugsberry Thropple": {
        "franchise": "Eulalia!", "gender": "Female", "species": "hare",
        "costume": "a travel-stained green field tunic with crossed webbing "
                   "and the sleeves cut short at the elbow",
        "signature": {"allegiance": "the Long Patrol",
                      "dialect": "hare regimental speech", "temperament": "boisterous",
                      "expression": "a broad grin"},
        "physique": {"build": "rangy", "condition": "fit"},
        "prop": "two bound paws raised in a boxer's guard",
    },
    "Salixa": {
        "franchise": "Eulalia!", "gender": "Female", "species": "squirrel",
        "costume": "a bright patchwork travelling dress hung with tiny bells "
                   "at the hem",
        "signature": {"allegiance": "masterless", "role": "travelling bard",
                      "temperament": "gentle", "expression": "a warm smile"},
        "physique": {"build": "slight"},
    },
    "Orkwil Prink": {
        "franchise": "Eulalia!", "gender": "Male", "species": "hedgehog",
        "costume": "a much-patched short tunic with far too many pockets, "
                   "every one of them suspiciously full",
        "signature": {"allegiance": "Redwall Abbey", "life_stage": "young",
                      "temperament": "sly", "expression": "smug"},
        "physique": {"build": "sturdy", "stature": "small"},
    },
    "Rangval the Rogue": {
        "franchise": "Eulalia!", "gender": "Male", "species": "squirrel",
        "costume": "a bright ragged motley coat over close-cut breeches, with "
                   "knives tucked wherever a knife will go",
        "signature": {"allegiance": "masterless", "temperament": "cheerful",
                      "expression": "a broad grin"},
        "physique": {"build": "wiry"},
        "prop": "a trio of slim throwing daggers fanned in one paw",
    },

    # ===================== The Rogue Crew ===============================
    "Razzid Wearat": {
        "franchise": "The Rogue Crew", "gender": "Male", "species": "Wearet",
        "costume": "sea-rotted rags belted with cord under a scavenged "
                   "breastplate green with verdigris",
        "signature": {"role": "vermin warlord", "allegiance": "a corsair ship",
                      "temperament": "cruel", "pelt_condition": "matted"},
        "physique": {"build": "barrel-chested", "stature": "towering"},
        "mask": "a lopsided head neither weasel nor rat, one eye burned away "
                "to a seamed white scar and the other yellow and unblinking",
        "covers_face": True,
        "prop": "a long trident taken from a drowned crew",
        "size_scale": "giant",
        "scale_prose": "towering and slab-shouldered, filling a doorway",
    },
    "Rake Nightfur": {
        "franchise": "The Rogue Crew", "gender": "Male", "species": "hare",
        "costume": "a dark clan-checked plaid pinned at the shoulder over a "
                   "close-cut fighting tunic",
        "signature": {"allegiance": "the Long Patrol", "role": "Long Patrol Colonel",
                      "dialect": "hare regimental speech", "pelt_color": "coal black",
                      "temperament": "iron-willed", "expression": "stern"},
        "physique": {"build": "rangy", "stature": "long-limbed"},
        "prop": "two long curved blades, one in each paw",
    },
    "Skor Axehound": {
        "franchise": "The Rogue Crew", "gender": "Male", "species": "otter",
        "costume": "a broad war-belt over bare fur, the chest crossed by old "
                   "white scars",
        "signature": {"allegiance": "an otter holt", "role": "Skipper of Otters",
                      "dialect": "otter riverbank drawl", "pelt_color": "foxy red",
                      "temperament": "boisterous", "condition": "battle-hardened"},
        "physique": {"build": "powerfully built", "stature": "tall"},
        "prop": "a great single-bladed war axe",
    },
    "Uggo Wiltud": {
        "franchise": "The Rogue Crew", "gender": "Male", "species": "hedgehog",
        "costume": "a short Abbey working smock with a conspicuously "
                   "well-filled belt pouch",
        "signature": {"allegiance": "Redwall Abbey", "life_stage": "young",
                      "temperament": "greedy", "expression": "weary"},
        "physique": {"build": "round and comfortable", "stature": "small"},
    },
    "Posy Bunn": {
        "franchise": "The Rogue Crew", "gender": "Female", "species": "hedgehog",
        "costume": "a neat green Abbey kirtle with a linen apron tied twice "
                   "about the waist",
        "signature": {"allegiance": "Redwall Abbey", "life_stage": "young",
                      "temperament": "steady and kind", "expression": "kindly"},
        "physique": {"build": "sturdy", "stature": "small"},
    },
    "Swiffo": {
        "franchise": "The Rogue Crew", "gender": "Male", "species": "sea otter",
        "costume": "a brief salt-stiffened working wrap and nothing more",
        "signature": {"allegiance": "an otter holt", "dialect": "otter riverbank drawl",
                      "pelt_condition": "sea-salted", "temperament": "reckless"},
        "physique": {"build": "river-lean", "condition": "fit"},
    },

    # ===================== Redwall (more) ===============================
    "Friar Hugo": {
        "franchise": "Redwall", "gender": "Male", "species": "mouse",
        "costume": "a flour-dusted Abbey smock with a canvas apron tied twice "
                   "about a very considerable waist",
        "signature": {"allegiance": "Redwall Abbey", "role": "Friar",
                      "temperament": "quick-tempered", "expression": "a warm smile"},
        "physique": {"build": "round and comfortable", "stature": "small"},
        "prop": "a long quill pen used entirely for writing menus",
    },
    "Ambrose Spike": {
        "franchise": "Redwall", "gender": "Male", "species": "hedgehog",
        "costume": "a stained working apron over a coarse shirt, the sleeves "
                   "rolled past the elbow",
        "signature": {"allegiance": "Redwall Abbey", "role": "Cellarhog",
                      "temperament": "gruff but warm"},
        "physique": {"build": "thickset", "stature": "small"},
        "prop": "a wooden tankard of October Ale, freshly drawn",
    },
    "Cheesethief": {
        "franchise": "Redwall", "gender": "Male", "species": "rat",
        "costume": "filthy knotted rags with a stolen brass buckle worn as "
                   "an ornament",
        "signature": {"allegiance": "a vermin horde", "temperament": "sly",
                      "expression": "smug"},
        "physique": {"build": "wiry", "condition": "half-starved"},
    },
    "Silent Sam": {
        "franchise": "Redwall", "gender": "Male", "species": "squirrel",
        "costume": "an outsized green tunic belted twice over, the hem "
                   "dragging on the ground",
        "signature": {"allegiance": "Redwall Abbey", "life_stage": "Dibbun",
                      "role": "Abbey Dibbun", "temperament": "brave to a fault"},
        "physique": {"build": "slight", "stature": "very small"},
        "size_scale": "tiny",
        "scale_prose": "tiny, no taller than a beaker",
    },

    # ===================== Mossflower (more) ============================
    "Columbine": {
        "franchise": "Mossflower", "gender": "Female", "species": "mouse",
        "costume": "a soft cream homespun dress with a laced bodice and a "
                   "shawl folded at the shoulders",
        "signature": {"allegiance": "Mossflower woodlander", "temperament": "gentle",
                      "expression": "a warm smile"},
        "physique": {"build": "slight", "stature": "small"},
    },
    "Skipper of Otters": {
        "franchise": "Mossflower", "gender": "Male", "species": "otter",
        "costume": "a short hide kilt for the water with a broad belt, worn "
                   "over bare fur",
        "signature": {"allegiance": "an otter holt", "role": "Skipper of Otters",
                      "dialect": "otter riverbank drawl", "temperament": "boisterous"},
        "physique": {"build": "powerfully built", "condition": "hard-muscled"},
        "prop": "a plaited sling and a pouch of river stones",
    },
    "Verdauga Greeneyes": {
        "franchise": "Mossflower", "gender": "Male", "species": "wildcat",
        "costume": "a heavy fur-collared robe of dark cloth over a mail shirt "
                   "gone dull with age",
        "signature": {"role": "vermin warlord", "allegiance": "a vermin horde",
                      "eye_color": "green", "life_stage": "elder",
                      "temperament": "cunning"},
        "physique": {"build": "gaunt", "stature": "tall", "condition": "stiff with age"},
    },
    "Gingivere": {
        "franchise": "Mossflower", "gender": "Male", "species": "wildcat",
        "costume": "a plain undyed farm smock, the sleeves rolled and the "
                   "hem worn ragged",
        "signature": {"allegiance": "masterless", "eye_color": "green",
                      "temperament": "gentle", "expression": "kindly"},
        "physique": {"build": "lean", "stature": "tall"},
    },

    # ===================== Mattimeo (more) ==============================
    "Tess Churchmouse": {
        "franchise": "Mattimeo", "gender": "Female", "species": "mouse",
        "costume": "a torn green dress with a rusted slave collar riveted at "
                   "the throat",
        "signature": {"allegiance": "Redwall Abbey", "life_stage": "young",
                      "temperament": "brave to a fault"},
        "physique": {"build": "slight", "condition": "half-starved"},
    },
    "Sister May": {
        "franchise": "Mattimeo", "gender": "Female", "species": "mouse",
        "costume": "a grey Abbey habit with an infirmary apron and small "
                   "pouches hung at the girdle",
        "signature": {"allegiance": "Redwall Abbey", "role": "Infirmary Keeper",
                      "temperament": "patient"},
        "physique": {"build": "slight", "stature": "small"},
        "prop": "a stoppered jar of pale ointment",
    },
    "General Ironbeak": {
        "franchise": "Mattimeo", "gender": "Male", "species": "raven",
        "costume": "a war-harness of knotted cord strung with the small "
                   "trophies of beaten birds",
        "signature": {"role": "vermin warlord", "allegiance": "a Northlands warband",
                      "temperament": "vain", "expression": "cold and appraising"},
        "physique": {"build": "broad", "stature": "tall"},
    },

    # ===================== Salamandastron (more) ========================
    "Thura": {
        "franchise": "Salamandastron", "gender": "Male", "species": "otter",
        "costume": "a short river-rig of oiled hide with a broad belt, worn "
                   "over bare fur",
        "signature": {"allegiance": "an otter holt", "dialect": "otter riverbank drawl",
                      "temperament": "loyal"},
        "physique": {"build": "river-lean", "condition": "fit"},
    },
    "Klitch": {
        "franchise": "Salamandastron", "gender": "Male", "species": "weasel",
        "costume": "a neat close-cut jerkin of pale hide, kept notably "
                   "cleaner than any of his father's crew",
        "signature": {"allegiance": "a vermin horde", "life_stage": "young",
                      "temperament": "cunning", "expression": "sly"},
        "physique": {"build": "lean"},
    },
    "Sapwood": {
        "franchise": "Salamandastron", "gender": "Male", "species": "hare",
        "costume": "a sleeveless training jerkin of scuffed hide with both "
                   "paws bound in strips of linen",
        "signature": {"allegiance": "the Long Patrol", "dialect": "hare regimental speech",
                      "temperament": "gruff but warm", "condition": "hard-muscled"},
        "physique": {"build": "sturdy", "stature": "long-limbed"},
    },

    # ===================== Martin the Warrior (more) ====================
    "Grumm Trencher": {
        "franchise": "Martin the Warrior", "gender": "Male", "species": "mole",
        "costume": "a stout working smock with a great ladle thrust through "
                   "the belt",
        "signature": {"allegiance": "masterless", "dialect": "broad molespeech",
                      "temperament": "steady and kind"},
        "physique": {"build": "thickset", "stature": "small"},
        "prop": "an enormous wooden cooking ladle",
    },
    "Keyla": {
        "franchise": "Martin the Warrior", "gender": "Male", "species": "otter",
        "costume": "threadbare slave rags with rope-scars still raw at both "
                   "wrists",
        "signature": {"allegiance": "masterless", "life_stage": "young",
                      "dialect": "otter riverbank drawl", "condition": "half-starved"},
        "physique": {"build": "river-lean"},
    },
    "Hisk": {
        "franchise": "Martin the Warrior", "gender": "Male", "species": "stoat",
        "costume": "a captain's jerkin of studded hide over dark rags, with "
                   "a coiled whip at the belt",
        "signature": {"role": "slavemaster", "allegiance": "a vermin horde",
                      "temperament": "cruel", "expression": "scowling"},
        "physique": {"build": "lean"},
    },

    # ===================== Lord Brocktree (more) ========================
    "Ruff Tail": {
        "franchise": "Lord Brocktree", "gender": "Male", "species": "otter",
        "costume": "a short hide kilt and a broad belt over bare fur, the "
                   "chest crossed with old white scars",
        "signature": {"allegiance": "an otter holt", "dialect": "otter riverbank drawl",
                      "temperament": "boisterous", "condition": "battle-hardened"},
        "physique": {"build": "powerfully built"},
    },
    "Groddil": {
        "franchise": "Lord Brocktree", "gender": "Male", "species": "fox",
        "costume": "a long ragged seer's robe hung with feathers and small "
                   "bones, dragging at the hem",
        "signature": {"role": "vermin seer", "allegiance": "a vermin horde",
                      "charm": "a seer's rattle", "temperament": "melancholy"},
        "physique": {"build": "stooped", "stature": "short"},
    },

    # ===================== The Long Patrol (more) =======================
    "Lady Cregga Rose Eyes": {
        "franchise": "The Long Patrol", "gender": "Female", "species": "badger",
        "costume": "a heavy war harness of dark riveted plates over bare "
                   "striped fur",
        "signature": {"role": "Badger Mother", "allegiance": "Salamandastron",
                      "eye_color": "red", "temperament": "iron-willed",
                      "expression": "fierce"},
        "physique": {"build": "heavy-shouldered", "stature": "towering"},
        "prop": "a long-hafted battle pike",
        "size_scale": "giant",
        "scale_prose": "towering and slab-shouldered, filling a doorway",
    },
    "Midge Manycoats": {
        "franchise": "The Long Patrol", "gender": "Male", "species": "hare",
        "costume": "a patchwork coat of a dozen mismatched cloths, worn over "
                   "a Patrol field tunic",
        "signature": {"allegiance": "the Long Patrol", "dialect": "hare regimental speech",
                      "temperament": "sly", "expression": "smug"},
        "physique": {"build": "slight", "stature": "long-limbed"},
    },

    # ===================== Mariel of Redwall (more) =====================
    "Saxtus": {
        "franchise": "Mariel of Redwall", "gender": "Male", "species": "mouse",
        "costume": "a neat green Abbey habit with a corded girdle, worn "
                   "carefully straight",
        "signature": {"allegiance": "Redwall Abbey", "role": "Recorder",
                      "temperament": "solemn"},
        "physique": {"build": "slight"},
    },
    "Rawnblade's Bosun": {
        "franchise": "Mariel of Redwall", "gender": "Male", "species": "searat",
        "costume": "salt-stiff sailcloth breeches and a plundered shirt worn "
                   "open to the waist",
        "signature": {"allegiance": "a searat crew", "dialect": "searat cant",
                      "pelt_condition": "sea-salted", "temperament": "greedy"},
        "physique": {"build": "thickset"},
    },

    # ===================== Taggerung (more) =============================
    "Mhera": {
        "franchise": "Taggerung", "gender": "Female", "species": "otter",
        "costume": "a soft green Abbey dress with a linen apron and the "
                   "sleeves pushed back",
        "signature": {"allegiance": "Redwall Abbey", "dialect": "otter riverbank drawl",
                      "temperament": "steady and kind"},
        "physique": {"build": "river-lean"},
    },
    "Vallug Bowbeast": {
        "franchise": "Taggerung", "gender": "Male", "species": "ferret",
        "costume": "a stitched hide jerkin with a great quiver strapped "
                   "flat against the back",
        "signature": {"allegiance": "a Juska tribe", "temperament": "cruel",
                      "markings": "clan tattoos on the forearms"},
        "physique": {"build": "rangy", "stature": "tall"},
        "prop": "a tall horn-tipped hunting bow",
    },

    # ===================== Triss (more) =================================
    "Kroova Wavedog": {
        "franchise": "Triss", "gender": "Male", "species": "sea otter",
        "costume": "a brief salt-stiffened working wrap and a broad hide belt",
        "signature": {"allegiance": "an otter holt", "dialect": "otter riverbank drawl",
                      "pelt_condition": "sea-salted", "temperament": "cheerful"},
        "physique": {"build": "river-lean", "condition": "fit"},
    },
    "Princess Kurda": {
        "franchise": "Triss", "gender": "Female", "species": "ermine",
        "costume": "a fitted white robe with a corselet of small silvered "
                   "scales beneath and a stolen fur mantle",
        "signature": {"role": "horde captain", "allegiance": "a Northlands warband",
                      "dialect": "a Northlands growl", "pelt_color": "snow white",
                      "temperament": "vain", "expression": "cold and appraising"},
        "physique": {"build": "lean"},
        "prop": "a slim duelling sabre",
    },

    # ===================== High Rhulain (more) ==========================
    "Cuthbert Blanedale Frunk": {
        "franchise": "High Rhulain", "gender": "Male", "species": "hare",
        "costume": "a wildly mismatched assembly of corsair finery over a "
                   "Patrol field tunic",
        "signature": {"allegiance": "the Long Patrol", "dialect": "hare regimental speech",
                      "temperament": "reckless", "expression": "a broad grin"},
        "physique": {"build": "rangy", "stature": "long-limbed"},
    },
    "Riggu Felis": {
        "franchise": "High Rhulain", "gender": "Male", "species": "wildcat",
        "costume": "a heavy mail shirt under a war-cloak of dark fur clasped "
                   "at the throat",
        "signature": {"role": "vermin warlord", "allegiance": "a vermin horde",
                      "temperament": "cruel"},
        "physique": {"build": "powerfully built", "stature": "tall"},
        "mask": "a chainmail veil hung across a ruined lower jaw, the face "
                "above it scarred bare of fur",
        "covers_face": True,
    },

    # ===================== Rakkety Tam (more) ===========================
    "Doogy Plumm": {
        "franchise": "Rakkety Tam", "gender": "Male", "species": "squirrel",
        "costume": "a clan-checked plaid pinned at the shoulder over a short "
                   "leather jerkin",
        "signature": {"allegiance": "masterless", "temperament": "boisterous",
                      "expression": "a broad grin"},
        "physique": {"build": "sturdy", "stature": "small"},
        "prop": "a heavy-bladed dirk held low",
    },
    "Armuk Rinn": {
        "franchise": "Rakkety Tam", "gender": "Male", "species": "wolverine",
        "costume": "a mantle of matted white fur over bare hide, hung with "
                   "teeth and knuckle-bones",
        "signature": {"allegiance": "a Northlands warband", "dialect": "a Northlands growl",
                      "temperament": "cruel", "pelt_condition": "matted"},
        "physique": {"build": "barrel-chested", "stature": "tall"},
    },

    # ===================== Marlfox (more) ===============================
    "Dann Reguba": {
        "franchise": "Marlfox", "gender": "Male", "species": "squirrel",
        "costume": "a short climbing tunic in faded green with a quiver "
                   "strapped flat against the back",
        "signature": {"allegiance": "Redwall Abbey", "life_stage": "young",
                      "temperament": "brave to a fault"},
        "physique": {"build": "wiry", "condition": "fit"},
        "prop": "a tall yew longbow",
    },
    "Silth": {
        "franchise": "Marlfox", "gender": "Female", "species": "Marlfox",
        "costume": "a long trailing robe of grey plundered silk, the hem "
                   "grey with dust",
        "signature": {"role": "vermin warlord", "allegiance": "a vermin horde",
                      "pelt_color": "smoke grey", "life_stage": "elder",
                      "temperament": "greedy", "expression": "cold and appraising"},
        "physique": {"build": "gaunt", "condition": "stiff with age"},
    },

    # ===================== The Sable Quean (more) =======================
    "Zwilt the Shade": {
        "franchise": "The Sable Quean", "gender": "Male", "species": "sable",
        "costume": "close-cut black clothes under a long dark cloak that "
                   "takes the light out of a room",
        "signature": {"role": "assassin", "allegiance": "a vermin horde",
                      "temperament": "cruel", "expression": "cold and appraising"},
        "physique": {"build": "lean", "stature": "tall"},
        "prop": "a long straight broadsword carried point-down",
    },
    "Diggs": {
        "franchise": "The Sable Quean", "gender": "Male", "species": "hare",
        "costume": "a Patrol field tunic buttoned wrong, with pastry crumbs "
                   "distributed generously down the front",
        "signature": {"allegiance": "the Long Patrol", "life_stage": "young",
                      "dialect": "hare regimental speech", "temperament": "boisterous"},
        "physique": {"build": "round and comfortable", "stature": "long-limbed"},
    },

    # ===================== Marlfox (more) ===============================
    "Song of Swifts": {
        "franchise": "Marlfox", "gender": "Female", "species": "squirrel",
        "costume": "a short green climbing tunic with a small bound harp "
                   "slung across the back",
        "signature": {"allegiance": "Redwall Abbey", "life_stage": "young",
                      "role": "travelling bard", "temperament": "cheerful",
                      "expression": "a warm smile"},
        "physique": {"build": "wiry"},
        "prop": "a small bound harp cradled in one arm",
    },
    "Lantur": {
        "franchise": "Marlfox", "gender": "Female", "species": "Marlfox",
        "costume": "a close-fitted grey robe that seems to blur at every edge",
        "signature": {"role": "assassin", "allegiance": "a vermin horde",
                      "pelt_color": "smoke grey", "temperament": "cunning",
                      "expression": "sly"},
        "physique": {"build": "lean"},
        "prop": "a slim poisoned needle held between two claws",
    },
    "Dippler": {
        "franchise": "Marlfox", "gender": "Male", "species": "shrew",
        "costume": "a brightly woven Guosim kilt with a broad plaited belt",
        "signature": {"allegiance": "the Guosim shrews", "life_stage": "young",
                      "dialect": "Guosim shrew bluster", "temperament": "quick-tempered"},
        "physique": {"build": "wiry", "stature": "very small"},
        "size_scale": "tiny",
        "scale_prose": "tiny, no taller than a beaker",
    },

    # ===================== High Rhulain (more) ==========================
    "Banya Streamdog": {
        "franchise": "High Rhulain", "gender": "Female", "species": "wildcat",
        "costume": "a corselet of small bronze scales over close-cut dark "
                   "cloth, with a stolen sash at the waist",
        "signature": {"role": "horde captain", "allegiance": "a vermin horde",
                      "eye_color": "green", "temperament": "cruel"},
        "physique": {"build": "lean", "stature": "tall"},
        "prop": "a long curved blade held loose at the side",
    },
    "Pandion Piketalon": {
        "franchise": "High Rhulain", "gender": "Male", "species": "falcon",
        "costume": "a narrow worked strap about one leg, and nothing else",
        "signature": {"allegiance": "masterless", "temperament": "brave to a fault",
                      "expression": "fierce"},
        "physique": {"build": "broad", "stature": "tall"},
    },
    "Sister Sorrel": {
        "franchise": "High Rhulain", "gender": "Female", "species": "hedgehog",
        "costume": "a grey Abbey habit with an infirmary apron and small "
                   "stoppered jars hung at the girdle",
        "signature": {"allegiance": "Redwall Abbey", "role": "Infirmary Keeper",
                      "temperament": "patient", "expression": "kindly"},
        "physique": {"build": "sturdy", "stature": "small"},
    },

    # ===================== Rakkety Tam (more) ===========================
    "Brooky Bank": {
        "franchise": "Rakkety Tam", "gender": "Female", "species": "otter",
        "costume": "a short river-tunic of oiled hide with a broad belt, "
                   "worn cheerfully askew",
        "signature": {"allegiance": "Redwall Abbey", "dialect": "otter riverbank drawl",
                      "temperament": "boisterous", "expression": "laughing"},
        "physique": {"build": "river-lean"},
    },
    "Yoofus Lightpaw": {
        "franchise": "Rakkety Tam", "gender": "Male", "species": "vole",
        "costume": "a much-patched travelling coat with a great many pockets, "
                   "all of them full of things belonging to other beasts",
        "signature": {"allegiance": "masterless", "temperament": "sly",
                      "expression": "a broad grin"},
        "physique": {"build": "round and comfortable", "stature": "small"},
    },

    # ===================== The Sable Quean (more) =======================
    "Flib": {
        "franchise": "The Sable Quean", "gender": "Female", "species": "shrew",
        "costume": "a torn Guosim kilt and a knotted shirt, both worn through "
                   "at the knee and elbow",
        "signature": {"allegiance": "the Guosim shrews", "life_stage": "young",
                      "dialect": "Guosim shrew bluster", "temperament": "quick-tempered",
                      "expression": "scowling"},
        "physique": {"build": "wiry", "stature": "very small"},
        "size_scale": "tiny",
        "scale_prose": "tiny, no taller than a beaker",
    },
    "Jango Bigboat": {
        "franchise": "The Sable Quean", "gender": "Male", "species": "shrew",
        "costume": "a bold checked kilt in clan weave with a wide plaited "
                   "belt and a bare chest",
        "signature": {"allegiance": "the Guosim shrews", "role": "Guosim Log-a-Log",
                      "dialect": "Guosim shrew bluster", "temperament": "gruff but warm"},
        "physique": {"build": "sturdy", "stature": "very small"},
        "prop": "a short broad-bladed rapier",
    },

    # ===================== Taggerung (more) =============================
    "Ruggan Bor": {
        "franchise": "Taggerung", "gender": "Male", "species": "fox",
        "costume": "a fine plundered coat of dark cloth over a scale corselet, "
                   "kept notably clean",
        "signature": {"role": "vermin warlord", "allegiance": "a Juska tribe",
                      "temperament": "vain", "expression": "cold and appraising"},
        "physique": {"build": "lean", "stature": "tall"},
        "prop": "a long straight sword with a chased silver hilt",
    },
    "Filorn": {
        "franchise": "Taggerung", "gender": "Female", "species": "otter",
        "costume": "a soft green Abbey dress with a linen apron and the "
                   "sleeves pushed to the elbow",
        "signature": {"allegiance": "Redwall Abbey", "dialect": "otter riverbank drawl",
                      "temperament": "gentle", "expression": "mournful"},
        "physique": {"build": "river-lean"},
    },

    # ===================== Triss (more) =================================
    "Memm Flackery": {
        "franchise": "Triss", "gender": "Female", "species": "hare",
        "costume": "a Redwall working smock over a Patrol undertunic, with a "
                   "linen apron tied firmly at the back",
        "signature": {"allegiance": "Redwall Abbey", "dialect": "hare regimental speech",
                      "temperament": "boisterous", "expression": "a broad grin"},
        "physique": {"build": "rangy", "stature": "long-limbed"},
    },
    "Malbun Grimp": {
        "franchise": "Triss", "gender": "Female", "species": "mouse",
        "costume": "a grey Abbey habit with a healer's satchel slung across "
                   "the body and spectacles pushed up on the brow",
        "signature": {"allegiance": "Redwall Abbey", "role": "Infirmary Keeper",
                      "life_stage": "seasoned", "temperament": "patient"},
        "physique": {"build": "slight", "stature": "small"},
        "prop": "an open herbal, held flat on one forearm",
    },

    # ===================== Redwall and Mossflower (more women) ==========
    "Abbess Germaine": {
        "franchise": "Mossflower", "gender": "Female", "species": "mouse",
        "costume": "a long habit of undyed homespun with a corded girdle and "
                   "very wide sleeves",
        "signature": {"allegiance": "Redwall Abbey", "role": "Abbess",
                      "life_stage": "elder", "temperament": "iron-willed",
                      "expression": "level and unhurried"},
        "physique": {"build": "slight", "stature": "small"},
        "prop": "a rolled architect's plan of a great abbey",
    },
    "Goody Stickle": {
        "franchise": "Mattimeo", "gender": "Female", "species": "hedgehog",
        "costume": "a broad linen apron over a brown working dress, both "
                   "well dusted with flour",
        "signature": {"allegiance": "Redwall Abbey", "role": "cook",
                      "temperament": "steady and kind", "expression": "kindly"},
        "physique": {"build": "round and comfortable", "stature": "small"},
    },
    "Foremole Gurthstripe": {
        "franchise": "Redwall", "gender": "Male", "species": "mole",
        "costume": "a stout brown working smock with the sleeves rolled back "
                   "over immensely thick shoulders",
        "signature": {"allegiance": "a mole crew", "role": "Foremole",
                      "dialect": "broad molespeech", "temperament": "steady and kind"},
        "physique": {"build": "thickset", "stature": "small"},
    },
    "Winifred the Otter": {
        "franchise": "Redwall", "gender": "Female", "species": "otter",
        "costume": "a short working tunic of oiled hide belted at the waist",
        "signature": {"allegiance": "Redwall Abbey", "dialect": "otter riverbank drawl",
                      "temperament": "loyal", "expression": "determined"},
        "physique": {"build": "river-lean", "condition": "fit"},
        "prop": "a plaited sling and a pouch of smooth river stones",
    },

}


#: The browse axis above the book. Publication arcs rather than order, because
#: an arc is how a reader actually thinks about the roster: the Abbey books, the
#: founding, the mountain, the sea.
_CATEGORY_FRANCHISES: dict[str, tuple[str, ...]] = {
    "The Abbey": (
        "Redwall", "Mattimeo", "Pearls of Lutra", "The Sable Quean", "Doomwyte",
        "Loamhedge", "Triss",
    ),
    "Mossflower & the Founding": (
        "Mossflower", "Martin the Warrior", "The Legend of Luke",
        "Outcast of Redwall",
    ),
    "Salamandastron & the Long Patrol": (
        "Salamandastron", "The Long Patrol", "Lord Brocktree", "Eulalia!",
        "Rakkety Tam",
    ),
    "The Sea & the Isles": (
        "Mariel of Redwall", "The Bellmaker", "High Rhulain", "The Rogue Crew",
        "Marlfox",
    ),
    "The Taggerung Cycle": (
        "Taggerung",
    ),
}

_FRANCHISE_CATEGORY: dict[str, str] = {
    fr: cat for cat, frs in _CATEGORY_FRANCHISES.items() for fr in frs
}
_DEFAULT_CATEGORY = "Movies & TV"


def get_cosplayer_category(franchise: str) -> str:
    """Return the broad category for ``franchise`` (falls back to a sensible default)."""
    return _FRANCHISE_CATEGORY.get(franchise, _DEFAULT_CATEGORY)


def get_cosplayer_categories() -> list[str]:
    """Return the sorted broad categories that actually have characters."""
    return sorted({get_cosplayer_category(e.get("franchise", "")) for e in COSPLAYERS.values()})


def get_cosplayer_names(gender: str | None = None, category: str | None = None) -> list[str]:
    """Return sorted character names, optionally filtered by SOURCE gender and/or category.

    ``gender`` (``"Female"``/``"Male"``) and ``category`` scope the node's "Random — …"
    picks; ``category`` of ``None``/``"Any"`` means no franchise limit. The *person's*
    gender is chosen separately on the IdentityForge node.
    """
    return sorted(
        name for name, entry in COSPLAYERS.items()
        if (gender is None or entry.get("gender") == gender)
        and (category in (None, "Any")
             or get_cosplayer_category(entry.get("franchise", "")) == category)
    )


def get_cosplayer(name: str) -> dict:
    """Return the cosplay record for ``name`` (empty dict if unknown)."""
    return COSPLAYERS.get(name, {})


def get_cosplayer_names_by_gender(gender: str) -> list[str]:
    """Return sorted names whose SOURCE character matches ``gender`` (back-compat shim)."""
    return get_cosplayer_names(gender=gender)


# Merge optional user-supplied cosplayers (./user_options.json, "cosplayers"
# section) so they survive ``git pull``. Done last so user entries can override
# a built-in of the same name and so a user "Male" entry can populate the
# "Random — male" scope.
from .user_options import apply_user_cosplayers  # noqa: E402

apply_user_cosplayers(COSPLAYERS)
