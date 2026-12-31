"""The sheet nodes: one resolved beast varied along one axis, nothing else."""
from __future__ import annotations

import contextlib
import io
import json
import unittest

from data.constraints import lock_clash
from data.cosplayers import COSPLAYERS
from data.fields import FIELD_DEFINITIONS
from nodes.identity_forge import IdentityForge
from nodes.identity_forge_cosplayer import build_cosplayer_json
from nodes.identity_forge_sheets import (
    _AGE_SHEETS, _EXPRESSION_SHEETS, _EXPRESSION_VIEWS, _KEEP_FRAMING,
    _SCENE_SHEETS, IdentityForgeAgeProgression, IdentityForgeExpressionSheet,
    IdentityForgeOutfitSheet, IdentityForgeSceneSheet, resolve_age_progression,
    resolve_expression_sheet, resolve_outfit_sheet, resolve_scene_sheet,
    wearable_styles,
)
from tests.support import _flat_document

SEEDS = range(25)


def _resolved(seed: int, preset: str = "", **widgets) -> tuple[str, str]:
    with contextlib.redirect_stdout(io.StringIO()):
        out = IdentityForge.execute(seed=seed, archetype_json=preset, **widgets)
    return tuple(out.args)[:2]


def _run(fn, *args):
    """Call a resolver; return its result and whatever the solver printed."""
    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        result = fn(*args)
    return result, log.getvalue()


def _sentences(prose: str) -> set[str]:
    return {part.strip().rstrip(".") for part in prose.split(". ") if part.strip()}


def _pool(field: str) -> set[str]:
    definition = FIELD_DEFINITIONS[field]
    return set(definition["female_options"]) | set(definition["male_options"])


class SheetVocabularyTests(unittest.TestCase):
    def test_every_pinned_value_is_a_real_pool_value(self) -> None:
        for expression, mood in _EXPRESSION_VIEWS.values():
            self.assertIn(expression, _pool("expression"))
            self.assertIn(mood, _pool("mood"))
        for names in _EXPRESSION_SHEETS.values():
            self.assertLessEqual(set(names), set(_EXPRESSION_VIEWS))
        for sheet, locations in _SCENE_SHEETS.items():
            self.assertTrue(locations, sheet)
            self.assertLessEqual(set(locations), _pool("location"))
        for stages in _AGE_SHEETS.values():
            self.assertLessEqual(set(stages), _pool("life_stage"))

    def test_the_sheet_name_states_its_size(self) -> None:
        for sheets in (_EXPRESSION_SHEETS, _SCENE_SHEETS, _AGE_SHEETS):
            for name, views in sheets.items():
                self.assertTrue(name.endswith(f"({len(views)})"), name)


class ExpressionSheetTests(unittest.TestCase):
    def test_only_the_expression_sentence_changes(self) -> None:
        for seed in SEEDS:
            _, doc = _resolved(seed)
            (prompts, labels), log = _run(resolve_expression_sheet, doc, "Basic (6)",
                                          _KEEP_FRAMING)
            self.assertEqual(len(prompts), 6)
            self.assertEqual(labels[0], "1-neutral")
            self.assertEqual(log, "", f"seed {seed}: the solver intervened")
            first = _sentences(prompts[0])
            for prompt in prompts[1:]:
                changed = _sentences(prompt) ^ first
                self.assertEqual(len(changed), 2, f"seed {seed}: {sorted(changed)}")

    def test_a_covered_face_gets_one_view(self) -> None:
        name = next(n for n, e in COSPLAYERS.items() if e.get("covers_face"))
        _, doc = _resolved(1, build_cosplayer_json(name, 0, "Full character"))
        with self.assertLogs("nodes.identity_forge_sheets", "WARNING"):
            prompts, labels = resolve_expression_sheet(doc)
        self.assertEqual(labels, ["1-masked"])


class SceneSheetTests(unittest.TestCase):
    def test_each_place_is_lit_as_it_allows(self) -> None:
        for seed in SEEDS:
            _, doc = _resolved(seed)
            for sheet, locations in list(_SCENE_SHEETS.items())[:3]:
                (prompts, labels), log = _run(resolve_scene_sheet, doc, sheet)
                # A solver warning or re-pick would mean a pinned place was
                # given lighting it forbids.
                self.assertEqual(log, "", f"seed {seed} {sheet}")
                self.assertEqual(len(prompts), len(locations))
                for location, prompt in zip(locations, prompts):
                    self.assertIn(location, prompt)

    def test_the_beast_does_not_change_between_places(self) -> None:
        _, doc = _resolved(3)
        # Not the tour: "St. Ninian's" would split as a sentence end.
        (prompts, _), _ = _run(resolve_scene_sheet, doc, "Abbey grounds (6)")
        self.assertEqual(len(prompts), 6)
        first = _sentences(prompts[0])
        for prompt in prompts[1:]:
            # Location, lighting, season and composition share one sentence.
            self.assertEqual(len(_sentences(prompt) ^ first), 2)

    def test_places_are_not_all_lit_alike(self) -> None:
        _, doc = _resolved(3)
        (prompts, _), _ = _run(resolve_scene_sheet, doc)
        lights = {light for prompt in prompts for light in _pool("lighting")
                  if light in prompt}
        self.assertGreater(len(lights), 2)

    def test_no_winter_light_in_another_season(self) -> None:
        for seed in SEEDS:
            _, doc = _resolved(seed)
            (prompts, _), _ = _run(resolve_scene_sheet, doc)
            for prompt in prompts:
                if "winter light" in prompt or "snow-reflected" in prompt:
                    self.assertIn("during winter", prompt, f"seed {seed}")


