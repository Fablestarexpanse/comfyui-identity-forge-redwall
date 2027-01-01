"""Internal-consistency checks for the unwired Redwall data spine.

``data/species.py`` and ``data/redwall_pools.py`` are authored in Phase 3 and
nothing imports them until Phase 4 (see docs/redwall-pivot.md). That gap is a
hazard: a typo sits undetected until the schema reset, which is the single
commit where a failure is hardest to attribute. This module closes it by
validating the data the moment it is written.

These are the invariants the Phase 4 engine will *assume*, so each failure here
is a Phase 4 bug caught early:

* every species can render (required slots present, prose-ready)
* every species weapon and dialect exists in the master pool, so the generated
  constraint rules will reference real option values
* no weapon allow-list is tight enough to deadlock the constraint solver
* every class has the >= 3 members ``tests/validate_data.py`` will demand
* the pools obey the engine's no-article / ASCII / no-trailing-punctuation rules

Once Phase 4 folds these into ``FIELD_DEFINITIONS``, the option-pool half of
this moves into ``tests/validate_data.py`` and this file shrinks to the
species-table checks.
"""
from __future__ import annotations

from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from data import redwall_pools as pools
from data.eras import ERAS
from data.species import (
    SPECIES, SPECIES_SLOTS, REQUIRED_SLOTS, SPECIES_NOUNS, WEAPON_BY_SPECIES,
    DIALECT_BY_SPECIES, SCALE_BY_SPECIES, SIDE_BY_SPECIES, creatures_view,
    nouns_for, DEFAULT_NOUNS,
)

#: A weapon allow-list narrower than this collapses the field's pool and drives
#: ``_apply_constraints`` into its contrapositive repair. Species with a genuine
#: one-weapon identity are exempt and are expressed as *requirement* rules
#: instead, which the solver handles far more cheaply.
_MIN_WEAPON_CHOICES = 3
_SINGLE_WEAPON_SPECIES = frozenset({"pike", "giant adder", "Deepcoiler",
                                    "grass snake", "eel", "Gloomer",
                                    "slow-worm"})

#: Every flat string pool that will become a field option list at Phase 4.
_STRING_POOLS = {
    name: getattr(pools, name)
    for name in (
        "AGE_SEASONS", "LIFE_STAGES", "ALLEGIANCES", "HOMELANDS", "DIALECTS",
        "ROLES", "TEMPERAMENTS", "PELT_COLORS", "UNNATURAL_PELT_COLORS",
        "PELT_PATTERNS", "PELT_CONDITIONS", "MARKINGS", "TAILS", "EARS",
        "PAWS_CLAWS", "BUILDS", "STATURES", "CONDITIONS", "POSTURES",
        "BATTLE_SCARS", "SCAR_PLACEMENTS", "MUZZLES", "EYE_COLORS", "EYE_SHAPES",
        "BROWS", "WHISKERS", "TEETH", "HEAD_SHAPES", "JAWS", "GARB_STYLES",
        "GARB_COLORS", "GARB_FABRICS", "CLOAKS", "HEADGEAR", "PAWWEAR",
        "GIRDLES", "WEAPONS", "SIDEARMS", "ARMOUR", "SHIELDS", "CARRIED_ITEMS",
        "MEDALLIONS", "EAR_RINGS", "ARM_RINGS", "TAIL_RINGS", "CHARMS",
        "PIERCINGS", "LOCATIONS", "STUDIO_BACKDROPS", "LIGHTING", "POSES",
        "EXPRESSIONS", "MOODS", "SEASONS", "SHOT_TYPES", "COMPOSITIONS",
    )
}


