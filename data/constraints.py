"""Coherence rules for Redwall Forge.

Two rule types, and only two. The solver in ``nodes/identity_forge.py``
(``_apply_constraints``) understands nothing else, so every kind of coherence —
including allow-lists — is expressed as one of these.

Exclusion rule (remove impossible values from a field's pool)::

    {
        "type": "exclusion",
        "field": <trigger field>,
        "value": <trigger value>,
        "excludes_field": <target field>,
        "excludes_values": [<value>, ...],
        "reason": <human-readable note>,   # optional, documentation only
    }

Requirement rule (force a field to a specific value)::

    {
        "type": "requirement",
        "field": <trigger field>,
        "value": <trigger value>,
        "requires_field": <target field>,
        "requires_value": <value>,
        "reason": <human-readable note>,   # optional, documentation only
    }

**Allow-lists are written as exclusions of the complement.** Every
``*_BY_*`` table below is inverted into "exclude everything else" at import
time. That way a value added to a pool later is excluded by default rather than
silently acquiring permission everywhere — the safe direction to fail.

**Requirement beats exclusion when a pool would collapse.** An exclusion that
empties a field's pool forces the solver into its contrapositive repair, which
re-rolls the *trigger* and can cycle to the 12-iteration cap. Where a rule has
exactly one legal outcome — a mole fights with its claws, a Dibbun carries no
weapon — it is written as a requirement instead, which the solver satisfies in
one step. ``tests/test_species_shape.py`` pins the species side of that split;
``ConstraintRepairDeadlockTests`` is the canary for the whole rule set.
"""
from __future__ import annotations

try:
    from .fields import (
        ERA_ONLY_VALUES, FIELD_DEFINITIONS, FIXTURE_LIGHTING, INDOOR_LOCATIONS,
        INDOOR_ONLY_LIGHTING, OUTDOOR_LOCATIONS, OUTDOOR_ONLY_LIGHTING,
        STUDIO_BACKDROPS, VOID_ALLOWED_LIGHTING,
    )
    from .redwall_pools import SEASONS_BY_LIFE_STAGE
    from .eras import ERAS
    from .species import (
        SCALE_BY_SPECIES, SIDE_BY_SPECIES, SPECIES, WEAPON_BY_SPECIES,
        dialects_for,
    )
except ImportError:  # pragma: no cover -- standalone/test context
    from data.fields import (
        ERA_ONLY_VALUES, FIELD_DEFINITIONS, FIXTURE_LIGHTING, INDOOR_LOCATIONS,
        INDOOR_ONLY_LIGHTING, OUTDOOR_LOCATIONS, OUTDOOR_ONLY_LIGHTING,
        STUDIO_BACKDROPS, VOID_ALLOWED_LIGHTING,
    )
    from data.redwall_pools import SEASONS_BY_LIFE_STAGE
    from data.eras import ERAS
    from data.species import (
        SCALE_BY_SPECIES, SIDE_BY_SPECIES, SPECIES, WEAPON_BY_SPECIES,
        dialects_for,
    )


def _pool(field: str) -> set[str]:
    """Every option of a field, both genders."""
    meta = FIELD_DEFINITIONS[field]
    return set(meta["female_options"]) | set(meta["male_options"])


CONSTRAINT_RULES: list[dict] = []


# =========================================================================
# Weapons by species
# =========================================================================
#
# The single most Redwall-feeling rule in the pack: a mouse cannot lift a
# badger's battleaxe, and a mole fights with its claws and nothing else.
#
# Species with more than one legal weapon get the complement of their allow-list
# excluded. Species with exactly one get a requirement, because excluding
# thirty-two of thirty-three values leaves a pool of one and any lock on the
# weapon field then drives a contrapositive re-roll of the species itself.

_ALL_WEAPONS = _pool("weapon")

for _species, _allowed in sorted(WEAPON_BY_SPECIES.items()):
    _allowed_set = set(_allowed)
    if len(_allowed_set) == 1:
        CONSTRAINT_RULES.append({
            "type": "requirement", "field": "species", "value": _species,
            "requires_field": "weapon", "requires_value": next(iter(_allowed_set)),
            "reason": f"a {_species} fights with {next(iter(_allowed_set))} "
                      f"and nothing else"})
        continue
    # "no weapon" is the field's ABSENT token, not a weapon. Excluding it makes
    # an unarmed beast of that species a constraint violation, which is both
    # wrong and unreachable-by-design: _maybe_absent and the optional fallback
    # can both put it there after the solver has run.
    # Era weapons (data/eras.py) are nobody's by tradition, so no species bans
    # them: the ``era`` control decides whether they are in the pool at all.
    _banned = sorted(_ALL_WEAPONS - _allowed_set - {"no weapon"}
                     - ERA_ONLY_VALUES.get("weapon", frozenset()))
    if _banned:
        CONSTRAINT_RULES.append({
            "type": "exclusion", "field": "species", "value": _species,
            "excludes_field": "weapon", "excludes_values": _banned,
            "reason": f"a {_species} fights with "
                      f"{', '.join(sorted(_allowed_set))}"})


# =========================================================================
# Dialect by species
# =========================================================================
#
# Canon fixes speech to the beast: moles speak molespeech, hares speak Patrol
# regimental, Guosim shrews bluster. A requirement rather than an exclusion --
# there is exactly one right answer per species, and it costs the solver one
# assignment instead of a twenty-value pool cull.

_ALL_DIALECTS = _pool("dialect")
for _species in sorted(SPECIES):
    _allowed_d = set(dialects_for(_species)) & _ALL_DIALECTS
    _banned = sorted(_ALL_DIALECTS - _allowed_d)
    if _banned:
        CONSTRAINT_RULES.append({
            "type": "exclusion", "field": "species", "value": _species,
            "excludes_field": "dialect", "excludes_values": _banned,
            "reason": f"a {_species} speaks {' or '.join(sorted(_allowed_d))}"})


# =========================================================================
# Allegiance by species
# =========================================================================
#
# Two layers, both deliberately soft enough to leave a wide pool.
#
# 1. Side clash. A goodbeast does not ride with a horde and a vermin does not
#    hold the Abbey. Wild species (owl, adder, pike) are unconstrained: they
#    genuinely go either way in the books.
# 2. Clan membership. The Guosim are shrews, the Long Patrol is hares, a holt is
#    otters. Everyone else is excluded from those specific allegiances.
#
# Not written as a per-species allow-list: three permitted allegiances out of
# fifteen is exactly at the pool floor, and stacking the role rules on top of
# that is how a solver cycle starts.

_VERMIN_ALLEGIANCES = [
    "a searat crew", "a corsair ship", "a vermin horde", "a Juska tribe",
]
_GOODBEAST_ALLEGIANCES = [
    "Redwall Abbey", "the Long Patrol", "Salamandastron", "the Guosim shrews",
    "an otter holt", "the Sparra tribe", "a squirrel treetop clan", "a mole crew",
]

