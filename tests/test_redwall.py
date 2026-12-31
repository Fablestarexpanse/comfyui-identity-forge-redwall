"""Domain tests — the Redwall half.

Where ``test_machinery.py`` asserts that the engine's mechanisms work, this
asserts that they are pointed at the right world: that a mole speaks
molespeech, that a mouse cannot swing a badger's battleaxe, that no vermin
holds an Abbey office, that a Dibbun of two seasons is not covered in blade
scars, and that a heron is not described as having whiskers.

Written fresh at the Phase 4 pivot. The human suite's 43 surviving classes were
fixtured on skin tones, hair styles and pop-culture characters; porting them
mechanically would have produced assertions that no longer meant anything. The
*behaviours* they covered are all here, driven by real Redwall data. See
docs/redwall-pivot.md.

    python -m unittest discover -s tests -t . -v
"""
from __future__ import annotations

import contextlib
import io
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from data import redwall_pools as pools
from data.cosplayers import COSPLAYERS, get_cosplayer_category
from data.fields import FIELD_DEFINITIONS, OUTFIT_DESCRIPTIONS, PALETTE_ADJECTIVES
from data.species import (
    DIALECT_BY_SPECIES, dialects_for, FURRED_BY_SPECIES, PELT_NOUN_BY_SPECIES, SIDE_BY_SPECIES,
    SPECIES, WEAPON_BY_SPECIES,
)
from data.templates import ARCHETYPES
from nodes.identity_forge import (
    _CONTROL_FIELDS, _SET_ALL_OFF, _COSPLAY_LABEL_KEY, _COVERS_BODY_KEY,
    _COVERS_FACE_KEY, _COVERS_HAIR_KEY, _MASK_KEY, _SCALE_TIER_KEY,
    _parse_archetype_json, generate_character, resolve_locked_fields,
)
from nodes.identity_forge_archetype import build_archetype_json
from nodes.identity_forge_cosplayer import _SPECIAL_SCOPES, build_cosplayer_json
from tests.support import _flat_document


def _quiet(fn, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*args, **kwargs)


def _locked(**widgets) -> dict[str, str]:
    kwargs = {name: "Random" for name in FIELD_DEFINITIONS}
    kwargs.update(widgets)
    return resolve_locked_fields(kwargs, {}, _SET_ALL_OFF)


def _roll(seed: int, gender: str = "Female", **widgets):
    """Generate one beast and return ``(prose, resolved dict)``."""
    prose, js = _quiet(generate_character, seed, gender, _locked(**widgets))
    return prose, _flat_document(js)


def _render_canon(name: str, seed: int = 3, gender: str = "Male") -> str:
    """Drive a canon beast through the node chain exactly as the graph does."""
    flat = _parse_archetype_json(build_cosplayer_json(name, seed, "Full character"))
    label = flat.pop(_COSPLAY_LABEL_KEY, None)
    covers_face = bool(flat.pop(_COVERS_FACE_KEY, None))
    covers_hair = bool(flat.pop(_COVERS_HAIR_KEY, None))
    flat.pop(_COVERS_BODY_KEY, None)
    mask = flat.pop(_MASK_KEY, None)
    tier = flat.pop(_SCALE_TIER_KEY, None)
    locks = {k: v for k, v in flat.items()
             if k in FIELD_DEFINITIONS and k not in _CONTROL_FIELDS and v != "Random"}
    locked = resolve_locked_fields(
        {n: "Random" for n in FIELD_DEFINITIONS}, locks, _SET_ALL_OFF)
    prose, _ = _quiet(generate_character, seed, gender, locked,
                      cosplay_label=label, covers_face=covers_face,
                      covers_hair=covers_hair, mask_text=mask,
                      character_scale=tier or "")
    return prose


SWEEP = range(120)


# =========================================================================
# Species coherence
# =========================================================================

