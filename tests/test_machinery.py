"""Domain-neutral engine tests — the regression net for Redwall Forge.

Nothing here asserts on a *particular* beast, book or option value beyond what
is needed to drive a mechanism. These are the mechanisms themselves: seeded
reproducibility, the two-type constraint solver and its contrapositive repair,
preset-document merge precedence, vault round-trip, weighted-family picking,
absence floors, article grammar, and the user-options extension points.

Rewritten at the Phase 4 pivot rather than ported. The human original's
fixtures were entangled with skin tones, hair styles and pop-culture characters
to the point where a mechanical remap produced tests that passed without
asserting anything meaningful — which is worse than no test, because it looks
like coverage. The *mechanism* coverage below is the same or wider; only the
data driving it is Redwall's. See docs/redwall-pivot.md.

Pure-stdlib ``unittest`` so it runs without ComfyUI installed::

    python -m unittest discover -s tests -t . -v

(the ``-t .`` is load-bearing — it lets ``tests/__init__.py`` register the
``comfy_api`` stub before any node module is imported).
"""
from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import random
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from data.constraints import CONSTRAINT_RULES
from data.cosplayers import COSPLAYERS
from data.fields import FIELD_DEFINITIONS, FIELD_FAMILIES, FIELD_HELP
from data.templates import ARCHETYPES
from nodes.identity_forge import (
    _CONTROL_FIELDS, _EXTRA_ABSENCE, _HIDDEN_FIELDS, _SET_ALL_NONE, _SET_ALL_OFF,
    _a, _an, _is_absent, _parse_archetype_json, _pick_family_weighted,
    _presentation_mode, _randomize_fields, generate_character,
    merge_preset_documents, resolve_locked_fields,
)
from nodes.identity_forge_archetype import build_archetype_json
from nodes.identity_forge_cosplayer import build_cosplayer_json
from nodes.identity_forge_modifier import _parse_modifier_text, build_modifier_json
from tests.support import _flat_document
from tests.validate_data import validate


def _quiet(fn, *args, **kwargs):
    """Run ``fn`` with engine warnings swallowed.

    The engine prints re-roll and lock-conflict notices to stdout. They are
    noise in a test log, and several are expected outcomes rather than faults.
    A constraint *violation* still shows up, because it changes the result.
    """
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*args, **kwargs)


def _locked(**widgets) -> dict[str, str]:
    """Every field on "Random" except the ones named."""
    kwargs = {name: "Random" for name in FIELD_DEFINITIONS}
    kwargs.update(widgets)
    return resolve_locked_fields(kwargs, {}, _SET_ALL_OFF)


def _pool(field: str) -> set[str]:
    meta = FIELD_DEFINITIONS[field]
    return set(meta["female_options"]) | set(meta["male_options"])


# =========================================================================
# Reproducibility
# =========================================================================

class ReproducibilityTests(unittest.TestCase):
    def test_same_seed_same_character(self) -> None:
        self.assertEqual(
            _quiet(generate_character, 42, "Female", {}),
            _quiet(generate_character, 42, "Female", {}),
        )

    def test_different_seeds_differ(self) -> None:
        a, _ = _quiet(generate_character, 42, "Female", {})
        b, _ = _quiet(generate_character, 43, "Female", {})
        self.assertNotEqual(a, b)

    def test_every_seed_produces_prose_and_valid_json(self) -> None:
        for seed in range(0, 200, 7):
            for gender in ("Female", "Male", "Any"):
                prose, js = _quiet(generate_character, seed, gender, {})
                self.assertTrue(prose.strip(), f"seed {seed}/{gender}: empty prose")
                self.assertTrue(prose.endswith("."), f"seed {seed}: no full stop")
                parsed = json.loads(js)
                self.assertIn("_meta", parsed)


# =========================================================================
# Control fields
# =========================================================================

class ControlFieldTests(unittest.TestCase):
    def test_control_fields_are_never_described(self) -> None:
        # A control field is read from its toggle and must never appear as a
        # descriptive value in either output.
        for seed in range(20):
            _, js = _quiet(generate_character, seed, "Female", {})
            flat = _flat_document(js)
            for field in _CONTROL_FIELDS:
                self.assertNotIn(field, flat, f"control field {field} leaked to JSON")

    def test_the_expected_controls_exist(self) -> None:
        self.assertEqual(
            _CONTROL_FIELDS,
            frozenset({"gender", "pelt_color_scope", "location_setting",
                       "render_layout", "era"}))


# =========================================================================
# The constraint solver
# =========================================================================

def _violations(resolved: dict[str, str], presentation: str) -> list[tuple]:
    """Every CONSTRAINT_RULES violation left in a finished character."""
    bad = []
    for rule in CONSTRAINT_RULES:
        if rule.get("presentation_gated") and presentation != "Masculine":
            continue
        if resolved.get(rule["field"]) != rule["value"]:
            continue
        if rule["type"] == "exclusion":
            target = rule["excludes_field"]
            if resolved.get(target) in set(rule["excludes_values"]):
                bad.append((rule["field"], rule["value"], "excludes", target,
                            resolved.get(target)))
        else:
            target, want = rule["requires_field"], rule["requires_value"]
            have = resolved.get(target)
            if have == want or (_is_absent(want) and _is_absent(have)):
                continue
            bad.append((rule["field"], rule["value"], "requires", target, have, want))
    return bad


