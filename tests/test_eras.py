"""The ``era`` control: another period's clothes, gear and places, on request.

Two promises are pinned here. The default era is invisible: same seed, same
beast, same document as before eras existed. And another era is closed: no
value from the old world leaks into a field that era owns, and the solver
never has to print a complaint to get there.
"""
from __future__ import annotations

import contextlib
import io
import json
import unittest

from data.eras import ERA_DEFAULT, ERA_OPTIONS, ERA_RANDOM, ERAS
from data.fields import ERA_BANNED, ERA_ONLY_VALUES, ERA_POOLS, FIELD_DEFINITIONS
from nodes.identity_forge import IdentityForge, _is_absent, era_filter
from nodes.identity_forge_sheets import (
    _SCENE_SHEETS, _TOUR, resolve_outfit_sheet, resolve_scene_sheet,
    wearable_styles,
)
from tests.support import _flat_document

SEEDS = range(120)


def _roll(seed: int, **widgets) -> tuple[tuple[str, ...], str]:
    """One run of the real node: its outputs and whatever the solver printed."""
    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        out = IdentityForge.execute(seed=seed, **widgets)
    return tuple(out.args), log.getvalue()


class DefaultEraTests(unittest.TestCase):
    def test_the_default_era_changes_nothing(self) -> None:
        for seed in SEEDS:
            self.assertEqual(_roll(seed)[0], _roll(seed, era=ERA_DEFAULT)[0])

    def test_a_redwall_beast_never_draws_an_era_value(self) -> None:
        for seed in SEEDS:
            (prose, document, _), _log = _roll(seed)
            for field, value in _flat_document(document).items():
                self.assertNotIn(value, ERA_ONLY_VALUES.get(field, ()), field)
            self.assertNotIn("era", json.loads(document)["_meta"])
            self.assertNotIn("1930s", prose)

    def test_the_default_filter_returns_the_old_pool_in_order(self) -> None:
        for field, foreign in ERA_ONLY_VALUES.items():
            pool = FIELD_DEFINITIONS[field]["female_options"]
            kept = era_filter(field, pool, ERA_DEFAULT)
            self.assertEqual(kept, [v for v in pool if v not in foreign])
            self.assertTrue(kept, f"{field} has no Redwall value left")

    def test_an_unknown_era_falls_back_to_the_default(self) -> None:
        self.assertEqual(_roll(7, era="the Bronze Age")[0], _roll(7)[0])


class EraRollTests(unittest.TestCase):
    def test_every_era_field_holds_an_era_value(self) -> None:
        for era, pools in ERA_POOLS.items():
            for seed in SEEDS:
                (_prose, document, _), log = _roll(seed, era=era)
                self.assertEqual(log, "", f"{era} seed {seed}: the solver complained")
                fields = _flat_document(document)
                for field, allowed in pools.items():
                    value = fields.get(field)
                    if value is None or _is_absent(value):
                        continue
                    self.assertIn(value, allowed, f"{era} seed {seed}: {field}")

    def test_an_empty_era_pool_means_none_of_that_kind(self) -> None:
        for seed in SEEDS:
            fields = _flat_document(_roll(seed, era="1930s")[0][1])
            for field in ("armour", "shield"):
                self.assertTrue(_is_absent(fields.get(field, "None")), fields.get(field))

    def test_the_prose_and_the_document_name_the_era(self) -> None:
        for era, spec in ERAS.items():
            (prose, document, subject), _log = _roll(3, era=era)
            self.assertIn(spec["note"], prose)
            self.assertIn(spec["note"], subject)
            self.assertEqual(json.loads(document)["_meta"]["era"], era)

    def test_a_locked_value_survives_any_era(self) -> None:
        (_prose, document, _), _log = _roll(5, era="1930s", cloak="a clan-checked plaid")
        self.assertEqual(_flat_document(document)["cloak"], "a clan-checked plaid")

    def test_the_random_era_is_seeded_and_reaches_every_era(self) -> None:
        seen = set()
        for seed in SEEDS:
            first, _ = _roll(seed, era=ERA_RANDOM)
            self.assertEqual(first, _roll(seed, era=ERA_RANDOM)[0])
            seen.add(json.loads(first[1])["_meta"].get("era", ERA_DEFAULT))
        self.assertEqual(seen, set(ERA_OPTIONS) - {ERA_RANDOM})