class SpeciesTableTests(unittest.TestCase):
    def test_every_species_has_the_required_slots(self) -> None:
        for name, entry in SPECIES.items():
            for slot in REQUIRED_SLOTS:
                self.assertTrue(
                    entry.get(slot), f"{name}: missing required slot {slot!r}")

    def test_no_species_carries_an_unknown_key(self) -> None:
        allowed = set(SPECIES_SLOTS) | {
            "class", "side", "scale", "nouns", "palette", "palette_pool",
            "weapons", "dialect", "allegiances", "furred", "pelt_noun",
        }
        for name, entry in SPECIES.items():
            unknown = set(entry) - allowed
            self.assertFalse(unknown, f"{name}: unknown key(s) {sorted(unknown)}")

    def test_class_side_and_scale_are_known_values(self) -> None:
        for name, entry in SPECIES.items():
            self.assertIn(entry["class"], pools.CREATURE_CLASSES, name)
            self.assertIn(entry["side"], pools.SIDES, name)
            self.assertIn(entry["scale"], pools.SCALE_TIERS, name)

    def test_every_class_has_at_least_three_members(self) -> None:
        # tests/validate_data.py enforces this on CREATURES after Phase 4, and
        # CREATURES is derived from this table -- so a thin class fails there.
        counts: dict[str, int] = {}
        for entry in SPECIES.values():
            counts[entry["class"]] = counts.get(entry["class"], 0) + 1
        for cls in pools.CREATURE_CLASSES:
            self.assertGreaterEqual(
                counts.get(cls, 0), 3, f"class {cls!r} has {counts.get(cls, 0)} species")

    def test_nouns_cover_every_gender(self) -> None:
        for name, table in SPECIES_NOUNS.items():
            for gender in ("Female", "Male", "Any"):
                self.assertTrue(table.get(gender), f"{name}: no {gender} noun")

    def test_nouns_for_falls_back_for_an_unknown_species(self) -> None:
        self.assertEqual(nouns_for("mouse", "Female"), "mousemaid")
        self.assertEqual(nouns_for("badger", "Male"), "Badger Lord")
        self.assertEqual(nouns_for("no such beast", "Female"),
                         DEFAULT_NOUNS["Female"])
        self.assertEqual(nouns_for(None, "Any"), DEFAULT_NOUNS["Any"])

    def test_palette_leads_its_own_pool(self) -> None:
        for name, entry in SPECIES.items():
            pool = entry.get("palette_pool")
            if pool:
                self.assertEqual(
                    pool[0], entry["palette"],
                    f"{name}: palette must lead palette_pool so the iconic "
                    f"colour stays reachable")

    def test_integument_carries_no_colour(self) -> None:
        # The palette is prepended at render; a hue baked into the integument
        # produces "slate-grey a dense russet coat".
        colours = {c.split()[-1] for c in pools.PELT_COLORS} | {
            "red", "blue", "green", "grey", "gray", "brown", "black", "white",
            "golden", "silver", "cream", "tawny", "ginger"}
        for name, entry in SPECIES.items():
            words = set(re.findall(r"[a-z]+", entry["integument"].lower()))
            # "white winter fur" on an ermine is the exception that proves it:
            # allow a colour only when the palette already names it.
            bad = {w for w in words & colours
                   if w not in entry["palette"].lower()}
            self.assertFalse(
                bad, f"{name}: integument names colour(s) {sorted(bad)}; "
                     f"move the hue into palette")