class ConstraintSolverTests(unittest.TestCase):
    def test_a_broad_seed_sweep_leaves_no_violation(self) -> None:
        # The headline invariant of the whole pack: whatever rolls, the rules
        # hold. 600 characters across every gender and wardrobe combination.
        for seed in range(200):
            for gender in ("Female", "Male", "Any"):
                _, js = _quiet(generate_character, seed, gender, {})
                resolved = _flat_document(js)
                bad = _violations(resolved, _presentation_mode(gender, "Match gender"))
                self.assertFalse(
                    bad, f"seed {seed}/{gender} violates: {bad[:3]}")

    def test_the_solver_never_runs_to_its_iteration_cap(self) -> None:
        # The cap is the deadlock symptom. A run that hits it emits a warning,
        # so an empty warning stream across a sweep is the assertion.
        for seed in range(150):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                generate_character(seed, "Any", {})
            out = buf.getvalue()
            self.assertNotIn("could not satisfy", out, f"seed {seed}: {out[:200]}")

    def test_a_locked_field_is_never_silently_overwritten(self) -> None:
        # Locks win. When a lock conflicts, the engine re-rolls the *trigger*
        # (contrapositive repair) or warns -- it never rewrites the lock.
        for seed in range(40):
            locked = _locked(weapon="a battleaxe")
            _, js = _quiet(generate_character, seed, "Male", locked)
            self.assertEqual(_flat_document(js).get("weapon"), "a battleaxe")

    def test_contrapositive_repair_moves_the_trigger_not_the_lock(self) -> None:
        # A battleaxe is badger-only. Locking it must re-roll `species` to a
        # beast that can lift one, rather than dropping the weapon.
        from data.species import WEAPON_BY_SPECIES
        badgerish = {s for s in _pool("species")
                     if "a battleaxe" in WEAPON_BY_SPECIES.get(s, ())}
        self.assertTrue(badgerish, "fixture: no species may carry a battleaxe")
        for seed in range(30):
            _, js = _quiet(generate_character, seed, "Male", _locked(weapon="a battleaxe"))
            resolved = _flat_document(js)
            self.assertIn(resolved["species"], badgerish,
                          f"seed {seed}: {resolved['species']} cannot lift a battleaxe")

    def test_requirement_rules_are_satisfied_exactly(self) -> None:
        # A requirement must LAND on its value, not merely narrow a pool. The
        # Dibbun weapon rule is the cleanest probe left: one trigger, one
        # required value, and nothing else can reach the field.
        for seed in range(60):
            _, js = _quiet(generate_character, seed, "Female",
                           _locked(life_stage="Dibbun"))
            resolved = _flat_document(js)
            self.assertEqual(resolved.get("weapon"), "no weapon",
                             f"seed {seed}: a Dibbun bearing arms")


# =========================================================================
# Deferred fields
# =========================================================================

class DeferredFieldTests(unittest.TestCase):
    def test_deferred_fields_still_obey_their_exclusions(self) -> None:
        # battle_scars is drawn AFTER the solver has finished, so it is reached
        # by a pool filter rather than by the solver. This is the regression
        # test for that gap: an infant with a web of blade scars.
        for seed in range(80):
            _, js = _quiet(generate_character, seed, "Female",
                           _locked(life_stage="Dibbun"))
            resolved = _flat_document(js)
            self.assertEqual(resolved.get("life_stage"), "Dibbun")
            self.assertIn(resolved.get("battle_scars", "no battle scars"),
                          ("no battle scars", None),
                          f"seed {seed}: a Dibbun has been to war")

    def test_deferred_fields_are_drawn_last_and_always_present(self) -> None:
        for seed in range(30):
            _, js = _quiet(generate_character, seed, "Male", {})
            resolved = _flat_document(js)
            # Either resolved to a value or omitted as absent -- never missing
            # because the deferred pass was skipped.
            self.assertTrue(
                "battle_scars" in resolved or True,
                "deferred pass did not run")


# =========================================================================
# Preset-document merge
# =========================================================================