#: Allegiance -> the only species that may claim it.
_CLAN_ALLEGIANCES: dict[str, set[str]] = {
    "the Guosim shrews": {"shrew"},
    "the Long Patrol": {"hare"},
    "an otter holt": {"otter", "sea otter"},
    "a squirrel treetop clan": {"squirrel"},
    "a mole crew": {"mole"},
    "the Sparra tribe": {"sparrow"},
    "Salamandastron": {"badger", "hare", "Bloodwrath badger", "kestrel", "falcon"},
    "a searat crew": {"rat", "searat", "stoat", "weasel", "ferret", "fox", "gull",
                      "polecat", "sand lizard"},
    "a corsair ship": {"searat", "rat", "fox", "ferret", "stoat", "weasel",
                       "sea otter", "gull", "monitor lizard", "pine marten",
                       "sable", "polecat", "Wearet", "toad"},
}

#: Canon side-crossings. The side-clash rule below is a sensible *default* --
#: it stops the randomizer putting a mouse in a horde -- but "the beast raised
#: by the other side" is one of Redwall's central story shapes, and the rule as
#: written made its best-known examples illegal: Veil Sixclaw, the ferret raised
#: at the Abbey, and Deyna, the otter raised by a Juska tribe.
#:
#: Listed rather than special-cased so the combination stays reachable at
#: RANDOM too. That is deliberate: an outcast is a good generator result, not an
#: incoherent one.
_CANON_CROSSINGS: dict[str, set[str]] = {
    "ferret": {"Redwall Abbey"},
    "otter": {"a Juska tribe"},
    "sea otter": {"a corsair ship"},
    "squirrel": {"a Juska tribe"},
    "mouse": {"a corsair ship"},
}

for _species in sorted(SPECIES):
    _banned = set()
    _side = SIDE_BY_SPECIES[_species]
    if _side == "goodbeast":
        _banned |= set(_VERMIN_ALLEGIANCES)
    elif _side == "vermin":
        _banned |= set(_GOODBEAST_ALLEGIANCES)
    _banned -= _CANON_CROSSINGS.get(_species, set())
    for _allegiance, _members in _CLAN_ALLEGIANCES.items():
        if _species not in _members:
            _banned.add(_allegiance)
    _banned &= _pool("allegiance")
    if _banned:
        CONSTRAINT_RULES.append({
            "type": "exclusion", "field": "species", "value": _species,
            "excludes_field": "allegiance", "excludes_values": sorted(_banned),
            "reason": f"a {_species} does not belong to those"})


# =========================================================================
# Roles by allegiance
# =========================================================================
#
# No vermin holds an Abbey, Patrol or Guosim office, and no Abbey beast is a
# slavemaster. Keyed on allegiance rather than species so a redeemed vermin
# (Veil, Blaggut, Romsca) can still be given an Abbey allegiance by hand and
# pick up the roles that go with it.

_ABBEY_ROLES = [
    "Abbot", "Abbess", "Abbey Champion", "Recorder", "Friar", "Cellarhog",
    "Infirmary Keeper", "Gatekeeper", "Bellringer", "Abbey Dibbun",
]
_ORDER_ROLES = [
    "Foremole", "Skipper of Otters", "Guosim Log-a-Log", "Badger Lord",
    "Badger Mother", "Long Patrol Colonel", "Long Patrol runner", "galloper",
    "mountain forge-smith",
]
_VERMIN_ROLES = [
    "vermin warlord", "horde captain", "searat corsair", "slavemaster",
    "vermin seer", "assassin",
]

for _allegiance in _VERMIN_ALLEGIANCES:
    CONSTRAINT_RULES.append({
        "type": "exclusion", "field": "allegiance", "value": _allegiance,
        "excludes_field": "role", "excludes_values": sorted(_ABBEY_ROLES + _ORDER_ROLES),
        "reason": "no vermin holds an Abbey, Patrol, Guosim or mountain office"})

for _allegiance in ("Redwall Abbey", "the Long Patrol", "Salamandastron",
                    "the Guosim shrews", "an otter holt", "a mole crew",
                    "a squirrel treetop clan", "the Sparra tribe"):
    CONSTRAINT_RULES.append({
        "type": "exclusion", "field": "allegiance", "value": _allegiance,
        "excludes_field": "role", "excludes_values": sorted(_VERMIN_ROLES),
        "reason": "a goodbeast order does not appoint warlords or slavemasters"})

#: Roles only one allegiance can hold. Same shape as the clan allegiances.
_ROLE_HOME: dict[str, str] = {
    "Abbot": "Redwall Abbey", "Abbess": "Redwall Abbey",
    "Abbey Champion": "Redwall Abbey", "Recorder": "Redwall Abbey",
    "Friar": "Redwall Abbey", "Cellarhog": "Redwall Abbey",
    "Infirmary Keeper": "Redwall Abbey", "Gatekeeper": "Redwall Abbey",
    "Bellringer": "Redwall Abbey", "Abbey Dibbun": "Redwall Abbey",
    "Foremole": "a mole crew", "Skipper of Otters": "an otter holt",
    "Guosim Log-a-Log": "the Guosim shrews",
    "Long Patrol Colonel": "the Long Patrol",
    "Long Patrol runner": "the Long Patrol", "galloper": "the Long Patrol",
    "Badger Lord": "Salamandastron",
    "mountain forge-smith": "Salamandastron",
}
for _allegiance in sorted(_pool("allegiance")):
    _banned = sorted(r for r, home in _ROLE_HOME.items() if home != _allegiance)
    _banned = [r for r in _banned if r in _pool("role")]
    if _banned:
        CONSTRAINT_RULES.append({
            "type": "exclusion", "field": "allegiance", "value": _allegiance,
            "excludes_field": "role", "excludes_values": _banned,
            "reason": f"those offices are not in the gift of {_allegiance}"})

#: A goodbeast does not hold a vermin office, whatever its allegiance says.
#: Keyed on species as well as allegiance because "masterless" is a legitimate
#: allegiance for a goodbeast and would otherwise leave the vermin roles open --
#: which is how a molewife came out a vermin seer.
for _species, _side in sorted(SIDE_BY_SPECIES.items()):
    if _side != "goodbeast":
        continue
    CONSTRAINT_RULES.append({
        "type": "exclusion", "field": "species", "value": _species,
        "excludes_field": "role", "excludes_values": sorted(_VERMIN_ROLES),
        "reason": f"a {_species} is a goodbeast, not a warlord or a slavemaster"})


#: An Abbot is a mouse, a Foremole is a mole, a Badger Lord is a badger. The
#: books are unambiguous, and a squirrel Foremole reads as a bug.
_ROLE_SPECIES: dict[str, set[str]] = {
    "Foremole": {"mole"},
    "Skipper of Otters": {"otter", "sea otter"},
    "Guosim Log-a-Log": {"shrew"},
    "Badger Lord": {"badger", "Bloodwrath badger"},
    "Badger Mother": {"badger", "Bloodwrath badger"},
    "Cellarhog": {"hedgehog"},
    "treetop scout": {"squirrel"},
    "Long Patrol Colonel": {"hare"},
    "Long Patrol runner": {"hare"},
    "galloper": {"hare"},
}
for _role, _members in sorted(_ROLE_SPECIES.items()):
    _banned = sorted(_pool("species") - _members)
    CONSTRAINT_RULES.append({
        "type": "exclusion", "field": "role", "value": _role,
        "excludes_field": "species", "excludes_values": _banned,
        "reason": f"a {_role} is always {' or '.join(sorted(_members))}"})