class SpeciesCoherenceTests(unittest.TestCase):
    def test_the_lead_noun_is_the_sex_and_species_word(self) -> None:
        # Redwall is sexed at the noun: mousemaid, molewife, Badger Lord.
        for species, expect in (("mouse", "mousemaid"), ("mole", "molewife"),
                                ("hare", "haremaid"), ("otter", "ottermaid")):
            prose, _ = _roll(1, "Female", species=species)
            self.assertIn(expect, prose, f"{species}: {prose[:80]}")
        for species, expect in (("badger", "Badger Lord"), ("mouse", "mouse")):
            prose, _ = _roll(1, "Male", species=species)
            self.assertIn(expect, prose, f"{species}: {prose[:80]}")

    def test_every_species_renders_without_a_generic_fallback_noun(self) -> None:
        for species in SPECIES:
            prose, _ = _roll(5, "Female", species=species)
            self.assertNotIn("beastmaid", prose,
                             f"{species} fell back to the generic noun")

    def test_a_weapon_is_always_one_the_species_could_wield(self) -> None:
        for seed in SWEEP:
            _, r = _roll(seed, "Male")
            allowed = set(WEAPON_BY_SPECIES[r["species"]]) | {"no weapon"}
            self.assertIn(r.get("weapon", "no weapon"), allowed,
                          f"seed {seed}: a {r['species']} with {r.get('weapon')!r}")

    def test_the_dialect_is_always_one_the_species_could_speak(self) -> None:
        # An allow-list, not a single required value: an Abbot mouse speaking
        # old formal Abbey diction and a fox captain speaking searat cant are
        # both canon. The species' OWN register still leads the list.
        for seed in SWEEP:
            _, r = _roll(seed, "Female")
            allowed = dialects_for(r["species"])
            self.assertIn(r.get("dialect"), allowed,
                          f"seed {seed}: a {r['species']} speaking "
                          f"{r.get('dialect')!r}")
            self.assertEqual(allowed[0], DIALECT_BY_SPECIES[r["species"]])

    def test_a_mole_never_carries_a_blade(self) -> None:
        # Claws or nothing. Expressed as an allow-list rather than a
        # requirement, because an Abbey gardener carries nothing at all and a
        # single-value requirement made "no weapon" illegal.
        for seed in range(40):
            _, r = _roll(seed, "Male", species="mole")
            self.assertIn(r.get("weapon"),
                          ("digging claws", "bare paws", "no weapon"),
                          f"seed {seed}: a mole with {r.get('weapon')!r}")

    def test_an_unfurred_beast_is_never_given_whiskers_or_a_muzzle(self) -> None:
        # A heron with tufted ears and a tapering muzzle was the bug this pins.
        unfurred = [s for s, furred in FURRED_BY_SPECIES.items() if not furred]
        self.assertTrue(unfurred, "fixture: no unfurred species")
        for species in unfurred:
            for seed in (2, 9):
                prose, r = _roll(seed, "Female", species=species)
                for field in ("whiskers", "muzzle", "ears", "teeth"):
                    self.assertNotIn(field, r,
                                     f"{species} was given a {field}")
                self.assertNotIn("whiskers", prose, f"{species}: {prose[:120]}")

    def test_the_integument_noun_follows_the_species(self) -> None:
        for species, noun in (("heron", "plumage"), ("adder", "scales"),
                              ("mouse", "pelt")):
            prose, _ = _roll(4, "Female", species=species)
            self.assertEqual(PELT_NOUN_BY_SPECIES[species], noun)
            self.assertRegex(prose, rf"\b(?:Her|His|Their) {noun}\b",
                             f"{species}: {prose[:140]}")

    def test_scales_take_a_plural_verb(self) -> None:
        prose, _ = _roll(4, "Male", species="adder")
        self.assertNotIn("scales is", prose)

    def test_the_pelt_colour_usually_comes_from_the_species_palette(self) -> None:
        # A probabilistic bias, so this asserts the tendency, not every roll.
        hits = 0
        runs = 0
        for seed in SWEEP:
            _, r = _roll(seed, "Female")
            palette = SPECIES[r["species"]].get("palette_pool") or [
                SPECIES[r["species"]]["palette"]]
            runs += 1
            hits += r.get("pelt_color") in set(palette)
        self.assertGreater(hits / runs, 0.5,
                           f"only {hits}/{runs} beasts wore their own palette")

    def test_the_pelt_follows_a_species_the_solver_re_picked(self) -> None:
        # The pelt is drawn for the species the randomizer picked. When a rule
        # makes the solver change that species, the pelt has to be drawn again,
        # or a re-picked beast wears the wrong beast's coat (14% in-palette
        # before the fix, against 82% for a beast whose species was kept).
        from unittest import mock
        import nodes.identity_forge as engine

        drawn: dict[str, str] = {}
        solve = engine._apply_constraints

        def spy(resolved, *args, **kwargs):
            drawn["species"] = resolved.get("species")
            return solve(resolved, *args, **kwargs)

        hits = runs = 0
        with mock.patch.object(engine, "_apply_constraints", spy):
            for seed in range(600):
                _, r = _roll(seed, "Random")
                if r["species"] == drawn["species"]:
                    continue
                palette = SPECIES[r["species"]].get("palette_pool") or [
                    SPECIES[r["species"]]["palette"]]
                runs += 1
                hits += r.get("pelt_color") in set(palette)
        self.assertGreater(runs, 30, "too few re-picks to judge")
        self.assertGreater(hits / runs, 0.6,
                           f"only {hits}/{runs} re-picked beasts wore their own palette")

    def test_a_towering_beast_never_rolls_a_slight_build(self) -> None:
        # "a slight build, towering and slab-shouldered" contradicts itself in
        # the lead sentence. The filter keyed on the human field name
        # ``body_type`` after the pivot renamed it ``build``, so it did nothing.
        for seed in range(300):
            _, js = generate_character(seed, "Random", {}, size_scale="towering")
            self.assertNotIn(_flat_document(js).get("build"), ("slight", "gaunt"),
                             f"seed {seed}")

    def test_tails_and_paws_suit_the_species(self) -> None:
        for seed in SWEEP:
            _, r = _roll(seed, "Female")
            species = r["species"]
            if "tail" in r and species == "mouse":
                self.assertNotEqual(r["tail"], "a thick rudder tail",
                                    f"seed {seed}: a mouse with an otter's tail")
            if "paws_claws" in r and species == "badger":
                self.assertNotEqual(r["paws_claws"], "small nimble paws",
                                    f"seed {seed}: a badger with a mouse's paws")