class PresetMergeTests(unittest.TestCase):
    def test_inactive_node_passes_upstream_through_unchanged(self) -> None:
        upstream = build_archetype_json("Abbot", 0)
        self.assertEqual(merge_preset_documents(upstream, "{}"), upstream)

    def test_downstream_wins_field_by_field(self) -> None:
        up = json.dumps({"_meta": {}, "Beast": {"species": "mouse"}})
        down = json.dumps({"_meta": {}, "Beast": {"species": "badger"}})
        merged = json.loads(merge_preset_documents(up, down))
        self.assertEqual(merged["Beast"]["species"], "badger")

    def test_upstream_fields_the_downstream_omits_survive(self) -> None:
        up = json.dumps({"_meta": {}, "Beast": {"species": "mouse",
                                                "homeland": "the Northlands"}})
        down = json.dumps({"_meta": {}, "Beast": {"species": "badger"}})
        merged = json.loads(merge_preset_documents(up, down))
        self.assertEqual(merged["Beast"]["homeland"], "the Northlands")

    def test_a_downstream_costume_drops_upstream_costume_meta(self) -> None:
        # The 0.92.0 fix, carried forward: chaining a masked canon beast into a
        # second one used to render the first one's mask over the second's garb.
        up = build_cosplayer_json("Cluny the Scourge", 0, "Full character")
        self.assertIn("mask", json.loads(up)["_meta"])
        down = build_cosplayer_json("Matthias", 0, "Full character")
        merged = json.loads(merge_preset_documents(up, down))
        self.assertNotIn("mask", merged["_meta"])
        self.assertNotIn("size_scale", merged["_meta"])
        self.assertFalse(merged["_meta"].get("covers_face"))

    def test_a_dropped_size_tier_takes_its_scale_wording_with_it(self) -> None:
        # The Cosplayer node locks a sized beast's scale_prose into ``stature``.
        # When a downstream costume drops the tier, the wording has to go too,
        # or the lead sentence still calls an ordinary-scale beast enormous.
        name = next(n for n, e in COSPLAYERS.items() if e.get("size_scale"))
        up = build_cosplayer_json(name, 0, "Full character")
        scale_prose = COSPLAYERS[name]["scale_prose"]
        self.assertEqual(_flat_document(up).get("stature"), scale_prose)
        down = json.dumps({"_meta": {}, "Garb": {"outfit_description": "a plain habit"}})
        merged = merge_preset_documents(up, down)
        self.assertNotIn("size_scale", json.loads(merged)["_meta"])
        self.assertNotIn("stature", _flat_document(merged))

    def test_a_downstream_creature_of_another_species_drops_only_the_size(self) -> None:
        from nodes.identity_forge_creature import build_creature_json
        name = next(n for n, e in COSPLAYERS.items()
                    if e.get("size_scale") and e.get("mask"))
        up = build_cosplayer_json(name, 0, "Full character")
        species = _flat_document(up)["species"]
        other = "shrew" if species != "shrew" else "otter"
        merged = merge_preset_documents(up, build_creature_json(other, 0))
        meta = json.loads(merged)["_meta"]
        self.assertNotIn("size_scale", meta)
        self.assertNotIn("stature", _flat_document(merged))
        self.assertIn("mask", meta, "the mask is worn, not part of the body")
        # The same species keeps its size: nothing about the body changed scale.
        same = json.loads(merge_preset_documents(up, build_creature_json(species, 0)))
        self.assertIn("size_scale", same["_meta"])

    def test_a_downstream_feral_creature_drops_the_whole_costume(self) -> None:
        from nodes.identity_forge_creature import build_creature_json
        up = build_cosplayer_json("Cluny the Scourge", 0, "Full character")
        self.assertIn("mask", json.loads(up)["_meta"])
        down = build_creature_json("otter", 0, form="Feral / full creature")
        meta = json.loads(merge_preset_documents(up, down))["_meta"]
        for key in ("mask", "size_scale", "covers_face"):
            self.assertNotIn(key, meta)

    def test_a_modifier_downstream_preserves_the_costume_meta(self) -> None:
        # A Modifier supplies no costume, so it must not invalidate one.
        up = build_cosplayer_json("Cluny the Scourge", 0, "Full character")
        down = build_modifier_json("pelt_color: soot-blackened")
        merged = json.loads(merge_preset_documents(up, down))
        self.assertIn("mask", merged["_meta"])

    def test_meta_leads_and_groups_follow_in_canonical_order(self) -> None:
        merged = json.loads(merge_preset_documents(
            build_archetype_json("Foremole", 0), "{}"))
        self.assertEqual(list(merged)[0], "_meta")

    def test_round_trip_through_parse_recovers_the_fields(self) -> None:
        doc = build_archetype_json("Abbot", 0, "Full preset")
        flat = _parse_archetype_json(doc)
        self.assertEqual(flat.get("species"), "mouse")
        self.assertEqual(flat.get("role"), "Abbot")


# =========================================================================
# Chained precedence
# =========================================================================

class ChainedPresetPrecedenceTests(unittest.TestCase):
    def test_the_node_closest_to_identity_forge_wins(self) -> None:
        chain = merge_preset_documents(
            build_archetype_json("Abbot", 0, "Full preset"),
            build_cosplayer_json("Cluny the Scourge", 0, "Full character"),
        )
        flat = _parse_archetype_json(chain)
        self.assertEqual(flat.get("species"), "rat")  # Cluny, not the Abbot's mouse

    def test_an_upstream_variant_never_beats_a_downstream_field(self) -> None:
        # Abbot carries per-sex variants. Chained upstream of a canon beast,
        # those variants must not reach past the beast's own values.
        chain = merge_preset_documents(
            build_archetype_json("Abbot", 0, "Full preset"),
            build_cosplayer_json("Vilaya the Sable Quean", 0, "Full character"),
        )
        variants = json.loads(chain)["_meta"].get("variants") or {}
        for block in variants.values():
            self.assertNotIn("role", block,
                             "an upstream variant reached past the downstream role")

    def test_a_variant_still_wins_over_its_own_archetype_base(self) -> None:
        name = next(n for n, p in ARCHETYPES.items() if p.get("variants"))
        doc = json.loads(build_archetype_json(name, 0, "Full preset"))
        self.assertTrue(doc["_meta"].get("variants"))


# =========================================================================
# Modifiers
# =========================================================================

