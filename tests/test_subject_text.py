"""``subject_text``: the third output of the main node.

The beast and its kit without pose, scene or sheet layout, for a graph that
brings its own scene. Workflows built on the original pack link output slot 2;
without it ComfyUI drops the whole branch at validation.
"""
import json
import unittest

from nodes.identity_forge import (
    _LAYOUT_SINGLE, _SHEET_SUPPRESSED, _TURNAROUND, _TURNAROUND_PROSE, IdentityForge,
    generate_character,
)

def _sentences(text: str) -> list[str]:
    return [s for s in text.rstrip(".").split(". ") if s]


class SubjectTextTests(unittest.TestCase):
    def test_third_output_is_appended_after_the_two_existing(self):
        names = [o.display_name for o in IdentityForge.define_schema().outputs]
        self.assertEqual(names, ["prompt_text", "prompt_json", "subject_text"])

    def test_execute_returns_three_values(self):
        out = IdentityForge.execute(seed=7)
        args = tuple(out.args)
        self.assertEqual(len(args), 3)
        self.assertTrue(args[2])

    def test_subject_is_the_prose_minus_scene_sentences(self):
        for seed in range(200):
            prose, js, subject = generate_character(seed, "Any", {}, with_subject=True)
            full, kept = _sentences(prose), _sentences(subject)
            # Every subject sentence is in the full prose, in the same order.
            it = iter(full)
            self.assertTrue(all(s in it for s in kept), (seed, subject))
            self.assertLess(len(kept), len(full) + 1)
            fields = {}
            for group in json.loads(js).values():
                if isinstance(group, dict):
                    fields.update(group)
            low = subject.lower()
            # The scene sentence is the one carrying the framing; it must be gone.
            self.assertFalse(any(" expression is " in f" {x.lower()}" for x in kept),
                             (seed, subject))
            for name in _SHEET_SUPPRESSED | {"expression"}:
                value = fields.get(name)
                if isinstance(value, str) and value and value != "None" and len(value) > 12:
                    self.assertNotIn(value.lower(), low, (seed, name))

    def test_default_return_is_still_a_pair(self):
        self.assertEqual(len(generate_character(3, "Any", {})), 2)

    def test_sheet_layout_is_left_out(self):
        prose, _, subject = generate_character(
            5, "Any", {}, render_layout=_TURNAROUND, with_subject=True)
        self.assertIn(_TURNAROUND_PROSE[:30], prose)
        self.assertNotIn(_TURNAROUND_PROSE[:30], subject)
        self.assertNotEqual(_TURNAROUND, _LAYOUT_SINGLE)