class WeaponAndDialectTests(unittest.TestCase):
    def test_every_species_weapon_exists_in_the_master_pool(self) -> None:
        master = set(pools.WEAPONS)
        for name, weapons in WEAPON_BY_SPECIES.items():
            unknown = set(weapons) - master
            self.assertFalse(
                unknown, f"{name}: weapon(s) not in redwall_pools.WEAPONS: "
                         f"{sorted(unknown)}")

    def test_every_master_weapon_is_reachable_by_some_species(self) -> None:
        # A weapon no species allows is a dead option: it can be picked from the
        # widget and then immediately excluded by whatever species rolled.
        reachable = {w for ws in WEAPON_BY_SPECIES.values() for w in ws}
        # Era weapons are exempt from the species allow-lists altogether
        # (data/constraints.py), so no species needs to list them.
        era_weapons = {w for era in ERAS.values() for w in era["pools"]["weapon"]}
        dead = set(pools.WEAPONS) - reachable - era_weapons
        self.assertFalse(dead, f"unreachable weapon(s): {sorted(dead)}")

    def test_weapon_allow_lists_cannot_deadlock_the_solver(self) -> None:
        for name, weapons in WEAPON_BY_SPECIES.items():
            if name in _SINGLE_WEAPON_SPECIES:
                self.assertEqual(
                    len(weapons), 1,
                    f"{name} is listed as a single-weapon species but allows "
                    f"{len(weapons)}; either widen it past "
                    f"{_MIN_WEAPON_CHOICES} or drop it from the exemption")
                continue
            self.assertGreaterEqual(
                len(weapons), _MIN_WEAPON_CHOICES,
                f"{name}: only {len(weapons)} weapon(s). Phase 4 generates the "
                f"complement as exclusions, and a pool this tight drives the "
                f"constraint solver's contrapositive repair to its cap.")

    def test_every_species_dialect_exists(self) -> None:
        for name, dialect in DIALECT_BY_SPECIES.items():
            self.assertIn(dialect, pools.DIALECTS, name)

    def test_every_species_allegiance_exists(self) -> None:
        for name, entry in SPECIES.items():
            for allegiance in entry["allegiances"]:
                self.assertIn(
                    allegiance, pools.ALLEGIANCES,
                    f"{name}: allegiance {allegiance!r} is not in the pool")

    def test_both_sides_are_well_populated(self) -> None:
        # The goodbeast/vermin scopes are the most useful in the pack; a lopsided
        # table makes one of them useless.
        for side in ("goodbeast", "vermin"):
            count = sum(1 for s in SIDE_BY_SPECIES.values() if s == side)
            self.assertGreaterEqual(count, 6, f"only {count} {side} species")

    def test_scale_tiers_are_spread(self) -> None:
        tiers = set(SCALE_BY_SPECIES.values())
        self.assertEqual(
            tiers, set(pools.SCALE_TIERS),
            f"unused scale tier(s): {sorted(set(pools.SCALE_TIERS) - tiers)}")


class CreaturesViewTests(unittest.TestCase):
    def test_view_carries_only_creature_node_keys(self) -> None:
        allowed = set(SPECIES_SLOTS) | {"class", "palette", "palette_pool"}
        for name, entry in creatures_view().items():
            unknown = set(entry) - allowed
            self.assertFalse(unknown, f"{name}: leaked key(s) {sorted(unknown)}")

    def test_view_drops_none_slots_rather_than_emitting_them(self) -> None:
        # A None tail must be absent, not present-and-None: the Creature node
        # iterates slots and would render "It has None".
        for name, entry in creatures_view().items():
            for key, value in entry.items():
                self.assertIsNotNone(value, f"{name}: {key} is None in the view")

    def test_view_covers_every_species(self) -> None:
        self.assertEqual(set(creatures_view()), set(SPECIES))


class PoolHygieneTests(unittest.TestCase):
    def test_no_pool_value_carries_a_leading_article(self) -> None:
        # The prose layer computes the article from the value. These pools are
        # the ones voiced as bare adjectives mid-sentence ("Her pelt is warm
        # brown, banded"), where an article breaks the sentence. Pools that are
        # whole noun phrases are excluded: weapons, tails and cloaks are voiced
        # as objects, and EXPRESSIONS is a predicate complement, so "Her
        # expression is a warm smile" is correct and must stay legal.
        bare = ("PELT_COLORS", "PELT_PATTERNS", "PELT_CONDITIONS", "BUILDS",
                "CONDITIONS", "GARB_COLORS", "GARB_FABRICS", "EYE_COLORS",
                "EYE_SHAPES", "MOODS", "SEASONS", "LIFE_STAGES",
                "TEMPERAMENTS")
        for name in bare:
            for value in getattr(pools, name):
                self.assertFalse(
                    re.match(r"^(a|an|the) ", value),
                    f"{name}: {value!r} carries a leading article")

    def test_every_pool_value_is_plain_ascii(self) -> None:
        for name, pool in _STRING_POOLS.items():
            for value in pool:
                self.assertTrue(
                    value.isascii(),
                    f"{name}: {value!r} contains non-ASCII characters")

    def test_no_pool_value_has_stray_whitespace_or_punctuation(self) -> None:
        for name, pool in _STRING_POOLS.items():
            for value in pool:
                self.assertEqual(value, value.strip(), f"{name}: {value!r}")
                self.assertTrue(value, f"{name}: empty value")
                self.assertNotIn("  ", value, f"{name}: double space in {value!r}")
                self.assertFalse(
                    value.endswith((".", ",", ";", ":")),
                    f"{name}: {value!r} ends with punctuation")

    def test_no_pool_repeats_a_value(self) -> None:
        for name, pool in _STRING_POOLS.items():
            self.assertEqual(
                len(pool), len(set(pool)),
                f"{name}: duplicate value(s) "
                f"{sorted({v for v in pool if list(pool).count(v) > 1})}")

    def test_no_pool_uses_a_reserved_sentinel(self) -> None:
        for name, pool in _STRING_POOLS.items():
            for sentinel in ("Random", "None"):
                self.assertNotIn(
                    sentinel, pool,
                    f"{name}: {sentinel!r} is a widget sentinel, not an option")