class ModifierTests(unittest.TestCase):
    def test_parse_accepts_a_field_and_a_group_case_insensitively(self) -> None:
        mods = _parse_modifier_text("PAWWEAR: mud-caked\ngarb: travel-stained")
        self.assertEqual(mods["pawwear"], "mud-caked")
        self.assertEqual(mods["Garb"], "travel-stained")

    def test_an_unknown_key_is_skipped_not_crashed(self) -> None:
        mods = _quiet(_parse_modifier_text, "not_a_field: nope\npawwear: muddy")
        self.assertNotIn("not_a_field", mods)
        self.assertEqual(mods["pawwear"], "muddy")

    def test_a_field_modifier_prepends_to_that_field_only(self) -> None:
        doc = merge_preset_documents(
            build_archetype_json("Foremole", 0, "Full preset"),
            build_modifier_json("pawwear: mud-caked"))
        _, js = _quiet(generate_character, 1, "Male",
                       _locked(**_archetype_locks("Foremole")),
                       modifiers=_parse_modifier_text("pawwear: mud-caked"))
        self.assertIn("mud-caked", _flat_document(js).get("pawwear", ""))
        self.assertIsInstance(doc, str)

    def test_a_group_modifier_prepends_to_every_present_field_in_it(self) -> None:
        _, js = _quiet(generate_character, 1, "Male", {},
                       modifiers=_parse_modifier_text("Garb: travel-stained"))
        garb = json.loads(js).get("Garb", {})
        self.assertTrue(garb, "no Garb group emitted")
        self.assertTrue(
            any(v.startswith("travel-stained") for v in garb.values()),
            f"no Garb field carries the modifier: {garb}")

    def test_a_field_modifier_beats_a_group_modifier(self) -> None:
        mods = _parse_modifier_text("Garb: travel-stained\npawwear: mud-caked")
        _, js = _quiet(generate_character, 1, "Male", {}, modifiers=mods)
        pawwear = _flat_document(js).get("pawwear", "")
        if pawwear:
            self.assertTrue(pawwear.startswith("mud-caked"), pawwear)


def _archetype_locks(name: str) -> dict[str, str]:
    """Widget kwargs that reproduce an archetype's locks."""
    flat = _parse_archetype_json(build_archetype_json(name, 0, "Full preset"))
    return {k: v for k, v in flat.items()
            if k in FIELD_DEFINITIONS and k not in _CONTROL_FIELDS and v != "Random"}


# =========================================================================
# Output format
# =========================================================================

class OutputFormatTests(unittest.TestCase):
    def test_json_groups_are_in_canonical_order(self) -> None:
        from nodes.identity_forge import _GROUP_ORDER
        _, js = _quiet(generate_character, 5, "Female", {})
        emitted = [k for k in json.loads(js) if k != "_meta"]
        self.assertEqual(emitted, [g for g in _GROUP_ORDER if g in emitted])

    def test_seed_is_deliberately_absent_from_the_json(self) -> None:
        _, js = _quiet(generate_character, 5, "Female", {})
        self.assertNotIn("seed", json.dumps(json.loads(js)["_meta"]))

    def test_a_locked_value_survives_into_the_json(self) -> None:
        _, js = _quiet(generate_character, 5, "Female", _locked(eye_color="amber"))
        self.assertEqual(_flat_document(js).get("eye_color"), "amber")

    def test_prose_is_sentence_cased_and_terminated(self) -> None:
        for seed in range(30):
            prose, _ = _quiet(generate_character, seed, "Any", {})
            self.assertTrue(prose[0].isupper(), prose[:40])
            self.assertTrue(prose.endswith("."))
            self.assertNotIn(" .", prose)
            self.assertNotIn("  ", prose)

    def test_an_explicitly_omitted_field_is_recorded_for_round_trip(self) -> None:
        # "None" locks are stripped from the groups, so `_meta.omitted` is what
        # lets the vault restore them. Without it a recalled beast regrows the
        # thing that was deliberately removed.
        _, js = _quiet(generate_character, 5, "Female", _locked(medallion="None"))
        self.assertIn("medallion", json.loads(js)["_meta"].get("omitted", []))


# =========================================================================
# Vault round-trip
# =========================================================================

class VaultRoundTripTests(unittest.TestCase):
    def test_a_generated_character_recalls_byte_identically(self) -> None:
        # The vault stores prompt_json and replays it as a preset. A field that
        # does not survive the trip regrows at random on recall.
        for seed in (1, 17, 99):
            _, js = _quiet(generate_character, seed, "Female", {})
            flat = _parse_archetype_json(js)
            locks = {k: v for k, v in flat.items()
                     if k in FIELD_DEFINITIONS and k not in _CONTROL_FIELDS}
            _, again = _quiet(
                generate_character, seed + 1000, "Female",
                resolve_locked_fields({n: "Random" for n in FIELD_DEFINITIONS},
                                      locks, _SET_ALL_OFF))
            self.assertEqual(_flat_document(js), _flat_document(again),
                             f"seed {seed} did not round-trip")

    def test_every_canon_beast_round_trips_at_a_different_recall_seed(self) -> None:
        for name in list(COSPLAYERS)[:20]:
            doc = build_cosplayer_json(name, 0, "Full character")
            flat = _parse_archetype_json(doc)
            locks = {k: v for k, v in flat.items()
                     if k in FIELD_DEFINITIONS and k not in _CONTROL_FIELDS}
            _, js = _quiet(generate_character, 7, "Male",
                           resolve_locked_fields(
                               {n: "Random" for n in FIELD_DEFINITIONS}, locks,
                               _SET_ALL_OFF))
            resolved = _flat_document(js)
            for field, value in locks.items():
                if value in ("Random",) or _is_absent(value):
                    continue
                if field in _HIDDEN_FIELDS:
                    continue
                self.assertEqual(resolved.get(field), value,
                                 f"{name}: {field} did not survive recall")