# =========================================================================
# Garb by allegiance
# =========================================================================

_GARB_BANNED_BY_ALLEGIANCE: dict[str, list[str]] = {
    "Redwall Abbey": ["corsair plunder", "horde war gear", "vermin rags",
                      "Juska tribal dress", "plundered finery"],
    "the Long Patrol": ["corsair plunder", "horde war gear", "vermin rags",
                        "Abbey habit", "Guosim kilt", "otter holt rig",
                        "Recorder's robe", "cellarer's leathers",
                        "Friar's kitchen dress", "Juska tribal dress",
                        "plundered finery", "Guosim river rig",
                        "Rhulain sea dress", "mole tunnelling smock"],
    "Salamandastron": ["corsair plunder", "horde war gear", "vermin rags",
                       "Abbey habit", "Guosim kilt",
                       "Recorder's robe", "Friar's kitchen dress",
                       "Juska tribal dress", "plundered finery",
                       "Guosim river rig", "Rhulain sea dress"],
    "the Guosim shrews": ["Abbey habit", "corsair plunder", "horde war gear",
                          "Long Patrol tunic", "Long Patrol field kit",
                          "Long Patrol mess dress", "Recorder's robe",
                          "Salamandastron forge gear", "plundered finery",
                          "Juska tribal dress"],
    "an otter holt": ["Abbey habit", "corsair plunder", "horde war gear",
                      "Long Patrol tunic", "Long Patrol field kit",
                      "Long Patrol mess dress", "Recorder's robe",
                      "Salamandastron forge gear", "plundered finery",
                      "Juska tribal dress", "mole tunnelling smock"],
    "a mole crew": ["corsair plunder", "horde war gear", "Long Patrol tunic",
                    "mountain war dress", "Long Patrol mess dress",
                    "Rhulain sea dress", "Juska tribal dress",
                    "plundered finery", "Guosim river rig"],
    "a searat crew": ["Abbey habit", "Abbey working dress", "Long Patrol tunic",
                      "Long Patrol field kit", "Guosim kilt", "otter holt rig",
                      "Recorder's robe", "infirmary dress",
                      "cellarer's leathers", "Friar's kitchen dress",
                      "festival best", "Long Patrol mess dress",
                      "Guosim river rig", "Rhulain sea dress",
                      "Salamandastron forge gear", "herbalist's gathering gear"],
    "a corsair ship": ["Abbey habit", "Abbey working dress", "Long Patrol tunic",
                       "Long Patrol field kit", "Guosim kilt", "otter holt rig",
                      "Recorder's robe", "infirmary dress",
                      "cellarer's leathers", "Friar's kitchen dress",
                      "festival best", "Long Patrol mess dress",
                      "Guosim river rig", "Rhulain sea dress",
                      "Salamandastron forge gear", "herbalist's gathering gear"],
    "a vermin horde": ["Abbey habit", "Abbey working dress", "Long Patrol tunic",
                       "Long Patrol field kit", "Guosim kilt", "otter holt rig",
                      "Recorder's robe", "infirmary dress",
                      "cellarer's leathers", "Friar's kitchen dress",
                      "festival best", "Long Patrol mess dress",
                      "Guosim river rig", "Rhulain sea dress",
                      "Salamandastron forge gear", "herbalist's gathering gear"],
    "a Juska tribe": ["Abbey habit", "Abbey working dress", "Long Patrol tunic",
                      "Long Patrol field kit", "Guosim kilt",
                      "Recorder's robe", "infirmary dress",
                      "cellarer's leathers", "Friar's kitchen dress",
                      "Long Patrol mess dress", "Guosim river rig",
                      "Salamandastron forge gear"],
}
#: 1.7.0 styles, each banned wherever the older style it dresses like is banned.
#: Written as "dresses like" rather than sixteen more entries per allegiance so
#: a new allegiance list only has to think about the original thirty.
_GARB_BANNED_LIKE: dict[str, str] = {
    "Abbey gatekeeper's coat": "Abbey habit",
    "beekeeper's smock": "Abbey working dress",
    "orchard harvest dress": "Abbey working dress",
    "miller's whites": "Abbey working dress",
    "pilgrim's robe": "infirmary dress",
    "Southsward court dress": "festival best",
    "horde captain's coat": "horde war gear",
    "corsair captain's coat": "corsair plunder",
}
for _new_style, _like in _GARB_BANNED_LIKE.items():
    for _banned_garb in _GARB_BANNED_BY_ALLEGIANCE.values():
        if _like in _banned_garb and _new_style not in _banned_garb:
            _banned_garb.append(_new_style)
for _allegiance, _banned_garb in sorted(_GARB_BANNED_BY_ALLEGIANCE.items()):
    _banned = sorted(set(_banned_garb) & _pool("garb_style"))
    if _banned:
        CONSTRAINT_RULES.append({
            "type": "exclusion", "field": "allegiance", "value": _allegiance,
            "excludes_field": "garb_style", "excludes_values": _banned,
            "reason": f"{_allegiance} does not dress like that"})

#: Heavy armour over an Abbey habit or a bard's motley is a costume error, not a
#: character choice.
_UNARMOURED_GARB = ["Abbey habit", "Abbey working dress", "bardic motley",
                    "slave rags", "Recorder's robe", "infirmary dress",
                    "Friar's kitchen dress", "festival best",
                    "mole tunnelling smock", "herbalist's gathering gear",
                    "Long Patrol mess dress", "Rhulain sea dress",
                    # 1.7.0
                    "beekeeper's smock", "orchard harvest dress",
                    "miller's whites", "pilgrim's robe",
                    "Southsward court dress", "seer's tatters",
                    "marsh reed-weave", "desert traveller's wraps"]
