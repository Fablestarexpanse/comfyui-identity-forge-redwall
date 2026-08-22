"""Golden-snapshot regression net for the prose and JSON writers.

Generates a fixed matrix of characters at fixed seeds and diffs the result
against a checked-in snapshot. Every other test in the suite asserts on one
narrow property; this one asserts that the *whole output* is byte-identical to
what it was, which is the only cheap way to notice that a change to the sentence
plan quietly reworded four hundred other characters.

Written before the Redwall pivot deliberately (see docs/redwall-pivot.md). Its
job is Phase 4: the schema reset rewrites ``_format_prose`` and re-fixtures
~43 test classes at the same time, and without a snapshot a failure is
indistinguishable from a fixture that was always going to move. With one, the
question "did the prose change in a way I did not intend?" is a text diff.

**Regenerating.** When the output *should* change, run::

    python tests/test_golden.py --regenerate

and review the resulting diff by eye before committing it. That review is the
actual test -- an unreviewed regeneration is worse than no snapshot, because it
launders a regression into the baseline.

The matrix deliberately walks every control axis rather than only seeds: a bug
that only shows up under ``wardrobe="Any"`` or ``accessory_density="Maximal"``
is exactly the kind a seed sweep at default settings never reaches.
"""
from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from nodes.identity_forge import generate_character

SNAPSHOT = Path(__file__).resolve().parent / "fixtures" / "golden_prose.txt"

#: Control-axis combinations, cycled across the seed range. Kept small and
#: explicit rather than a full cross product: 200 characters is enough to catch
#: a sentence-plan change and small enough that the snapshot stays reviewable.
_AXES: tuple[dict, ...] = (
    {},
    {"gender": "Male"},
    {"gender": "Any"},
    {"wardrobe": "Feminine"},
    {"wardrobe": "Masculine"},
    {"wardrobe": "Any"},
    {"accessory_density": "Minimal"},
    {"accessory_density": "Maximal"},
    {"accessory_density": "None"},
    {"pelt_color_scope": "Full spectrum"},
    {"location_setting": "Indoor"},
    {"location_setting": "Outdoor"},
    {"location_setting": "Plain backdrop"},
)

CASES = 200


def _cases():
    """Yield ``(label, kwargs)`` for every golden case, in a stable order."""
    for i in range(CASES):
        axis = _AXES[i % len(_AXES)]
        kwargs = {"seed": 1000 + i, "gender": "Female", "locked": {}}
        kwargs.update(axis)
        label = f"{kwargs['seed']} " + " ".join(
            f"{k}={v}" for k, v in sorted(axis.items())) if axis else str(kwargs["seed"])
        yield label, kwargs


def render() -> str:
    """Render every golden case to the snapshot's text form.

    Engine warnings go to stdout and are swallowed: they are noise here, and
    several are expected (a gender-invalid lock being re-rolled, say). A
    constraint *violation* would still show up, because it changes the output.
    """
    chunks = []
    for label, kwargs in _cases():
        with contextlib.redirect_stdout(io.StringIO()):
            prose, js = generate_character(**kwargs)
        parsed = json.loads(js)
        chunks.append(
            f"### {label}\n{prose}\n"
            f"--- json ---\n{json.dumps(parsed, indent=2, sort_keys=True)}\n"
        )
    return "\n".join(chunks)


class GoldenProseTests(unittest.TestCase):
    def test_output_matches_the_committed_snapshot(self) -> None:
        self.assertTrue(
            SNAPSHOT.is_file(),
            f"{SNAPSHOT.relative_to(ROOT)} is missing. Create it with "
            f"`python tests/test_golden.py --regenerate`.",
        )
        expected = SNAPSHOT.read_text(encoding="utf-8")
        actual = render()
        if actual == expected:
            return
        # Report the first differing case by name rather than dumping 200
        # characters of prose into the failure message.
        exp_cases = expected.split("\n### ")
        act_cases = actual.split("\n### ")
        for i, (e, a) in enumerate(zip(exp_cases, act_cases)):
            if e != a:
                self.fail(
                    f"golden output changed, first at case {i} "
                    f"({a.splitlines()[0] if a else '?'}).\n"
                    f"expected: {e[:400]}\n\nactual:   {a[:400]}\n\n"
                    f"If the change is intended, regenerate with "
                    f"`python tests/test_golden.py --regenerate` and review the diff."
                )
        self.fail(
            f"golden output changed length: {len(exp_cases)} cases recorded, "
            f"{len(act_cases)} generated."
        )

    def test_the_matrix_actually_covers_every_control_axis(self) -> None:
        # A matrix that silently stopped varying would make the test above pass
        # while checking only the default path.
        labels = [label for label, _ in _cases()]
        self.assertEqual(len(labels), CASES)
        self.assertEqual(len(set(labels)), CASES, "golden case labels must be unique")
        for axis in _AXES:
            for key, value in axis.items():
                self.assertTrue(
                    any(f"{key}={value}" in label for label in labels),
                    f"no golden case exercises {key}={value}",
                )


if __name__ == "__main__":
    if "--regenerate" in sys.argv:
        SNAPSHOT.parent.mkdir(parents=True, exist_ok=True)
        SNAPSHOT.write_text(render(), encoding="utf-8")
        print(f"Wrote {SNAPSHOT.relative_to(ROOT)} ({CASES} cases). "
              f"Review the diff before committing it.")
    else:
        unittest.main()