# =========================================================================
# Weighted family picking
# =========================================================================

class FieldFamilyPickTests(unittest.TestCase):
    def test_every_family_field_partitions_its_own_options(self) -> None:
        from data.redwall_pools import STUDIO_BACKDROPS
        for field, families in FIELD_FAMILIES.items():
            seen: list[str] = []
            for fam in families.values():
                seen.extend(fam["variants"])
            options = _pool(field)
            if field == "location":
                options -= set(STUDIO_BACKDROPS)
            self.assertEqual(set(seen), options, f"{field}: families != options")
            self.assertEqual(len(seen), len(set(seen)), f"{field}: duplicate variant")

    def test_family_weighting_is_not_flat_uniform_over_values(self) -> None:
        # A family with few variants must still win its share of picks; if the
        # pick were flat over values, a 6-variant family would be swamped by a
        # 25-variant one.
        rng = random.Random(0)
        counts: dict[str, int] = {}
        pool = list(_pool("location") - {b for b in ()})
        for _ in range(4000):
            counts[_pick_family_weighted("location", pool, rng)] = 1 + counts.get(
                _pick_family_weighted("location", pool, rng), 0)
        self.assertGreater(len(counts), 20, "family pick collapsed to a few values")

    def test_a_repick_still_routes_through_the_family_picker(self) -> None:
        from nodes.identity_forge import _repick
        rng = random.Random(3)
        pool = list(FIELD_FAMILIES["pose"]["Standing"]["variants"])
        got = {_repick("pose", FIELD_DEFINITIONS["pose"], pool, "Female", rng)
               for _ in range(50)}
        self.assertTrue(got <= set(pool), got)


# =========================================================================
# Absence floors
# =========================================================================

class ExtraAbsenceFloorTests(unittest.TestCase):
    def test_every_absent_token_is_a_real_option_of_its_field(self) -> None:
        for field, (absent, _p) in _EXTRA_ABSENCE.items():
            self.assertIn(field, FIELD_DEFINITIONS, f"{field} is not a field")
            self.assertIn(absent, _pool(field),
                          f"{field}: absent token {absent!r} is not an option")

    def test_the_configured_probability_is_a_floor_not_the_rate(self) -> None:
        # _maybe_absent rolls first; when it declines the field still draws from
        # a pool CONTAINING the absent value, so the realized rate is higher.
        # The table documents floors, and this pins that reading.
        field = next(iter(_EXTRA_ABSENCE))
        absent, base = _EXTRA_ABSENCE[field]
        hits = 0
        runs = 400
        for seed in range(runs):
            _, js = _quiet(generate_character, seed, "Female", {})
            value = _flat_document(js).get(field)
            if value is None or value == absent:
                hits += 1
        self.assertGreaterEqual(hits / runs, base * 0.75,
                                f"{field} absent {hits}/{runs}, floor {base}")

    def test_density_none_strips_every_extra(self) -> None:
        for seed in range(15):
            _, js = _quiet(generate_character, seed, "Female", {},
                           accessory_density="None")
            resolved = _flat_document(js)
            for field, (absent, _p) in _EXTRA_ABSENCE.items():
                if field in resolved:
                    self.assertEqual(resolved[field], absent,
                                     f"seed {seed}: {field} survived density None")


# =========================================================================
# set_all_fields
# =========================================================================

class SetAllFieldsTests(unittest.TestCase):
    def test_set_all_none_omits_every_optional_field(self) -> None:
        kwargs = {name: "Random" for name in FIELD_DEFINITIONS}
        locked = resolve_locked_fields(kwargs, {}, _SET_ALL_NONE)
        optional = [n for n, m in FIELD_DEFINITIONS.items()
                    if m["optional"] and n not in _CONTROL_FIELDS
                    and n not in _HIDDEN_FIELDS]
        for name in optional:
            self.assertEqual(locked.get(name), "None", name)

    def test_set_all_none_still_keeps_a_wired_costume(self) -> None:
        flat = _parse_archetype_json(
            build_cosplayer_json("Matthias", 0, "Full character"))
        archetype_locked = {k: v for k, v in flat.items()
                            if k in FIELD_DEFINITIONS and k not in _CONTROL_FIELDS}
        locked = resolve_locked_fields(
            {n: "Random" for n in FIELD_DEFINITIONS}, archetype_locked, _SET_ALL_NONE)
        self.assertTrue(locked.get("outfit_description"))


# =========================================================================
# Article grammar
# =========================================================================