class EraDataTests(unittest.TestCase):
    def test_every_era_value_is_a_real_pool_value(self) -> None:
        for era, pools in ERA_POOLS.items():
            for field, allowed in pools.items():
                pool = set(FIELD_DEFINITIONS[field]["female_options"])
                self.assertLessEqual(allowed, pool, f"{era}: {field}")

    def test_every_era_style_has_footwear_from_its_own_era(self) -> None:
        for era, spec in ERAS.items():
            self.assertEqual(set(spec["garb"]), set(spec["pawwear_by_style"]))
            for style, shoes in spec["pawwear_by_style"].items():
                self.assertLessEqual(set(shoes), ERA_POOLS[era]["pawwear"], style)

    def test_the_control_is_the_last_widget_input(self) -> None:
        # widgets_values is positional; only an append is safe.
        inputs = [spec.id for spec in IdentityForge.define_schema().inputs]
        self.assertEqual(inputs[-2:], ["era", "archetype_json"])


class EraSheetTests(unittest.TestCase):
    def test_an_outfit_sheet_stays_in_the_beasts_era(self) -> None:
        for seed in range(12):
            document = _roll(seed, era="1930s")[0][1]
            styles = wearable_styles(json.loads(document))
            self.assertTrue(styles)
            self.assertLessEqual(set(styles), ERA_POOLS["1930s"]["garb_style"])
            log = io.StringIO()
            with contextlib.redirect_stdout(log):
                prompts, _labels = resolve_outfit_sheet(document)
            self.assertEqual(log.getvalue(), "")
            self.assertTrue(all(ERAS["1930s"]["note"] in p for p in prompts))

    def test_a_redwall_outfit_sheet_offers_no_era_style(self) -> None:
        styles = wearable_styles(json.loads(_roll(1)[0][1]))
        self.assertFalse(set(styles) & ERA_ONLY_VALUES["garb_style"])

    def test_the_tour_stays_in_mossflower(self) -> None:
        tour = next(places for name, places in _SCENE_SHEETS.items()
                    if name.startswith(_TOUR))
        self.assertFalse(set(tour) & ERA_ONLY_VALUES["location"])

    def test_an_era_place_is_lit_by_its_own_era(self) -> None:
        document = _roll(2)[0][1]                    # a Redwall beast
        sheet = next(name for name in _SCENE_SHEETS if name.startswith("1930s interiors"))
        log = io.StringIO()
        with contextlib.redirect_stdout(log):
            prompts, _labels = resolve_scene_sheet(document, sheet)
        self.assertEqual(log.getvalue(), "")
        self.assertTrue(prompts)
        old_light = (set(FIELD_DEFINITIONS["lighting"]["female_options"])
                     - ERA_POOLS["1930s"]["lighting"])
        for prompt in prompts:
            self.assertFalse([light for light in old_light if light in prompt], prompt)


class EraBannedTests(unittest.TestCase):
    """An era can refuse older values in fields it does not own."""

    def test_a_banned_value_is_never_rolled_and_the_solver_stays_quiet(self):
        banned = ERA_BANNED["1930s"]
        scarred = 0
        for seed in range(600):
            (_prose, document, _), log = _roll(seed, era="1930s")
            self.assertEqual(log, "", seed)
            fields = _flat_document(document)
            for field, values in banned.items():
                self.assertNotIn(fields.get(field), values, (seed, field))
            scarred += not _is_absent(fields.get("battle_scars"))
        # Rare, not gone: the era's absence figure is 0.9 against the engine's 0.6.
        self.assertTrue(0 < scarred < 600 * 0.2, scarred)

    def test_the_default_era_still_rolls_them(self):
        banned = ERA_BANNED["1930s"]
        seen = set()
        for seed in range(600):
            fields = _flat_document(_roll(seed)[0][1])
            seen.update(f for f, values in banned.items() if fields.get(f) in values)
        self.assertEqual(seen, set(banned))

    def test_a_locked_banned_value_survives(self):
        value = "a shredded ear-tip"
        (_prose, document, _), _log = _roll(3, era="1930s", species="fox", ears=value)
        self.assertEqual(_flat_document(document)["ears"], value)


