"""The Turnaround node: one resolved beast, N camera views, nothing else moved."""
from __future__ import annotations

import contextlib
import io
import unittest

from data.cosplayers import COSPLAYERS
from data.fields import FIELD_DEFINITIONS
from nodes.identity_forge import IdentityForge
from nodes.identity_forge_cosplayer import build_cosplayer_json
from nodes.identity_forge_turnaround import (
    _BACK, _FACE_ONLY_FIELDS, _FRAMINGS, _KEEP_POSE, _NEUTRAL_POSES,
    _ROTATION_LABELS, _VIEW_SETS, IdentityForgeTurnaround, compose_shot,
    resolve_turnaround,
)
from tests.support import _flat_document


def _quiet(fn, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*args, **kwargs)


def _resolved(seed: int, preset: str = "", **widgets) -> tuple[str, str]:
    out = _quiet(IdentityForge.execute, seed=seed, archetype_json=preset, **widgets)
    return tuple(out.args)[:2]


def _sentences(prose: str) -> set[str]:
    return {part.strip().rstrip(".") for part in prose.split(". ") if part.strip()}


class TurnaroundVocabularyTests(unittest.TestCase):
    def test_every_phrase_is_a_real_pool_value(self) -> None:
        shots = set(FIELD_DEFINITIONS["shot_type"]["female_options"])
        poses = set(FIELD_DEFINITIONS["pose"]["female_options"])
        for rotation in _ROTATION_LABELS:
            self.assertIn(rotation, shots)
        for framing in filter(None, _FRAMINGS.values()):
            self.assertIn(framing, shots)
        for pose in _NEUTRAL_POSES:
            self.assertIn(pose, poses)

    def test_view_sets_use_only_labelled_rotations(self) -> None:
        for rotations in _VIEW_SETS.values():
            self.assertLessEqual(set(rotations), set(_ROTATION_LABELS))

    def test_the_face_fields_exist(self) -> None:
        self.assertLessEqual(_FACE_ONLY_FIELDS, set(FIELD_DEFINITIONS))
        self.assertNotIn("head_shape", _FACE_ONLY_FIELDS)
        self.assertNotIn("ears", _FACE_ONLY_FIELDS)


class TurnaroundTests(unittest.TestCase):
    def test_one_prompt_and_label_per_view(self) -> None:
        _, doc = _resolved(3)
        for name, rotations in _VIEW_SETS.items():
            prompts, labels = _quiet(resolve_turnaround, doc, name)
            self.assertEqual(len(prompts), len(rotations))
            self.assertEqual(labels[0], "1-front")
            self.assertEqual(len(set(prompts)), len(prompts), "views must differ")

    def test_views_differ_only_in_the_camera(self) -> None:
        # Every view is the same beast: the only sentence allowed to change is
        # the one carrying the shot (the back view is checked separately).
        for seed in range(12):
            _, doc = _resolved(seed)
            prompts, _ = _quiet(resolve_turnaround, doc, "Front + profile (2)")
            front, profile = (_sentences(p) for p in prompts)
            changed = front ^ profile
            self.assertTrue(changed, f"seed {seed}: identical views")
            for sentence in changed:
                self.assertTrue(
                    "straight-on eye level" in sentence or "side profile" in sentence,
                    f"seed {seed}: a non-camera sentence changed: {sentence[:120]}")

    def test_the_beast_is_the_one_that_was_resolved(self) -> None:
        # Keeping the pose and replaying the original framing must give back
        # the original sentences, apart from the shot.
        for seed in range(12):
            prose, doc = _resolved(seed)
            flat = _flat_document(doc)
            prompts, _ = _quiet(resolve_turnaround, doc, "Front + profile (2)",
                                "Unspecified", _KEEP_POSE)
            original = {s for s in _sentences(prose) if flat["shot_type"] not in s}
            replayed = {s for s in _sentences(prompts[0])
                        if "straight-on eye level" not in s}
            self.assertEqual(original, replayed, f"seed {seed}")

    def test_a_canon_beast_and_a_sheet_character_both_replay(self) -> None:
        name = next(iter(COSPLAYERS))
        _, canon = _resolved(1, build_cosplayer_json(name, 0, "Full character"))
        prompts, _ = _quiet(resolve_turnaround, canon, "Turnaround (4)")
        self.assertEqual(len(prompts), 4)
        # A character saved from a five-panel sheet run replays as single images.
        sheet_option = FIELD_DEFINITIONS["render_layout"]["female_options"][-1]
        _, sheet = _resolved(2, render_layout=sheet_option)
        for prompt in _quiet(resolve_turnaround, sheet, "Front + back (2)")[0]:
            self.assertNotIn("panel", prompt.lower())
            self.assertNotIn("turnaround sheet", prompt.lower())

    def test_the_back_view_omits_the_face(self) -> None:
        # A furred beast keeps its face in fields, so the back view can drop it.
        _, doc = _resolved(5, species="mouse", expression="a warm smile")
        flat = _flat_document(doc)
        prompts, labels = _quiet(resolve_turnaround, doc, "Front + back (2)")
        self.assertEqual(labels, ["1-front", "2-back"])
        front, back = prompts
        self.assertIn(_BACK, back)
        for field in ("expression", "eye_color", "whiskers", "muzzle"):
            value = flat.get(field)
            if not value or value.startswith("no "):
                continue
            self.assertIn(value, front, f"{field} missing from the front view")
            self.assertNotIn(value, back, f"{field} leaked into the back view")

    def test_shot_composition(self) -> None:
        self.assertEqual(compose_shot("Full body", "side profile"),
                         "full body shot, side profile")
        self.assertEqual(compose_shot("Unspecified", "side profile"), "side profile")

    def test_a_malformed_document_still_returns_views(self) -> None:
        for bad in ("", "not json", "[]"):
            prompts, labels = _quiet(resolve_turnaround, bad, "Front + back (2)")
            self.assertEqual(len(prompts), 2)

    def test_the_node_outputs_two_lists(self) -> None:
        schema = IdentityForgeTurnaround.define_schema()
        self.assertEqual(schema.node_id, "IdentityForgeTurnaround")
        self.assertTrue(all(o.is_output_list for o in schema.outputs))
        _, doc = _resolved(4)
        out = _quiet(IdentityForgeTurnaround.execute, character_json=doc,
                     views="Turnaround (6)")
        prompts, labels = out.args
        self.assertEqual((len(prompts), len(labels)), (6, 6))


if __name__ == "__main__":
    unittest.main()