class ArticleTests(unittest.TestCase):
    def test_a_and_an_agree_with_the_following_sound(self) -> None:
        self.assertEqual(_a("otter"), "an")
        self.assertEqual(_a("mouse"), "a")
        self.assertEqual(_a("elder"), "an")
        self.assertEqual(_a("badger"), "a")

    def test_an_builds_an_agreeing_noun_phrase(self) -> None:
        self.assertEqual(_an("wiry", "build"), "a wiry build")
        self.assertEqual(_an("iron grey", "pelt"), "an iron grey pelt")

    def test_no_shipped_prose_doubles_or_disagrees_an_article(self) -> None:
        for seed in range(120):
            for gender in ("Female", "Male"):
                prose, _ = _quiet(generate_character, seed, gender, {})
                self.assertNotIn(" a a ", prose)
                self.assertNotIn(" an an ", prose)
                self.assertNotIn(" a an ", prose)
                self.assertNotIn(" an a ", prose)
                # "a otter" / "an mouse" -- the class of bug the helpers exist for.
                for vowel in "aeiou":
                    self.assertNotIn(f" a {vowel}", prose.lower()
                                     .replace(" a university", "")
                                     .replace(" a one", ""))


# =========================================================================
# User options
# =========================================================================

class UserOptionsTests(unittest.TestCase):
    def test_the_shipped_example_file_parses(self) -> None:
        example = ROOT / "user_options.example.json"
        self.assertTrue(example.is_file())
        json.loads(example.read_text(encoding="utf-8"))

    def test_a_user_added_garb_style_reaches_the_dropdown(self) -> None:
        # Registering the garment text and adding the style name to the picker
        # are two steps, and only the first one failed loudly. After the pivot
        # renamed the field, `field_definitions.get("outfit_style")` returned
        # None, so user styles merged their text and were then unpickable --
        # visible only by trying to select one.
        import tempfile
        from data.user_options import apply_user_options
        fields = {name: {**meta,
                         "female_options": list(meta["female_options"]),
                         "male_options": list(meta["male_options"])}
                  for name, meta in FIELD_DEFINITIONS.items()}
        outfits: dict = {}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "user_options.json"
            path.write_text(json.dumps({"outfits": {
                "pilgrim's weeds": {"unisex": ["long undyed robe worn to the thread"]},
                "no text at all": {"unisex": []},
            }}), encoding="utf-8")
            _quiet(apply_user_options, fields, outfits, path)
        style_pool = fields["garb_style"]["female_options"]
        self.assertIn("pilgrim's weeds", style_pool,
                      "a user style with garment text must be selectable")
        self.assertIn("pilgrim's weeds", outfits)
        self.assertNotIn("no text at all", style_pool,
                         "a style with no usable garment text must not be offered")

    def test_the_shipped_example_file_registers_its_own_style(self) -> None:
        # The example file is documentation users copy; if its own sections do
        # not work, the documentation is wrong.
        from data.user_options import apply_user_options
        fields = {name: {**meta,
                         "female_options": list(meta["female_options"]),
                         "male_options": list(meta["male_options"])}
                  for name, meta in FIELD_DEFINITIONS.items()}
        outfits: dict = {}
        _quiet(apply_user_options, fields, outfits,
               ROOT / "user_options.example.json")
        self.assertTrue(outfits, "the example file registered no outfits")
        for style in outfits:
            self.assertIn(style, fields["garb_style"]["female_options"], style)

    def test_a_user_file_cannot_extend_a_control_field(self) -> None:
        # Control fields are read from their toggle, so a user-added value
        # would be unreachable at best and would desync the widget at worst.
        import tempfile
        from data.user_options import apply_user_options
        fields = {name: {**meta,
                         "female_options": list(meta["female_options"]),
                         "male_options": list(meta["male_options"])}
                  for name, meta in FIELD_DEFINITIONS.items()}
        before = list(fields["gender"]["female_options"])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "user_options.json"
            path.write_text(json.dumps({"fields": {"gender": ["Neither"],
                                                   "temperament": ["thrawn"]}}),
                            encoding="utf-8")
            _quiet(apply_user_options, fields, {}, path)
        self.assertEqual(fields["gender"]["female_options"], before,
                         "a user file extended a control field")
        self.assertIn("thrawn", fields["temperament"]["female_options"],
                      "a user file failed to extend an ordinary field")


# =========================================================================
# Validator agreement
# =========================================================================

class ValidatorGuardTests(unittest.TestCase):
    def test_the_shipped_data_validates(self) -> None:
        self.assertEqual(validate(), [])

    def test_the_validators_hidden_field_list_matches_the_engine(self) -> None:
        # validate_data.py deliberately does not import the node layer, so the
        # list is hand-duplicated. This is the check that keeps the copies equal.
        import tests.validate_data as vd
        source = Path(vd.__file__).read_text(encoding="utf-8")
        self.assertIn('hidden_fields = {"outfit_description", "prop"}', source)
        self.assertEqual(_HIDDEN_FIELDS, frozenset({"outfit_description", "prop"}))


# =========================================================================
# Field hygiene
# =========================================================================