class FamilyPoolTests(unittest.TestCase):
    def test_family_variants_exactly_partition_their_flat_pool(self) -> None:
        for fams, flat, label in (
            (pools.LOCATION_FAMILIES, pools.LOCATIONS, "LOCATION"),
            (pools.LIGHTING_FAMILIES, pools.LIGHTING, "LIGHTING"),
            (pools.POSE_FAMILIES, pools.POSES, "POSE"),
        ):
            seen: list[str] = []
            for fam in fams.values():
                seen.extend(fam["variants"])
            self.assertEqual(seen, list(flat), f"{label}: flat pool is out of sync")
            self.assertEqual(
                len(seen), len(set(seen)),
                f"{label}: a variant appears in more than one family")

    def test_every_family_weight_is_a_positive_int(self) -> None:
        for fams, label in ((pools.LOCATION_FAMILIES, "LOCATION"),
                            (pools.LIGHTING_FAMILIES, "LIGHTING"),
                            (pools.POSE_FAMILIES, "POSE")):
            for name, fam in fams.items():
                self.assertIsInstance(fam["weight"], int, f"{label}/{name}")
                self.assertGreater(fam["weight"], 0, f"{label}/{name}")
                self.assertTrue(fam["variants"], f"{label}/{name} is empty")

    def test_indoor_and_outdoor_partition_the_locations(self) -> None:
        self.assertEqual(
            pools.INDOOR_LOCATIONS | pools.OUTDOOR_LOCATIONS, set(pools.LOCATIONS))
        self.assertFalse(pools.INDOOR_LOCATIONS & pools.OUTDOOR_LOCATIONS)

    def test_studio_backdrops_are_reachable_as_locations(self) -> None:
        # tests/validate_data.py will assert STUDIO_BACKDROPS <= location options
        # after Phase 4; LOCATION_OPTIONS is what feeds that pool.
        for backdrop in pools.STUDIO_BACKDROPS:
            self.assertIn(backdrop, pools.LOCATION_OPTIONS)

    def test_pose_gates_name_real_poses(self) -> None:
        for gate in ("HAND_OCCUPIED_POSES", "WEAPON_DEPENDENT_POSES",
                     "FURNITURE_DEPENDENT_POSES", "FACE_DEPENDENT_POSES"):
            for pose in getattr(pools, gate):
                self.assertIn(pose, pools.POSES, f"{gate}: {pose!r} is not a pose")

    def test_every_pose_completes_the_subject_is_sentence(self) -> None:
        # "{subject} is {pose}" -- the grammar rule PoseGrammarTests pins today.
        for pose in pools.POSES:
            self.assertRegex(
                pose, r"^[a-z-]+(ing|ed)\b|^(bare|on guard|at ease)",
                f"{pose!r} does not read as a participle phrase")