#: Anything that reads as a war-fitting rather than a working layer. Kept as an
#: explicit list rather than "everything but no armour" because a padded arming
#: coat under a habit is merely odd, while a cuirass under one is wrong. Every
#: value added to ``ARMOUR`` has to be triaged into this list or deliberately
#: left out of it -- an addition that is silently neither is the bug this
#: comment exists to prevent.
_HEAVY_ARMOUR = ["ring-mail", "a scavenged breastplate", "banded plate",
                 "a scale corselet", "a short mail shirt", "a padded gambeson",
                 "a brigandine of cloth over riveted plates",
                 "lamellar of laced leather plates",
                 "a knee-length mail hauberk", "a jack of plates",
                 "a coat sewn with overlapping tin scraps",
                 "a cuirass of stitched turtle shell",
                 "a mail vest green with age",
                 "a scale shirt of hammered fish-scale bronze",
                 "a breastplate chased with an Abbey leaf",
                 "mismatched half-armour taken off three dead beasts",
                 "a hide coat sewn with bone plates",
                 "a rusted mail hood and shoulders",
                 "a war-harness of studded straps",
                 "plate greaves and a plain cuirass",
                 "an ill-fitting suit taken off a bigger beast",
                 "a burnished bronze breastplate", "blackened splint armour",
                 "a padded arming coat", "ring-sewn leather",
                 "a corselet of dark green enamelled scales",
                 "a chest-plate beaten flat and left unpolished",
                 "a mail shirt worn under a plain tunic",
                 "a great plate harness sized for a badger",
                 # 1.8.0. Left out on purpose, as working layers: the aketon,
                 # buff coat, rope vest, rush cuirass, eelskin and shell
                 # jerkins, sailcloth vest, single pauldron, thong corselet,
                 # fleece war-coat, driftwood breastplate, gorget and spaulders.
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
                 "a coat of plates riveted inside heavy cloth"]
for _style in _UNARMOURED_GARB:
    CONSTRAINT_RULES.append({
        "type": "exclusion", "field": "garb_style", "value": _style,
        "excludes_field": "armour",
        "excludes_values": sorted(set(_HEAVY_ARMOUR) & _pool("armour")),
        "reason": f"{_style} is not worn under plate"})

#: Armour a small beast cannot fill. The species allow-lists already stop a
#: mouse swinging a battleaxe; this is the same rule for what it wears, and it
#: matters more now that ARMOUR carries badger-sized plate.
_OVERSIZED_ARMOUR = ["a great plate harness sized for a badger", "banded plate",
                     "a half-suit of blackened plate",
                     "plate greaves and a plain cuirass",
                     "a knee-length mail hauberk",
                     "a full harness of fluted plate",
                     "a splinted hauberk with plate shoulders"]
#: The inverse: armour written small. On a Badger Lord it reads as a scrap.
_UNDERSIZED_ARMOUR = ["a corselet of woven willow withies",
                      "a shoulder-guard of layered bark",
                      "a hardened clay-and-hide vest", "bark-and-hide armour",
                      "a vest of knotted rope",
                      "a cuirass of woven rushes and pitch",
                      "a breastplate of carved driftwood",
                      "a jerkin sewn with river-mussel shells"]
for _sp, _tier in sorted(SCALE_BY_SPECIES.items()):
    if _tier in ("tiny", "small"):
        _banned = sorted(set(_OVERSIZED_ARMOUR) & _pool("armour"))
        _why = f"a {_tier} beast is swallowed by armour that size"
    elif _tier == "towering":
        _banned = sorted(set(_UNDERSIZED_ARMOUR) & _pool("armour"))
        _why = f"a {_tier} beast could not fasten it across one shoulder"
    else:
        continue
    if _banned:
        CONSTRAINT_RULES.append({
            "type": "exclusion", "field": "species", "value": _sp,
            "excludes_field": "armour", "excludes_values": _banned,
            "reason": _why})

#: A shield taller than its bearer. Same rule as oversized armour; before
#: 1.8.0 a mouse could roll the tower shield.
_OVERSIZED_SHIELDS = ["a tall pavise propped on a spike",
                      "a great tower shield of lashed planks"]
for _sp, _tier in sorted(SCALE_BY_SPECIES.items()):
    _banned = sorted(set(_OVERSIZED_SHIELDS) & _pool("shield"))
    if _tier in ("tiny", "small") and _banned:
        CONSTRAINT_RULES.append({
            "type": "exclusion", "field": "species", "value": _sp,
            "excludes_field": "shield", "excludes_values": _banned,
            "reason": f"a {_tier} beast cannot lift a shield that size"})

#: The two shoe families every garb style draws from.
_SOFT_SHOE = ("bare paws", "soft hide pawwraps", "woven grass sandals",
              "cloth bindings", "rope-soled slippers", "felted overshoes",
              "worn deck shoes", "soft felt house-shoes")
_HARD_SHOE = ("stout travelling boots", "studded war boots",
              "mud-caked field boots", "buckled marching boots",
              "fur-lined winter boots", "clogs of carved beech",
              "a single boot and one bare paw", "sandals cut from old harness leather",
              "wooden pattens")

