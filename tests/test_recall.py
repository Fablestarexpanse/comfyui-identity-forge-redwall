"""A saved character must recall as the same prose.

The vault stores ``prompt_json`` and replays it through ``archetype_json``. These
tests go through ``IdentityForge.execute`` itself rather than passing field locks
to ``generate_character``: the species payload, which the lock-only round trip in
``test_machinery`` never carries, is where recall used to break.
"""
from __future__ import annotations

import contextlib
import io
import unittest

from data.cosplayers import COSPLAYERS
from data.creatures import CREATURES
from nodes.identity_forge import IdentityForge
from nodes.identity_forge_cosplayer import build_cosplayer_json
from nodes.identity_forge_creature import build_creature_json


def _run(seed: int, archetype_json: str = "") -> tuple[str, str]:
    with contextlib.redirect_stdout(io.StringIO()):
        out = IdentityForge.execute(seed=seed, archetype_json=archetype_json)
    return tuple(getattr(out, "result", None) or out.args)[:2]


def _sentences(prose: str) -> list[str]:
    return sorted(part.strip() for part in prose.split(". ") if part.strip())


class RecallTests(unittest.TestCase):
    def assert_recalls(self, seed: int, preset: str = "", label: str = "") -> None:
        prose, saved = _run(seed, preset)
        again, _ = _run(seed + 1000, saved)
        # Sentence ORDER is seed-chosen (_PROSE_PLANS), so a recall at another
        # seed may reorder; what it must not do is add, drop or change one.
        self.assertEqual(_sentences(prose), _sentences(again),
                         f"{label or 'plain'} seed {seed}")

    def test_a_plain_character_recalls_as_the_same_prose(self) -> None:
        for seed in range(40):
            self.assert_recalls(seed)

    def test_a_canon_beast_recalls_as_the_same_prose(self) -> None:
        for n, name in enumerate(list(COSPLAYERS)[:30]):
            self.assert_recalls(n, build_cosplayer_json(name, 0, "Full character"), name)

    def test_a_creature_character_recalls_as_the_same_prose(self) -> None:
        for n, name in enumerate(list(CREATURES)[:40]):
            self.assert_recalls(n, build_creature_json(name, n), name)


if __name__ == "__main__":
    unittest.main()