class GarbCorpusTests(unittest.TestCase):
    def test_styles_and_descriptions_agree_both_ways(self) -> None:
        self.assertEqual(set(pools.GARB_STYLES), set(pools.GARB_DESCRIPTIONS))

    def test_every_style_offers_enough_per_gender(self) -> None:
        # validate_data.py requires >= 4 per gender counting unisex.
        for style, buckets in pools.GARB_DESCRIPTIONS.items():
            self.assertEqual(set(buckets), {"female", "male", "unisex"}, style)
            for gender in ("female", "male"):
                total = len(buckets[gender]) + len(buckets["unisex"])
                self.assertGreaterEqual(
                    total, 4, f"{style}: only {total} {gender} garment(s)")

    def test_garments_are_prose_ready(self) -> None:
        for style, buckets in pools.GARB_DESCRIPTIONS.items():
            for bucket, garments in buckets.items():
                for garment in garments:
                    self.assertTrue(garment.isascii(), f"{style}/{bucket}: {garment!r}")
                    self.assertEqual(garment, garment.strip(), f"{style}/{bucket}")
                    self.assertFalse(
                        garment.endswith((".", ",")), f"{style}/{bucket}: {garment!r}")
                    self.assertFalse(
                        re.match(r"^(a|an|the) ", garment),
                        f"{style}/{bucket}: {garment!r} carries a leading article; "
                        f"the engine prefixes the colour adjective and articles "
                        f"the whole phrase")

    def test_no_garment_names_a_colour(self) -> None:
        # Colour is garb_color's axis. A garment that names its own hue
        # contradicts the field roughly seventeen times out of eighteen.
        colours = re.compile(
            r"\b(red|green|blue|brown|black|white|grey|gray|golden|gold|silver|"
            r"cream|russet|ochre|plum|mustard|scarlet|crimson|tawny|ginger)\b", re.I)
        for style, buckets in pools.GARB_DESCRIPTIONS.items():
            for bucket, garments in buckets.items():
                for garment in garments:
                    hit = colours.search(garment)
                    if hit is not None:
                        self.fail(f"{style}/{bucket}: {garment!r} names the "
                                  f"colour {hit.group(0)!r}; move it to garb_color")

    def test_no_garment_claims_an_item_another_field_owns(self) -> None:
        # girdle, headgear, pawwear, cloak, armour and the Adornment group each
        # own their axis. A garment that also mentions one double-renders it.
        owners = {
            "girdle": r"\b(belt|girdle|sash|bandolier)\b",
            "headgear": r"\b(hood|cap|hat|helm|helmet|cowl)\b",
            "pawwear": r"\b(boots?|sandals?|pawwraps?|slippers?)\b",
            "cloak": r"\b(cloaks?|capes?|mantles?|plaid)\b",
            "armour": r"\b(mail|breastplate|armou?r|gambeson|corselet)\b",
            "adornment": r"\b(medallion|ear-rings?|earrings?|arm-ring|necklace|pendant)\b",
        }
        for style, buckets in pools.GARB_DESCRIPTIONS.items():
            for bucket, garments in buckets.items():
                for garment in garments:
                    for field, pattern in owners.items():
                        hit = re.search(pattern, garment, re.I)
                        if hit is not None:
                            self.fail(f"{style}/{bucket}: {garment!r} names "
                                      f"{hit.group(0)!r}, which the {field!r} "
                                      f"field owns")

    def test_colour_and_fabric_tables_cover_their_pools_both_ways(self) -> None:
        self.assertEqual(set(pools.GARB_COLORS), set(pools.GARB_COLOR_ADJECTIVES))
        self.assertEqual(set(pools.GARB_FABRICS), set(pools.GARB_FABRIC_TAILS))
        for value, tail in pools.GARB_FABRIC_TAILS.items():
            if tail:
                self.assertTrue(
                    tail.startswith(" "), f"{value!r} tail must carry its leading space")
                self.assertFalse(
                    tail.startswith(" with "),
                    f"{value!r}: tails use 'in'/'over', never 'with' -- garment "
                    f"phrases often end in their own 'with ...' clause")

    def test_costume_slots_are_non_empty(self) -> None:
        for slot, values in pools.COSTUME_SLOTS.items():
            self.assertTrue(values, f"COSTUME_SLOTS[{slot!r}] is empty")
            self.assertEqual(len(values), len(set(values)), f"dupes in {slot!r}")


if __name__ == "__main__":
    unittest.main()