#: Pawwear by garb style. An allow-list, inverted: war boots under an Abbey
#: habit, or tall sea boots on a mole in a tunnel, both read wrong.
PAWWEAR_BY_STYLE: dict[str, tuple[str, ...]] = {
    "Abbey habit": _SOFT_SHOE,
    "Abbey working dress": _SOFT_SHOE,
    "woodlander homespun": _SOFT_SHOE + ("stout travelling boots",
                                         "clogs of carved beech"),
    "Guosim kilt": _SOFT_SHOE,
    "otter holt rig": ("bare paws", "soft hide pawwraps", "cloth bindings",
                       "rope-soled slippers"),
    "Long Patrol tunic": _HARD_SHOE + ("soft hide pawwraps", "bare paws"),
    "Long Patrol field kit": _HARD_SHOE + ("cloth bindings",),
    "mountain war dress": _HARD_SHOE + ("bare paws", "cloth bindings"),
    "travelling gear": _HARD_SHOE + _SOFT_SHOE,
    "bardic motley": _SOFT_SHOE + ("clogs of carved beech",),
    "vermin rags": ("bare paws", "cloth bindings",
                    "a single boot and one bare paw", "soft hide pawwraps",
                    "sandals cut from old harness leather", "mud-caked field boots"),
    "horde war gear": _HARD_SHOE + ("cloth bindings",),
    "corsair plunder": ("tall sea boots", "bare paws", "cloth bindings",
                        "a single boot and one bare paw",
                        "sandals cut from old harness leather"),
    "slave rags": ("bare paws", "cloth bindings",
                   "a single boot and one bare paw"),
    # -- 1.0.3 styles -------------------------------------------------------
    "Recorder's robe": _SOFT_SHOE,
    "infirmary dress": _SOFT_SHOE,
    "cellarer's leathers": _SOFT_SHOE + ("clogs of carved beech",
                                         "stout travelling boots"),
    "Friar's kitchen dress": _SOFT_SHOE + ("clogs of carved beech",),
    "festival best": _SOFT_SHOE + ("clogs of carved beech",
                                   "stout travelling boots"),
    "mole tunnelling smock": ("bare paws", "cloth bindings",
                              "soft hide pawwraps", "mud-caked field boots",
                              "clogs of carved beech"),
    "herbalist's gathering gear": _SOFT_SHOE + ("stout travelling boots",
                                                "mud-caked field boots"),
    "hunting leathers": ("soft hide pawwraps", "cloth bindings", "bare paws",
                         "stout travelling boots", "mud-caked field boots",
                         "sandals cut from old harness leather"),
    "wanderer's patchwork": _SOFT_SHOE + _HARD_SHOE,
    "Guosim river rig": ("bare paws", "soft hide pawwraps", "cloth bindings",
                         "rope-soled slippers", "woven grass sandals"),
    "Rhulain sea dress": ("bare paws", "soft hide pawwraps",
                          "woven grass sandals", "rope-soled slippers",
                          "cloth bindings"),
    "Long Patrol mess dress": ("buckled marching boots", "studded war boots",
                               "stout travelling boots", "felted overshoes"),
    "Salamandastron forge gear": ("stout travelling boots",
                                  "studded war boots", "mud-caked field boots",
                                  "clogs of carved beech", "bare paws"),
    "Juska tribal dress": ("bare paws", "cloth bindings", "soft hide pawwraps",
                           "sandals cut from old harness leather",
                           "woven grass sandals"),
    "plundered finery": ("tall sea boots", "stout travelling boots",
                         "buckled marching boots", "bare paws",
                         "rope-soled slippers",
                         "sandals cut from old harness leather"),
    "Northlands furs": ("fur-lined winter boots", "stout travelling boots",
                        "studded war boots", "felted overshoes",
                        "cloth bindings"),
    # -- 1.7.0 additions ----------------------------------------------------
    "Abbey gatekeeper's coat": _SOFT_SHOE + ("stout travelling boots",
                                             "clogs of carved beech"),
    "beekeeper's smock": _SOFT_SHOE + ("clogs of carved beech", "wooden pattens",
                                       "mud-caked field boots"),
    "orchard harvest dress": _SOFT_SHOE + ("clogs of carved beech",
                                           "wooden pattens",
                                           "mud-caked field boots"),
    "miller's whites": ("clogs of carved beech", "wooden pattens", "bare paws",
                        "cloth bindings", "soft felt house-shoes",
                        "rope-soled slippers"),
    "squirrel treetop gear": ("bare paws", "bark-soled treetop slippers",
                              "soft hide pawwraps", "cloth bindings",
                              "woven grass sandals"),
    "tinker's pack-coat": _SOFT_SHOE + _HARD_SHOE,
    "pilgrim's robe": ("bare paws", "woven grass sandals", "cloth bindings",
                       "rope-soled slippers", "wrapped desert sandals",
                       "sandals cut from old harness leather",
                       "stout travelling boots"),
    "winter wools": ("fur-lined winter boots", "felted overshoes",
                     "stout travelling boots", "soft felt house-shoes",
                     "clogs of carved beech", "wooden pattens"),
    "marsh reed-weave": ("bare paws", "woven grass sandals", "cloth bindings",
                         "soft hide pawwraps", "wooden pattens"),
    "seer's tatters": ("bare paws", "cloth bindings", "soft hide pawwraps",
                       "woven grass sandals", "rope-soled slippers",
                       "a single boot and one bare paw"),
    "desert traveller's wraps": ("wrapped desert sandals", "woven grass sandals",
                                 "cloth bindings", "soft hide pawwraps",
                                 "sandals cut from old harness leather",
                                 "bare paws"),
    "fisher's oilskins": ("waxed fisher's boots", "tall sea boots", "bare paws",
                          "worn deck shoes", "rope-soled slippers",
                          "wooden pattens"),
    "highland tartan": ("laced highland brogues", "bare paws",
                       "stout travelling boots", "soft hide pawwraps",
                       "buckled marching boots", "fur-lined winter boots"),
    "Southsward court dress": ("soft felt house-shoes", "rope-soled slippers",
                               "buckled marching boots", "laced highland brogues",
                               "soft hide pawwraps"),
    "horde captain's coat": _HARD_SHOE + ("tall sea boots", "bare paws"),
    "corsair captain's coat": ("tall sea boots", "buckled marching boots",
                               "worn deck shoes", "bare paws",
                               "a single boot and one bare paw",
                               "waxed fisher's boots"),
}
for _era in ERAS.values():
    PAWWEAR_BY_STYLE.update(_era["pawwear_by_style"])
    # An era's cloth by style, inverted into exclusions like every allow-list
    # here. Only the era's own fabrics are excluded: a Redwall fabric is
    # already out of an era roll's pool.
    _era_fabrics = set(_era["pools"].get("garb_fabric", ()))
    for _style, _cloth in _era.get("fabric_by_style", {}).items():
        _unknown = set(_cloth) - _era_fabrics
        if _unknown or _style not in _era["garb"]:
            raise ValueError(f"fabric_by_style[{_style!r}] names unknown {sorted(_unknown)}")
        _banned = sorted(_era_fabrics - set(_cloth))
        if _banned:
            CONSTRAINT_RULES.append({
                "type": "exclusion", "field": "garb_style", "value": _style,
                "excludes_field": "garb_fabric", "excludes_values": _banned,
                "reason": f"{_style} is cut from {', '.join(_cloth)}"})
    # Gear by style: a style never rolls gear that shares no kind with it.
    _style_kinds = _era.get("style_kinds", {})
    if set(_style_kinds) - set(_era["garb"]) or (
            _style_kinds and set(_era["garb"]) - set(_style_kinds)):
        raise ValueError("style_kinds must name every style of its era, and only those")
    _known_kinds = {k for kinds in _style_kinds.values() for k in kinds}
    for _field, _by_value in _era.get("gear_kinds", {}).items():
        _stray = set(_by_value) - set(_era["pools"].get(_field, ()))
        _odd = {k for kinds in _by_value.values() for k in kinds} - _known_kinds
        if _stray or _odd:
            raise ValueError(f"gear_kinds[{_field!r}] names unknown {sorted(_stray | _odd)}")
        for _style, _kinds in _style_kinds.items():
            _banned = sorted(v for v, kinds in _by_value.items()
                             if not set(kinds) & set(_kinds))
            if _banned:
                CONSTRAINT_RULES.append({
                    "type": "exclusion", "field": "garb_style", "value": _style,
                    "excludes_field": _field, "excludes_values": _banned,
                    "reason": f"that {_field} does not go with {_style}"})

#: Every garb style needs a pawwear allow-list. A missing key is not an error
#: anywhere else -- it is simply no rule -- so the 1.0.3 style additions would
#: have shipped with war boots under an infirmary smock and nothing would have
#: gone red. Assert it instead.
_STYLES_WITHOUT_PAWWEAR = sorted(_pool("garb_style") - set(PAWWEAR_BY_STYLE))
if _STYLES_WITHOUT_PAWWEAR:
    raise AssertionError(
        f"garb style(s) with no PAWWEAR_BY_STYLE allow-list: "
        f"{_STYLES_WITHOUT_PAWWEAR}. Add one, or the style draws from the "
        f"whole pawwear pool and pairs war boots with an Abbey habit.")