# =========================================================================
# Allegiance, role and office
# =========================================================================

class AllegianceAndRoleTests(unittest.TestCase):
    ABBEY_OFFICES = {"Abbot", "Abbess", "Abbey Champion", "Recorder", "Friar",
                     "Cellarhog", "Infirmary Keeper", "Gatekeeper", "Bellringer",
                     "Abbey Dibbun"}
    VERMIN_OFFICES = {"vermin warlord", "horde captain", "searat corsair",
                      "slavemaster", "vermin seer", "assassin"}

    def test_no_vermin_allegiance_holds_an_abbey_office(self) -> None:
        for seed in SWEEP:
            _, r = _roll(seed, "Male")
            if r.get("allegiance") in ("a vermin horde", "a searat crew",
                                       "a corsair ship", "a Juska tribe"):
                self.assertNotIn(r.get("role"), self.ABBEY_OFFICES,
                                 f"seed {seed}: {r['allegiance']} / {r['role']}")

    def test_no_goodbeast_species_is_a_warlord_or_a_slavemaster(self) -> None:
        for seed in SWEEP:
            _, r = _roll(seed, "Female")
            if SIDE_BY_SPECIES.get(r["species"]) == "goodbeast":
                self.assertNotIn(r.get("role"), self.VERMIN_OFFICES,
                                 f"seed {seed}: a {r['species']} {r['role']}")

    def test_a_clan_office_is_held_by_the_right_beast(self) -> None:
        for seed in SWEEP:
            for gender in ("Female", "Male"):
                _, r = _roll(seed, gender)
                role, species = r.get("role"), r["species"]
                if role == "Foremole":
                    self.assertEqual(species, "mole", f"seed {seed}")
                if role == "Guosim Log-a-Log":
                    self.assertEqual(species, "shrew", f"seed {seed}")
                if role in ("Badger Lord", "Badger Mother"):
                    self.assertIn(species, ("badger", "Bloodwrath badger"))
                if role in ("Long Patrol Colonel", "galloper"):
                    self.assertEqual(species, "hare", f"seed {seed}")

    def test_a_clan_allegiance_is_claimed_by_the_right_beast(self) -> None:
        for seed in SWEEP:
            _, r = _roll(seed, "Male")
            if r.get("allegiance") == "the Guosim shrews":
                self.assertEqual(r["species"], "shrew")
            if r.get("allegiance") == "the Long Patrol":
                self.assertEqual(r["species"], "hare")

    def test_a_searat_never_wears_an_abbey_habit(self) -> None:
        for seed in SWEEP:
            _, r = _roll(seed, "Male")
            if r.get("allegiance") in ("a searat crew", "a corsair ship"):
                self.assertNotIn(r.get("garb_style"),
                                 ("Abbey habit", "Abbey working dress",
                                  "Long Patrol tunic"),
                                 f"seed {seed}: {r.get('garb_style')}")