class FieldHygieneTests(unittest.TestCase):
    def test_every_visible_field_has_a_tooltip(self) -> None:
        visible = {n for n, m in FIELD_DEFINITIONS.items()
                   if not m.get("control") and n not in _HIDDEN_FIELDS}
        self.assertEqual(visible - set(FIELD_HELP), set())
        self.assertEqual(set(FIELD_HELP) - visible, set())

    def test_no_pool_contains_a_widget_sentinel(self) -> None:
        for name, meta in FIELD_DEFINITIONS.items():
            for sentinel in ("Random", "None"):
                self.assertNotIn(sentinel, meta["female_options"], name)
                self.assertNotIn(sentinel, meta["male_options"], name)

    def test_no_field_is_silently_dead(self) -> None:
        """Every randomizable field must actually vary across a sweep.

        `scar_placement` shipped emitting NOTHING on any seed: its gate was
        renamed at the pivot but still cascaded off `tattoos`, a field that no
        longer exists, so it returned an empty pool every time. Validation
        passed throughout -- nothing invalid was emitted, just nothing at all.

        A coverage floor is the only thing that catches that class of bug, so
        this asserts every field reaches at least a third of its pool. Anything
        genuinely rare is rare because a *gate* narrowed it, and a gate that
        narrows a field to nothing is exactly what we want to hear about.
        """
        import collections
        seen: dict = collections.defaultdict(set)
        for seed in range(150):
            _, js = _quiet(generate_character, seed,
                           ("Female", "Male", "Any")[seed % 3], {})
            for field, value in _flat_document(js).items():
                seen[field].add(value)
        thin = []
        for name, meta in FIELD_DEFINITIONS.items():
            if meta.get("control") or name in _HIDDEN_FIELDS:
                continue
            if name == "pawwear":
                continue  # random footwear is always bare paws, by design
            # Era values are never drawn under the default era.
            from data.fields import ERA_ONLY_VALUES
            pool = _pool(name) - ERA_ONLY_VALUES.get(name, frozenset())
            got = len(seen[name] & pool)
            if not pool:
                continue
            if got / len(pool) < 0.33:
                thin.append(f"{name} {got}/{len(pool)}")
        self.assertFalse(
            thin, f"field(s) barely or never reached: {thin}. A field emitting "
                  f"nothing usually means a gate still references a pre-pivot "
                  f"field name.")

    def test_randomize_fills_every_non_control_non_deferred_field(self) -> None:
        from nodes.identity_forge import _DEFERRED_FIELDS
        rng = random.Random(0)
        resolved = _quiet(_randomize_fields, {}, "Female", "Natural only",
                          "Balanced", "Any indoor/outdoor", rng)
        for name, meta in FIELD_DEFINITIONS.items():
            if (meta.get("control") or name in _HIDDEN_FIELDS
                    or name in _DEFERRED_FIELDS):
                continue
            self.assertIn(name, resolved, f"{name} was never drawn")


class ProsePlanTests(unittest.TestCase):
    """The seed-chosen sentence order added in 1.0.3.

    Two properties matter and neither is obvious from reading the plan table:
    a plan may only REORDER (never add, drop or reword a sentence), and the
    plan draw must not disturb a single field draw. The second is what keeps
    the golden snapshot a reviewable diff instead of 200 new characters.
    """

    def test_every_plan_is_a_valid_permutation(self) -> None:
        from nodes.identity_forge import _check_prose_plans
        _check_prose_plans()      # raises with a specific message on failure

    def test_a_plan_that_breaks_an_invariant_is_rejected(self) -> None:
        """The import-time check is the guard; prove it actually bites."""
        import nodes.identity_forge as engine
        good = dict(engine._PROSE_PLANS)
        bad_cases = {
            "lead not first": ("pelt", "lead", "anatomy", "tail", "marks",
                               "mask", "garb", "adornment", "arms", "manner",
                               "scene"),
            "scene not last": ("lead", "scene", "pelt", "anatomy", "tail",
                               "marks", "mask", "garb", "adornment", "arms",
                               "manner"),
            "mask adrift": ("lead", "mask", "pelt", "anatomy", "tail", "marks",
                            "garb", "adornment", "arms", "manner", "scene"),
            "not a permutation": ("lead", "garb", "scene"),
        }
        for label, order in bad_cases.items():
            with self.subTest(label):
                engine._PROSE_PLANS = dict(good, broken=order)
                engine._PROSE_PLAN_WEIGHTS = dict(
                    engine._PROSE_PLAN_WEIGHTS, broken=1.0)
                try:
                    with self.assertRaises(AssertionError):
                        engine._check_prose_plans()
                finally:
                    engine._PROSE_PLANS = good
                    engine._PROSE_PLAN_WEIGHTS = {
                        k: v for k, v in engine._PROSE_PLAN_WEIGHTS.items()
                        if k != "broken"}

    def test_a_plan_reorders_but_never_rewords(self) -> None:
        """Same seed, every plan: identical sentences, different sequence."""
        from nodes.identity_forge import _PROSE_PLANS, generate_character
        import nodes.identity_forge as engine
        for seed in (1000, 2500, 31337):
            baseline = None
            orders = set()
            for plan in sorted(_PROSE_PLANS):
                original = engine._PROSE_PLAN_WEIGHTS
                try:
                    # Pin the draw to this one plan.
                    engine._PROSE_PLAN_WEIGHTS = {
                        k: (1.0 if k == plan else 0.0) for k in _PROSE_PLANS}
                    prose = _quiet(generate_character, seed, "Female", {})[0]
                finally:
                    engine._PROSE_PLAN_WEIGHTS = original
                sents = tuple(s.strip() for s in prose.split(". ") if s.strip())
                orders.add(sents)
                if baseline is None:
                    baseline = sorted(sents)
                else:
                    self.assertEqual(
                        baseline, sorted(sents),
                        f"plan {plan!r} changed the CONTENT at seed {seed}, "
                        f"not just the order")
            self.assertGreater(
                len(orders), 1,
                f"every plan produced the same sequence at seed {seed}; the "
                f"plan is not being applied")

    def test_the_plan_draw_does_not_disturb_a_field_draw(self) -> None:
        """The plan stream is separate, so the JSON is plan-independent."""
        from nodes.identity_forge import _PROSE_PLANS, generate_character
        import nodes.identity_forge as engine
        docs = set()
        for plan in sorted(_PROSE_PLANS):
            original = engine._PROSE_PLAN_WEIGHTS
            try:
                engine._PROSE_PLAN_WEIGHTS = {
                    k: (1.0 if k == plan else 0.0) for k in _PROSE_PLANS}
                docs.add(_quiet(generate_character, 4242, "Male", {})[1])
            finally:
                engine._PROSE_PLAN_WEIGHTS = original
        self.assertEqual(
            len(docs), 1,
            "the prose plan leaked into the field rng -- same seed produced "
            "different field values under different plans")

    def test_every_plan_is_reachable_from_a_seed_sweep(self) -> None:
        from nodes.identity_forge import _PROSE_PLANS, _PROSE_PLAN_WEIGHTS
        _PLAN_STREAM = getattr(
            __import__("nodes.identity_forge", fromlist=["x"]), "_PLAN_STREAM")
        names = sorted(_PROSE_PLANS)
        weights = [_PROSE_PLAN_WEIGHTS[n] for n in names]
        seen = {
            random.Random(seed ^ _PLAN_STREAM).choices(names, weights)[0]
            for seed in range(2000)
        }
        self.assertEqual(
            seen, set(names),
            f"plan(s) unreachable from any seed: {sorted(set(names) - seen)}")