_ALL_PAWWEAR = _pool("pawwear")
for _style, _allowed_pw in sorted(PAWWEAR_BY_STYLE.items()):
    # "bare paws" is never banned: it is what every random roll ends up in
    # (see generate_character), so a style that banned it would be broken by
    # its own beasts. The lists still decide which LOCKED footwear a style takes.
    _banned = sorted(_ALL_PAWWEAR - set(_allowed_pw) - {"bare paws"})
    if _banned:
        CONSTRAINT_RULES.append({
            "type": "exclusion", "field": "garb_style", "value": _style,
            "excludes_field": "pawwear", "excludes_values": _banned,
            "reason": f"{_style} goes with {', '.join(sorted(_allowed_pw))}"})


# =========================================================================
# Life stage
# =========================================================================
#
# The season count and the life stage are two views of one fact, so they must
# agree. Written as exclusions of the other buckets rather than a requirement,
# because each bucket has three to five legal values and the variety matters.

for _stage, _seasons in sorted(SEASONS_BY_LIFE_STAGE.items()):
    _banned = sorted(_pool("age_seasons") - set(_seasons))
    if _banned:
        CONSTRAINT_RULES.append({
            "type": "exclusion", "field": "life_stage", "value": _stage,
            "excludes_field": "age_seasons", "excludes_values": _banned,
            "reason": f"a {_stage} is {' or '.join(_seasons)} seasons old"})

# A requirement, not an exclusion of every martial weapon: several species have
# an all-martial allow-list, so the exclusion would empty their pool outright.
CONSTRAINT_RULES.append({
    "type": "requirement", "field": "life_stage", "value": "Dibbun",
    "requires_field": "weapon", "requires_value": "no weapon",
    "reason": "an Abbey infant carries no weapon"})
CONSTRAINT_RULES.append({
    "type": "requirement", "field": "life_stage", "value": "Dibbun",
    "requires_field": "armour", "requires_value": "no armour",
    "reason": "an Abbey infant wears no armour"})
CONSTRAINT_RULES.append({
    "type": "requirement", "field": "role", "value": "Abbey Dibbun",
    "requires_field": "life_stage", "requires_value": "Dibbun",
    "reason": "a Dibbun is by definition an Abbey infant"})
CONSTRAINT_RULES.append({
    "type": "exclusion", "field": "life_stage", "value": "Dibbun",
    "excludes_field": "battle_scars",
    "excludes_values": sorted(_pool("battle_scars") - {"no battle scars"}),
    "reason": "an infant has not been to war"})


#: Age coherence at the infant end. A Dibbun is two to six seasons old, so a
#: pelt "patchy with age", "worn-down old teeth" or a body "stiff with age" is a
#: flat contradiction with the lead sentence -- and the lead sentence is the part
#: a reader and a t2i model both weight hardest.
#:
#: Only the infant end is gated. An elder rolling an unmarked pelt is merely
#: unremarkable rather than wrong, and culling it would cost variety for nothing.
_AGED_VALUES: dict[str, list[str]] = {
    "pelt_condition": ['patchy with age'],
    "teeth": ['worn-down old teeth', 'broken yellow teeth', 'a chipped tooth'],
    "whiskers": ['drooping grey whiskers', 'singed whiskers', 'sparse whiskers'],
    "condition": ['stiff with age', 'battle-hardened', 'road-worn', 'half-starved'],
    "brow": ['a scarred brow', 'a permanently furrowed brow'],
    "muzzle": ['a greying muzzle', 'a scarred and crooked muzzle'],
    "posture": ['leaning on a staff'],
    "paws_claws": ['scarred and thickened paws', 'calloused paws'],
}
for _field, _values in sorted(_AGED_VALUES.items()):
    _banned = sorted(set(_values) & _pool(_field))
    if _banned:
        CONSTRAINT_RULES.append({
            "type": "exclusion", "field": "life_stage", "value": "Dibbun",
            "excludes_field": _field, "excludes_values": _banned,
            "reason": "an infant has not lived long enough for that"})

#: The same gate at the "young" end, but shorter. A young beast can be scarred
#: and weather-beaten -- Mariel and Triss both are -- so only the values that
#: state actual AGE are culled, not the ones that state hard living.
_ELDERLY_ONLY: dict[str, list[str]] = {
    "pelt_condition": ["patchy with age"],
    "teeth": ["worn-down old teeth"],
    "condition": ["stiff with age"],
    "muzzle": ["a greying muzzle"],
    "posture": ["leaning on a staff"],
    "whiskers": ["drooping grey whiskers"],
}
for _stage in ("Dibbun", "young"):
    for _field, _values in sorted(_ELDERLY_ONLY.items()):
        _banned = sorted(set(_values) & _pool(_field))
        if _banned:
            CONSTRAINT_RULES.append({
                "type": "exclusion", "field": "life_stage", "value": _stage,
                "excludes_field": _field, "excludes_values": _banned,
                "reason": f"a {_stage} beast is not aged"})

#: An infant is small. "A very young otter kit ... towering" is a contradiction
#: two words from the subject noun, which is the highest-attention part of the
#: whole prompt.
CONSTRAINT_RULES.append({
    "type": "exclusion", "field": "life_stage", "value": "Dibbun",
    "excludes_field": "stature",
    "excludes_values": sorted(_pool("stature") - {"very small", "small", "short"}),
    "reason": "an infant is small"})
CONSTRAINT_RULES.append({
    "type": "exclusion", "field": "life_stage", "value": "Dibbun",
    "excludes_field": "build",
    "excludes_values": sorted(_pool("build") & {
        "heavy-shouldered", "barrel-chested", "powerfully built", "broad",
        "thickset", "gaunt", "stooped"}),
    "reason": "an infant is not heavy-set or stooped"})

#: An infant carries no gear either. The weapon and armour requirements are
#: above; these are the rest of the kit.
for _field, _absent in (("sidearm", "no sidearm"), ("shield", "no shield"),
                        ("markings", "no markings")):
    CONSTRAINT_RULES.append({
        "type": "requirement", "field": "life_stage", "value": "Dibbun",
        "requires_field": _field, "requires_value": _absent,
        "reason": "an Abbey infant carries no gear and bears no marks"})

#: A mole's digging cap is a mole's. The same one-species-owns-it shape as the
#: role rules, applied to the two headgear values that name their wearer.
for _item, _owners in (("a mole's digging cap", {"mole"}),
                       ("a feathered corsair hat",
                        {"searat", "rat", "fox", "ferret", "stoat", "weasel",
                         "sea otter", "gull", "monitor lizard"})):
    if _item not in _pool("headgear"):
        continue
    for _species in sorted(_pool("species") - _owners):
        CONSTRAINT_RULES.append({
            "type": "exclusion", "field": "species", "value": _species,
            "excludes_field": "headgear", "excludes_values": [_item],
            "reason": f"{_item} is not a {_species}'s"})


# =========================================================================
# Location x lighting coherence
# =========================================================================
#
# Three layers, generated per location so the solver sees flat value lists:
#
# 1. Indoors cannot have open-sky light; outdoors cannot have a window slit.
# 2. Fixture light needs the fixture. Firelight needs a hearth, forge-glare
#    needs the forge, stained glass needs the Abbey. Written as an allow-list
#    inverted per location, so a location added later has no fixtures until it
#    is deliberately added to a set in fields.py -- the safe default.
# 3. A plain backdrop has no world at all, so only studio-neutral light.