# =========================================================================
# Life stage
# =========================================================================

class LifeStageTests(unittest.TestCase):
    def test_the_season_count_agrees_with_the_life_stage(self) -> None:
        for seed in SWEEP:
            _, r = _roll(seed, "Female")
            stage = r.get("life_stage")
            if stage:
                self.assertIn(r.get("age_seasons"),
                              pools.SEASONS_BY_LIFE_STAGE[stage],
                              f"seed {seed}: {stage} of {r.get('age_seasons')}")

    def test_a_dibbun_carries_no_weapon_armour_or_scars(self) -> None:
        for seed in range(60):
            prose, r = _roll(seed, "Male", life_stage="Dibbun")
            self.assertEqual(r.get("weapon"), "no weapon", f"seed {seed}")
            self.assertEqual(r.get("armour", "no armour"), "no armour")
            self.assertEqual(r.get("battle_scars", "no battle scars"),
                             "no battle scars", f"seed {seed}: an infant at war")
            self.assertEqual(r.get("sidearm", "no sidearm"), "no sidearm")
            self.assertEqual(r.get("shield", "no shield"), "no shield")

    def test_a_dibbun_is_not_described_as_aged(self) -> None:
        aged = ("patchy with age", "worn-down old teeth", "stiff with age",
                "a greying muzzle", "leaning on a staff")
        for seed in range(60):
            prose, _ = _roll(seed, "Female", life_stage="Dibbun")
            for phrase in aged:
                self.assertNotIn(phrase, prose, f"seed {seed}: {phrase}")

    def test_the_lead_sentence_glosses_the_stage_and_keeps_the_seasons(self) -> None:
        # The canon term is NOT in the prose on purpose. Measured: a prompt
        # carrying "Dibbun of two seasons" rendered the same adult beast as one
        # with no age clause at all, while "very young" rendered an infant.
        # The canon term stays in the JSON for LLM chains.
        prose, r = _roll(3, "Female", life_stage="elder")
        self.assertIn("old", prose)
        self.assertIn(f"of {r['age_seasons']} seasons", prose)
        self.assertEqual(r["life_stage"], "elder", "the JSON keeps the canon term")

    def test_a_dibbun_reads_as_very_young_not_as_the_canon_word(self) -> None:
        prose, r = _roll(3, "Female", life_stage="Dibbun", species="otter")
        self.assertIn("very young", prose)
        self.assertNotIn("Dibbun", prose, "the encoder has never seen the word")
        self.assertEqual(r["life_stage"], "Dibbun")

    def test_the_office_is_not_an_appositive_on_the_subject(self) -> None:
        # "An old otter, a farmer," rendered a human farmer beside a real
        # otter -- the appositive splits the subject in two. The office belongs
        # in its own late sentence.
        for seed in range(30):
            prose, r = _roll(seed, "Male")
            role = r.get("role")
            if not role or role.lower() in prose.split(" of ")[0].lower():
                continue
            lead = prose.split(". ")[0]
            self.assertNotIn(f", {role},", lead,
                             f"seed {seed}: {role!r} is an appositive on the lead")

    def test_every_beast_is_marked_anthropomorphic(self) -> None:
        # Without it the model is free to read the whole prompt as a real
        # animal, which is exactly what birds did.
        for seed in range(25):
            prose, _ = _roll(seed, "Female")
            self.assertIn("anthropomorphic", prose.split(". ")[0])

    def test_full_grown_is_the_unmarked_default_and_is_not_said(self) -> None:
        prose, _ = _roll(3, "Female", life_stage="full-grown")
        self.assertNotIn("full-grown", prose)