class OutfitSheetTests(unittest.TestCase):
    def test_every_style_is_one_the_beast_may_wear(self) -> None:
        for seed in SEEDS:
            _, doc = _resolved(seed)
            fields = _flat_document(doc)
            (prompts, labels), log = _run(resolve_outfit_sheet, doc)
            self.assertEqual(log, "", f"seed {seed}: the solver intervened")
            self.assertEqual(len(prompts), len(labels))
            self.assertGreaterEqual(len(prompts), 1)
            for style in wearable_styles(json.loads(doc)):
                self.assertFalse(
                    lock_clash("garb_style", style,
                               {"allegiance": fields["allegiance"]}),
                    f"seed {seed}: {style} is banned for {fields['allegiance']}")

    def test_the_first_view_is_the_beasts_own_outfit(self) -> None:
        for seed in SEEDS:
            prose, doc = _resolved(seed)
            if "garb_style" not in _flat_document(doc):
                continue
            (prompts, _), _ = _run(resolve_outfit_sheet, doc, "Wardrobe (4)",
                                   _KEEP_FRAMING)
            self.assertEqual(_sentences(prompts[0]), _sentences(prose), f"seed {seed}")
            self.assertEqual(len(set(prompts)), len(prompts), "outfits must differ")

    def test_a_canon_costume_is_replaced_per_view(self) -> None:
        name = next(iter(COSPLAYERS))
        _, doc = _resolved(2, build_cosplayer_json(name, 0, "Full character"))
        (prompts, labels), _ = _run(resolve_outfit_sheet, doc, "Wardrobe (4)")
        self.assertGreaterEqual(len(prompts), 2)
        self.assertEqual(len(set(prompts)), len(prompts))


class AgeProgressionTests(unittest.TestCase):
    def test_the_stage_changes_and_the_beast_does_not(self) -> None:
        seen_dibbun = False
        for seed in SEEDS:
            _, doc = _resolved(seed)
            fields = _flat_document(doc)
            (prompts, labels), log = _run(resolve_age_progression, doc)
            self.assertEqual(log, "", f"seed {seed}: the solver intervened")
            self.assertGreaterEqual(len(prompts), 3, f"seed {seed}: {labels}")
            for prompt in prompts:
                self.assertIn(fields["pelt_color"], prompt, f"seed {seed}")
            if labels[0] == "1-dibbun":
                seen_dibbun = True
                # A Dibbun carries nothing.
                weapon = fields.get("weapon", "")
                if weapon and not weapon.startswith("no "):
                    self.assertNotIn(weapon, prompts[0], f"seed {seed}")
        self.assertTrue(seen_dibbun, "no seed reached the Dibbun view")

    def test_a_stage_the_office_forbids_is_skipped(self) -> None:
        # Some office is barred from some stage; that view is dropped with a
        # warning rather than rendered with the office quietly changed.
        role = next(
            (r for r in sorted(_pool("role"))
             if any(lock_clash("life_stage", s, {"role": r}) for s in _pool("life_stage"))),
            None)
        self.assertIsNotNone(role, "no role constrains a life stage any more")
        _, doc = _resolved(4, role=role)
        self.assertEqual(_flat_document(doc)["role"], role)
        with self.assertLogs("nodes.identity_forge_sheets", "WARNING"):
            prompts, labels = resolve_age_progression(doc)
        self.assertLess(len(prompts), 5)
        for prompt in prompts:
            self.assertIn(role, prompt)


class SheetNodeTests(unittest.TestCase):
    def test_sheets_repeat_for_the_same_beast(self) -> None:
        _, doc = _resolved(6)
        for fn in (resolve_expression_sheet, resolve_scene_sheet,
                   resolve_outfit_sheet, resolve_age_progression):
            self.assertEqual(_run(fn, doc)[0], _run(fn, doc)[0], fn.__name__)

    def test_a_malformed_document_does_not_raise(self) -> None:
        for fn in (resolve_expression_sheet, resolve_scene_sheet,
                   resolve_outfit_sheet, resolve_age_progression):
            for bad in ("", "not json", "[]"):
                (prompts, labels), _ = _run(fn, bad)
                self.assertEqual(len(prompts), len(labels))

    def test_each_node_outputs_two_lists(self) -> None:
        _, doc = _resolved(7)
        for node in (IdentityForgeExpressionSheet, IdentityForgeSceneSheet,
                     IdentityForgeOutfitSheet, IdentityForgeAgeProgression):
            schema = node.define_schema()
            self.assertTrue(all(o.is_output_list for o in schema.outputs))
            with contextlib.redirect_stdout(io.StringIO()):
                prompts, labels = node.execute(character_json=doc).args
            self.assertEqual(len(prompts), len(labels))
            self.assertGreater(len(prompts), 1, schema.node_id)


if __name__ == "__main__":
    unittest.main()