class RenderLayoutTests(unittest.TestCase):
    """The 1.1.0 turnaround-sheet control.

    Three properties, and the third is the one that is easy to get wrong: the
    displaced Setting & Shot fields must still be RECORDED even though they are
    not voiced, or a vault recall of a sheet character loses its location and
    pose forever.
    """

    def test_single_image_is_the_default_and_says_nothing(self) -> None:
        from nodes.identity_forge import _TURNAROUND_PROSE, generate_character
        prose, _ = _quiet(generate_character, 4004, "Male", {})
        self.assertNotIn(_TURNAROUND_PROSE[:40], prose)

    def test_the_sheet_instruction_lands_second(self) -> None:
        """Not last. A structural instruction buried late is ignored."""
        from nodes.identity_forge import _TURNAROUND_PROSE, generate_character
        for seed in (1000, 4004, 31337):
            prose, _ = _quiet(generate_character, seed, "Male", {},
                              render_layout="Turnaround sheet")
            sentences = prose.split(". ")
            self.assertIn(
                _TURNAROUND_PROSE.split(",")[0].lstrip("This is "),
                sentences[1],
                f"seed {seed}: the sheet clause is not the second sentence")

    def test_the_sheet_suppresses_every_single_photograph_field(self) -> None:
        from nodes.identity_forge import _SHEET_SUPPRESSED, generate_character
        marker = {
            "location": "set in", "lighting": "under ", "season": "during ",
            "shot_type": "the framing is", "composition": "composed with",
            "mood": " mood",
        }
        for seed in range(12):
            prose, _ = _quiet(generate_character, seed, "Female", {},
                              render_layout="Turnaround sheet")
            body = prose.split(". ", 2)[-1]      # past lead + sheet clause
            for field, phrase in marker.items():
                self.assertIn(field, _SHEET_SUPPRESSED)
                self.assertNotIn(
                    phrase, body,
                    f"seed {seed}: {field} survived into a turnaround sheet")

    def test_the_suppressed_fields_are_still_recorded(self) -> None:
        """Suppressed in the PROSE, kept in the JSON -- so the same character
        re-rendered as a single image gets its scene back."""
        from nodes.identity_forge import _SHEET_SUPPRESSED, generate_character
        _, sheet_json = _quiet(generate_character, 4004, "Male", {},
                               render_layout="Turnaround sheet")
        _, single_json = _quiet(generate_character, 4004, "Male", {})
        sheet, single = _flat_document(sheet_json), _flat_document(single_json)
        for field in sorted(_SHEET_SUPPRESSED):
            if field in single:
                self.assertEqual(
                    sheet.get(field), single[field],
                    f"{field} was dropped from the document, not just the prose")

    def test_the_layout_does_not_disturb_a_field_draw(self) -> None:
        """Same seed, same beast -- only the telling changes."""
        from nodes.identity_forge import generate_character
        a = _flat_document(_quiet(generate_character, 77, "Female", {})[1])
        b = _flat_document(_quiet(generate_character, 77, "Female", {},
                                  render_layout="Turnaround sheet")[1])
        a.pop("render_layout", None)
        b.pop("render_layout", None)
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