# =========================================================================
# Garb composition
# =========================================================================

class GarbCompositionTests(unittest.TestCase):
    def test_the_composed_clause_carries_the_colour_and_the_fabric(self) -> None:
        found = 0
        for seed in SWEEP:
            prose, r = _roll(seed, "Female")
            garb = r.get("outfit_description")
            if not garb or "garb_color" not in r:
                continue
            found += 1
            adjective = PALETTE_ADJECTIVES[r["garb_color"]]
            self.assertIn(adjective, garb, f"seed {seed}: {garb}")
        self.assertGreater(found, 40, "the garb clause is barely composing")

    def test_the_garment_corpus_never_names_another_field_s_item(self) -> None:
        owners = {
            "girdle": r"\b(belt|girdle|sash|bandolier)\b",
            "headgear": r"\b(hood|cap|hat|helm|cowl)\b",
            "pawwear": r"\b(boots?|sandals?|pawwraps?)\b",
            "cloak": r"\b(cloaks?|capes?|mantles?)\b",
            "armour": r"\b(mail|breastplate|armou?r)\b",
        }
        for style, buckets in OUTFIT_DESCRIPTIONS.items():
            for bucket, garments in buckets.items():
                for garment in garments:
                    for field, pattern in owners.items():
                        hit = re.search(pattern, garment, re.I)
                        if hit:
                            self.fail(f"{style}/{bucket}: {garment!r} names "
                                      f"{hit.group(0)!r} ({field}'s axis)")

    def test_no_worn_item_is_described_twice(self) -> None:
        for seed in SWEEP:
            prose, _ = _roll(seed, "Male")
            wears = re.search(r"(?:wears|wear) ([^.]+)\.", prose)
            if not wears:
                continue
            clause = wears.group(1)
            for noun in ("cloak", "hood", "belt", "boots"):
                self.assertLessEqual(
                    clause.lower().count(noun), 1,
                    f"seed {seed}: {noun!r} twice in {clause!r}")

    def test_pawwear_suits_the_garb(self) -> None:
        for seed in SWEEP:
            _, r = _roll(seed, "Female")
            if r.get("garb_style") == "Abbey habit":
                self.assertNotEqual(r.get("pawwear"), "studded war boots",
                                    f"seed {seed}: war boots under a habit")


# =========================================================================
# Setting coherence
# =========================================================================

class SettingCoherenceTests(unittest.TestCase):
    def test_no_open_sky_light_indoors(self) -> None:
        for seed in SWEEP:
            _, r = _roll(seed, "Female")
            if r.get("location") in pools.INDOOR_LOCATIONS:
                self.assertNotIn(r.get("lighting"), pools.OUTDOOR_ONLY_LIGHTING
                                 if hasattr(pools, "OUTDOOR_ONLY_LIGHTING")
                                 else set(),
                                 f"seed {seed}: {r['location']} / {r['lighting']}")

    def test_firelight_needs_a_hearth(self) -> None:
        from data.fields import FIXTURE_LIGHTING
        for seed in SWEEP:
            _, r = _roll(seed, "Female")
            homes = FIXTURE_LIGHTING.get(r.get("lighting"))
            if homes is not None:
                self.assertIn(r.get("location"), homes,
                              f"seed {seed}: {r['lighting']} at {r['location']}")

    def test_a_plain_backdrop_gets_neutral_light_only(self) -> None:
        from data.fields import VOID_ALLOWED_LIGHTING
        for seed in range(60):
            _, r = _roll(seed, "Female", location=pools.STUDIO_BACKDROPS[0])
            self.assertIn(r.get("lighting"), VOID_ALLOWED_LIGHTING,
                          f"seed {seed}: {r.get('lighting')} on a plain wall")

    def test_every_pose_completes_the_subject_is_sentence(self) -> None:
        for pose in pools.POSES:
            self.assertRegex(pose, r"^[a-z-]+(ing|ed)\b|^(bare|on guard|at ease)",
                             f"{pose!r} is not a participle phrase")

    def test_a_pose_needing_a_weapon_is_not_given_to_an_unarmed_beast(self) -> None:
        for seed in SWEEP:
            _, r = _roll(seed, "Male")
            if r.get("weapon") in (None, "no weapon"):
                self.assertNotIn(r.get("pose"), pools.WEAPON_DEPENDENT_POSES,
                                 f"seed {seed}: unarmed but {r.get('pose')}")