class UnshodTests(unittest.TestCase):
    """Random footwear is always bare paws; a locked value is left alone."""

    def test_no_random_roll_wears_footwear_in_any_era(self):
        for era in (ERA_DEFAULT, "1930s"):
            for seed in range(400):
                (_prose, document, _), log = _roll(seed, era=era)
                self.assertEqual(log, "", (era, seed))
                self.assertIn(_flat_document(document).get("pawwear", "bare paws"),
                              ("bare paws",), (era, seed))

    def test_a_locked_boot_is_still_a_boot(self):
        (prose, document, _), _log = _roll(4, species="searat",
                                           garb_style="corsair plunder",
                                           pawwear="tall sea boots")
        self.assertEqual(_flat_document(document)["pawwear"], "tall sea boots")
        self.assertIn("tall sea boots", prose)


class EveryEraTests(unittest.TestCase):
    """What the 1930s taught, held for every era in the table."""

    def test_every_era_rolls_only_its_own_values_quietly(self):
        for era, spec in ERAS.items():
            allowed, banned = ERA_POOLS[era], ERA_BANNED.get(era, {})
            cloth = spec.get("fabric_by_style", {})
            self.assertEqual(set(cloth), set(spec["garb"]), era)
            for seed in range(300):
                (prose, document, _), log = _roll(seed, era=era)
                self.assertEqual(log, "", (era, seed))
                self.assertIn(spec["note"], prose, (era, seed))
                fields = _flat_document(document)
                for field, value in fields.items():
                    if not isinstance(value, str) or _is_absent(value):
                        continue
                    if field in allowed:
                        self.assertIn(value, allowed[field], (era, seed, field))
                    self.assertNotIn(value, banned.get(field, ()), (era, seed, field))
                self.assertEqual(fields.get("pawwear", "bare paws"), "bare paws", (era, seed))
                style, fabric = fields.get("garb_style"), fields.get("garb_fabric")
                if style in cloth and fabric:
                    self.assertIn(fabric, cloth[style], (era, seed, style))
                kinds = set(spec["style_kinds"].get(style, ()))
                for field, by_value in spec["gear_kinds"].items():
                    suits = by_value.get(fields.get(field))
                    if suits is not None:
                        self.assertTrue(kinds & set(suits), (era, seed, style, fields[field]))

    def test_every_era_place_and_style_is_reached(self):
        for era, spec in ERAS.items():
            places = {v for fam in spec["location_families"].values() for v in fam["variants"]}
            seen_places, seen_styles = set(), set()
            for seed in range(1500):
                fields = _flat_document(_roll(seed, era=era)[0][1])
                seen_places.add(fields.get("location")); seen_styles.add(fields.get("garb_style"))
            self.assertFalse(places - seen_places, era)
            self.assertFalse(set(spec["garb"]) - seen_styles, era)


class EraAbsenceTests(unittest.TestCase):
    def test_most_modern_beasts_are_unarmed_and_a_lock_still_arms_one(self):
        armed = sum(_flat_document(_roll(seed, era="Modern")[0][1]).get("weapon", "no weapon") != "no weapon"
                    for seed in range(400))
        self.assertLess(armed, 140)
        fields = _flat_document(_roll(3, era="Modern", weapon="a crowbar")[0][1])
        self.assertEqual(fields["weapon"], "a crowbar")


class EraClothTests(unittest.TestCase):
    """An era style is cut only from the cloth its era lists for it."""

    def test_no_style_rolls_a_fabric_outside_its_list(self):
        cloth = ERAS["1930s"]["fabric_by_style"]
        self.assertEqual(set(cloth), set(ERAS["1930s"]["garb"]))
        for seed in range(600):
            fields = _flat_document(_roll(seed, era="1930s")[0][1])
            style, fabric = fields.get("garb_style"), fields.get("garb_fabric")
            if style in cloth and fabric:
                self.assertIn(fabric, cloth[style], (seed, style))


if __name__ == "__main__":
    unittest.main()