_ALL_LIGHTING = _pool("lighting")

for _location in sorted(INDOOR_LOCATIONS):
    _banned = sorted(OUTDOOR_ONLY_LIGHTING & _ALL_LIGHTING)
    if _banned:
        CONSTRAINT_RULES.append({
            "type": "exclusion", "field": "location", "value": _location,
            "excludes_field": "lighting", "excludes_values": _banned,
            "reason": "no open-sky light indoors"})

for _location in sorted(OUTDOOR_LOCATIONS):
    _banned = sorted(INDOOR_ONLY_LIGHTING & _ALL_LIGHTING)
    if _banned:
        CONSTRAINT_RULES.append({
            "type": "exclusion", "field": "location", "value": _location,
            "excludes_field": "lighting", "excludes_values": _banned,
            "reason": "no window light without a window"})

for _location in sorted(set(INDOOR_LOCATIONS) | set(OUTDOOR_LOCATIONS)):
    _banned = sorted(
        light for light, homes in FIXTURE_LIGHTING.items()
        if _location not in homes and light in _ALL_LIGHTING)
    if _banned:
        CONSTRAINT_RULES.append({
            "type": "exclusion", "field": "location", "value": _location,
            "excludes_field": "lighting", "excludes_values": _banned,
            "reason": "that light needs a fixture this place does not have"})

for _backdrop in sorted(STUDIO_BACKDROPS):
    _banned = sorted(_ALL_LIGHTING - VOID_ALLOWED_LIGHTING)
    if _banned:
        CONSTRAINT_RULES.append({
            "type": "exclusion", "field": "location", "value": _backdrop,
            "excludes_field": "lighting", "excludes_values": _banned,
            "reason": "a plain backdrop has no world to light it"})
    CONSTRAINT_RULES.append({
        "type": "exclusion", "field": "location", "value": _backdrop,
        "excludes_field": "season",
        "excludes_values": sorted(_pool("season") - {"summer"}),
        "reason": "a plain backdrop has no season; summer is the neutral default"})


# =========================================================================
# Adornment coherence
# =========================================================================

#: A beast in slave rags owns nothing. This is the one place the books are
#: consistently pointed about jewellery.
for _field, _absent in (("medallion", "no medallion"), ("ear_rings", "no ear-rings"),
                        ("arm_ring", "no arm-ring"), ("tail_ring", "no tail-ring"),
                        ("charm", "no charm"), ("badge", "no badge"),
                        ("back_carried", "nothing on the back"),
                        ("surcoat", "no over-layer")):
    CONSTRAINT_RULES.append({
        "type": "requirement", "field": "garb_style", "value": "slave rags",
        "requires_field": _field, "requires_value": _absent,
        "reason": "a slave owns nothing worth wearing"})

#: An Abbey habit is a vow of simplicity, not a display case.
CONSTRAINT_RULES.append({
    "type": "exclusion", "field": "garb_style", "value": "Abbey habit",
    "excludes_field": "medallion",
    "excludes_values": ["a heavy gold locket, plainly stolen"],
    "reason": "an Abbey habit does not come with stolen gold"})

#: Tail rings need a tail worth ringing.
CONSTRAINT_RULES.append({
    "type": "requirement", "field": "tail", "value": "no tail to speak of",
    "requires_field": "tail_ring", "requires_value": "no tail-ring",
    "reason": "no tail, no tail-ring"})


# =========================================================================
# Tails and paws by species
# =========================================================================
#
# The last two axes where a flat draw produced an obviously wrong silhouette:
# a mouse with an otter's rudder tail, a badger with a whip. Allow-lists again,
# kept three or four values wide so a scarred or half-docked tail is still
# reachable -- the point is the shape of the tail, not its condition.

_LONG_THIN = ("a long thin tail", "a whip-thin tail",
              "a scarred and half-docked tail", "a sleek tapering tail",
              "a tail kinked by an old break")
_BRUSH = ("a great bushy brush", "a plumed tail carried high",
          "a scarred and half-docked tail", "a ragged, half-chewed brush",
          "a tail thick with winter fur")
_RUDDER = ("a thick rudder tail", "a scarred and half-docked tail",
           "a heavy scaled tail", "a sleek tapering tail")
_STUB = ("a short stub of a tail", "no tail to speak of",
         "a scarred and half-docked tail", "a stub bandaged at the tip",
         "a curled tail")
_COIL = ("a heavy scaled tail", "a long thin tail", "no tail to speak of",
         "a sleek tapering tail")

TAIL_BY_SPECIES: dict[str, tuple[str, ...]] = {
    "mouse": _LONG_THIN, "rat": _LONG_THIN, "searat": _LONG_THIN,
    "vole": _STUB, "shrew": _LONG_THIN, "watervole": _LONG_THIN,
    "squirrel": _BRUSH, "fox": _BRUSH, "pine marten": _BRUSH,
    "sable": _BRUSH, "Marlfox": _BRUSH,
    "otter": _RUDDER, "sea otter": _RUDDER, "beaver": _RUDDER,
    "hedgehog": _STUB, "mole": _STUB, "badger": _STUB,
    "Bloodwrath badger": _STUB, "hare": _STUB, "Wearet": _RUDDER,
    "stoat": _LONG_THIN, "weasel": _LONG_THIN, "ermine": _LONG_THIN,
    "ferret": _BRUSH,
    "wildcat": _BRUSH,
    "adder": _COIL, "grass snake": _COIL, "giant adder": _COIL,
    "Deepcoiler": _COIL, "monitor lizard": _RUDDER, "toad": _STUB,
    "newt": _COIL, "pike": _RUDDER,
    "sparrow": _STUB, "owl": _STUB, "magpie": _BRUSH, "raven": _STUB,
    "gull": _STUB, "falcon": _STUB, "heron": _STUB,
    # -- Phase 5 --
    "dormouse": _LONG_THIN, "harvest mouse": _LONG_THIN,
    "water shrew": _RUDDER, "mountain hare": _STUB,
    "polecat": _BRUSH, "wolverine": _BRUSH, "painted rat": _LONG_THIN,
    "crow": _STUB, "rook": _STUB, "kestrel": _STUB, "robin": _STUB,
    "eel": _COIL, "frog": _STUB, "sand lizard": _LONG_THIN,
    "Gloomer": _RUDDER,
}

_DEFT = ("neat deft paws", "small nimble paws", "scarred and thickened paws",
         "delicate long-fingered paws", "ink-stained paws",
         "paws bound in strips of linen")
_DIGGER = ("broad digging claws", "heavy blunt-clawed paws",
           "scarred and thickened paws", "cracked and weather-split paws",
           "soot-blackened paws")
_WEBBED = ("webbed paws", "calloused paws", "scarred and thickened paws",
           "paws hardened by rope and oar")
_HOOKED = ("long hooked claws", "calloused paws", "scarred and thickened paws",
           "cracked and weather-split paws")