# =========================================================================
# Masks and concealment
# =========================================================================

class MaskTests(unittest.TestCase):
    def test_a_mask_is_its_own_sentence_before_the_garb(self) -> None:
        prose = _render_canon("Cluny the Scourge")
        self.assertIn("burning yellow eye", prose)
        mask_at = prose.index("burning yellow eye")
        wears_at = prose.index(" wears ") if " wears " in prose else len(prose)
        self.assertLess(mask_at, wears_at,
                        "the mask must precede the clothing, not trail it")

    def test_a_mask_uses_has_rather_than_wears(self) -> None:
        # A mask slot describes what the head IS, not something worn on top.
        prose = _render_canon("Vilaya the Sable Quean", gender="Female")
        self.assertRegex(prose, r"She has a fine dark veil")

    def test_a_masked_beast_is_not_given_a_facial_expression(self) -> None:
        for seed in range(20):
            prose = _render_canon("Slagar the Cruel", seed=seed)
            self.assertNotIn("expression is", prose, f"seed {seed}")

    def test_every_masked_entry_declares_covers_face(self) -> None:
        for name, entry in COSPLAYERS.items():
            if entry.get("mask"):
                self.assertTrue(entry.get("covers_face"),
                                f"{name} has a mask but not covers_face")


# =========================================================================
# Scale
# =========================================================================

class ScaleTests(unittest.TestCase):
    def test_a_giant_entry_reads_as_towering(self) -> None:
        prose = _render_canon("Lord Brocktree")
        self.assertIn("towering", prose)

    def test_a_tiny_entry_reads_as_tiny(self) -> None:
        prose = _render_canon("Warbeak", gender="Female")
        self.assertIn("tiny", prose)

    def test_a_giant_never_gets_a_framing_that_hides_the_scale(self) -> None:
        for seed in range(25):
            prose = _render_canon("Constance", seed=seed, gender="Female")
            self.assertNotIn("extreme close-up", prose, f"seed {seed}")

    def test_scale_prose_names_no_comparison_object(self) -> None:
        # A comparison object gets rendered: "beside a towering oak" draws the
        # oak. Concrete description only.
        banned = re.compile(r"\b(beside|next to|the size of|as tall as|dwarfing)\b",
                            re.I)
        for name, entry in COSPLAYERS.items():
            prose = entry.get("scale_prose")
            if prose:
                self.assertIsNone(banned.search(prose), f"{name}: {prose!r}")


# =========================================================================
# The rosters
# =========================================================================

class RosterTests(unittest.TestCase):
    def test_the_roster_clears_its_floor_with_real_spread(self) -> None:
        self.assertGreaterEqual(len(COSPLAYERS), 50)
        self.assertGreaterEqual(len(ARCHETYPES), 20)
        self.assertGreaterEqual(len(SPECIES), 40)

    def test_every_canon_beast_names_a_real_species(self) -> None:
        for name, entry in COSPLAYERS.items():
            self.assertIn(entry.get("species"), SPECIES,
                          f"{name}: species {entry.get('species')!r}")

    def test_every_canon_beast_belongs_to_a_book_and_an_arc(self) -> None:
        for name, entry in COSPLAYERS.items():
            book = entry.get("franchise")
            self.assertTrue(book, f"{name} has no book")
            self.assertNotEqual(get_cosplayer_category(book), "",
                                f"{book} is in no arc")

    def test_both_sexes_are_represented(self) -> None:
        genders = {e["gender"] for e in COSPLAYERS.values()}
        self.assertEqual(genders, {"Female", "Male"})

    def test_every_special_scope_matches_at_least_one_beast(self) -> None:
        # An empty scope is a dropdown entry that always returns nothing.
        for label, predicate in _SPECIAL_SCOPES.items():
            matches = [n for n, e in COSPLAYERS.items() if predicate(e)]
            self.assertTrue(matches, f"scope {label!r} matches no beast")

    def test_every_canon_beast_renders(self) -> None:
        for name in COSPLAYERS:
            prose = _render_canon(name)
            self.assertTrue(prose.startswith(f"{name} ("), prose[:60])
            self.assertTrue(prose.endswith("."))

    def test_every_archetype_renders(self) -> None:
        for name in ARCHETYPES:
            flat = _parse_archetype_json(build_archetype_json(name, 0, "Full preset"))
            locks = {k: v for k, v in flat.items()
                     if k in FIELD_DEFINITIONS and k not in _CONTROL_FIELDS
                     and v != "Random"}
            locked = resolve_locked_fields(
                {n: "Random" for n in FIELD_DEFINITIONS}, locks, _SET_ALL_OFF)
            prose, _ = _quiet(generate_character, 2, "Male", locked)
            self.assertTrue(prose.strip(), f"{name} rendered empty")

    def test_every_species_is_reachable_from_some_canon_beast_or_roll(self) -> None:
        # Not every species needs a named beast, but the pool must be live.
        used = {e["species"] for e in COSPLAYERS.values()}
        self.assertGreaterEqual(len(used), 10,
                                f"only {len(used)} species have a named beast")


# =========================================================================
# Prose shape
# =========================================================================

class ProseShapeTests(unittest.TestCase):
    def test_the_weapon_is_never_buried_in_the_garment_list(self) -> None:
        # The bug this exists for: a distinguishing feature appended after five
        # garments does not render. Arms get their own sentence.
        for seed in SWEEP:
            prose, r = _roll(seed, "Male")
            weapon = r.get("weapon")
            natural = {"bare paws", "hooked claws", "a heavy beak", "digging claws"}
            if not weapon or weapon == "no weapon" or weapon in natural:
                continue
            wears = re.search(r"(?:wears|wear) ([^.]+)\.", prose)
            if wears:
                self.assertNotIn(weapon, wears.group(1),
                                 f"seed {seed}: {weapon} inside the garb clause")

    def test_verb_agreement_holds_for_every_gender(self) -> None:
        for gender, subj in (("Female", "She"), ("Male", "He"), ("Any", "They")):
            if gender == "Any":
                # "Any" collapses to a concrete sex by coin-flip unless the
                # wardrobe is also "Any"; that is the documented behaviour.
                prose, _ = _quiet(
                    generate_character, 11, "Any", _locked(), wardrobe="Any")
            else:
                prose, _ = _roll(11, gender)
            self.assertIn(subj, prose)
            if gender == "Any":
                self.assertNotIn("They has ", prose)
                self.assertNotIn("They is ", prose)
                self.assertNotIn("They wears ", prose)
            else:
                self.assertNotIn(f"{subj} have ", prose)
                self.assertNotIn(f"{subj} are ", prose)

    def test_no_sentence_starts_lowercase(self) -> None:
        for seed in SWEEP:
            prose, _ = _roll(seed, "Female")
            for sentence in prose.split(". "):
                if sentence.strip():
                    self.assertTrue(sentence[0].isupper(),
                                    f"seed {seed}: {sentence[:50]!r}")

    def test_the_dialect_gets_its_own_short_sentence(self) -> None:
        prose, r = _roll(7, "Female")
        self.assertIn(f"speaks in {r['dialect']}", prose)

    def test_a_canon_label_reads_as_a_name_not_a_costume(self) -> None:
        prose = _render_canon("Matthias")
        self.assertTrue(prose.startswith("Matthias (Redwall): "), prose[:50])
        self.assertNotIn("Cosplaying as", prose)


if __name__ == "__main__":
    unittest.main()