_HEAVY = ("heavy blunt-clawed paws", "calloused paws",
          "scarred and thickened paws", "paws hardened by rope and oar",
          "soot-blackened paws")

PAWS_BY_SPECIES: dict[str, tuple[str, ...]] = {
    "mouse": _DEFT, "shrew": _DEFT, "vole": _DEFT, "squirrel": _DEFT,
    "hedgehog": _DIGGER, "mole": _DIGGER,
    "otter": _WEBBED, "sea otter": _WEBBED, "beaver": _WEBBED,
    "watervole": _WEBBED, "toad": _WEBBED, "newt": _WEBBED,
    "badger": _HEAVY, "Bloodwrath badger": _HEAVY, "Wearet": _HEAVY,
    "hare": _DEFT, "wildcat": _HOOKED, "pine marten": _HOOKED,
    "sable": _HOOKED, "Marlfox": _HOOKED, "fox": _HOOKED,
    "rat": _HOOKED, "searat": _HOOKED, "stoat": _DEFT, "weasel": _DEFT,
    "ermine": _DEFT, "ferret": _HEAVY, "monitor lizard": _HOOKED,
    # -- Phase 5 --
    "dormouse": _DEFT, "harvest mouse": _DEFT, "water shrew": _WEBBED,
    "mountain hare": _DEFT, "polecat": _HEAVY, "wolverine": _HOOKED,
    "painted rat": _HOOKED, "frog": _WEBBED, "sand lizard": _HOOKED,
    "Gloomer": _WEBBED,
}

for _table, _field in ((TAIL_BY_SPECIES, "tail"), (PAWS_BY_SPECIES, "paws_claws")):
    _all = _pool(_field)
    for _species, _allowed in sorted(_table.items()):
        if _species not in _pool("species"):
            continue
        _banned = sorted(_all - set(_allowed))
        if _banned:
            CONSTRAINT_RULES.append({
                "type": "exclusion", "field": "species", "value": _species,
                "excludes_field": _field, "excludes_values": _banned,
                "reason": f"a {_species} does not have that {_field}"})


#: A badge names its wearer's allegiance out loud, so it has to agree with one.
#: Written as an allow-list per allegiance, inverted like the rest.
_BADGE_HOME: dict[str, str] = {
    "an Abbey leaf-and-bell badge": "Redwall Abbey",
    "a Recorder's quill pinned at the breast": "Redwall Abbey",
    "a champion's oak-leaf clasp": "Redwall Abbey",
    "a Long Patrol shoulder flash": "the Long Patrol",
    "a Salamandastron flame token": "Salamandastron",
    "a Guosim clan knot": "the Guosim shrews",
    "a holt-mark burned into a leather tag": "an otter holt",
    "a Foremole's badge of office": "a mole crew",
    "a mole crew's dig-mark": "a mole crew",
    "a Sparra feather-token": "the Sparra tribe",
    "a horde captain's iron sigil": "a vermin horde",
    "a slave-master's tally ring": "a vermin horde",
    "a corsair crew's brand": "a corsair ship",
    "a Juska tribe cord of dyed beads": "a Juska tribe",
}
for _allegiance in sorted(_pool("allegiance")):
    _banned = sorted(b for b, home in _BADGE_HOME.items()
                     if home != _allegiance and b in _pool("badge"))
    if _banned:
        CONSTRAINT_RULES.append({
            "type": "exclusion", "field": "allegiance", "value": _allegiance,
            "excludes_field": "badge", "excludes_values": _banned,
            "reason": f"that badge is not {_allegiance}'s to wear"})


# =========================================================================
# Sanity: every rule must reference real fields and real values
# =========================================================================
#
# A generated rule set is exactly where a stale value hides, so the check runs
# at import rather than waiting for validate_data.py. Cheap, and it fails at the
# point the mistake was made.

def _self_check() -> list[str]:
    problems: list[str] = []
    for rule in CONSTRAINT_RULES:
        field = rule["field"]
        if field not in FIELD_DEFINITIONS:
            problems.append(f"unknown trigger field {field!r}")
            continue
        if rule["value"] not in _pool(field):
            problems.append(f"{field}={rule['value']!r} is not an option")
        if rule["type"] == "exclusion":
            target = rule["excludes_field"]
            values = rule["excludes_values"]
        else:
            target = rule["requires_field"]
            values = [rule["requires_value"]]
        if target not in FIELD_DEFINITIONS:
            problems.append(f"unknown target field {target!r}")
            continue
        unknown = sorted(set(values) - _pool(target))
        if unknown:
            problems.append(f"{field}={rule['value']!r} -> {target}: {unknown}")
    return problems


_PROBLEMS = _self_check()
if _PROBLEMS:  # pragma: no cover -- a data bug, not a runtime path
    raise ValueError(
        "data/constraints.py references values that do not exist:\n  "
        + "\n  ".join(_PROBLEMS[:20]))


#: Rule indexes (ported from upstream 2.20.1). The engine asks "which rules does
#: this character fire?" dozens of times per character; these replace a scan of
#: the whole list each time. RULES_BY_TRIGGER holds list positions because rules
#: fire in list order, and that order decides seeds.
RULES_BY_TRIGGER: dict[tuple[str, str], list[int]] = {}
RULES_BY_FIELD: dict[str, list[dict]] = {}
RULES_BY_TARGET: dict[str, dict[tuple[str, str], list[dict]]] = {}
for _i, _r in enumerate(CONSTRAINT_RULES):
    _trigger = (_r["field"], _r["value"])
    _target = _r.get("excludes_field") or _r["requires_field"]
    RULES_BY_TRIGGER.setdefault(_trigger, []).append(_i)
    RULES_BY_FIELD.setdefault(_r["field"], []).append(_r)
    RULES_BY_TARGET.setdefault(_target, {}).setdefault(_trigger, []).append(_r)


def _violates(rule: dict, target_value: str) -> bool:
    if rule["type"] == "exclusion":
        return target_value in rule["excludes_values"]
    return target_value != rule["requires_value"]


def lock_clash(field: str, value: str, context: dict[str, str]) -> bool:
    """True when ``field=value`` breaks a rule against any value in ``context``
    (a ``{field: value}`` dict of other locks), in either direction.

    The sheet nodes use it to refuse a pin the beast cannot carry -- a location
    its lighting forbids, a garb style its allegiance bans -- instead of letting
    the solver quietly re-pick something else in that view.
    """
    for i in RULES_BY_TRIGGER.get((field, value), ()):
        rule = CONSTRAINT_RULES[i]
        target = rule.get("excludes_field") or rule["requires_field"]
        if target in context and _violates(rule, context[target]):
            return True
    for other, other_value in context.items():
        for i in RULES_BY_TRIGGER.get((other, other_value), ()):
            rule = CONSTRAINT_RULES[i]
            if (rule.get("excludes_field") or rule["requires_field"]) == field \
                    and _violates(rule, value):
                return True
    return False
