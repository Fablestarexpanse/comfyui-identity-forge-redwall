"""Shared helpers for the test suites.

Not a test module -- ``unittest discover`` imports it, finds no TestCase and
moves on. Lives here rather than duplicated across ``test_machinery.py`` and
``test_redwall.py`` because ``_flat_document`` is needed by both.
"""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from data.fields import FIELD_DEFINITIONS
from nodes.identity_forge import (
    resolve_locked_fields, _parse_archetype_json, _CONTROL_FIELDS, _SET_ALL_OFF,
    _COSPLAY_LABEL_KEY, _COVERS_FACE_KEY, _COVERS_BODY_KEY, _COVERS_HAIR_KEY,
)


def _node_locked(doc, **widgets):
    """Reproduce IdentityForge.execute's locked-field build from a preset doc.

    Mirrors the node path -- ``archetype_locked`` keeps every wired value except
    "Random" (so an explicit "None" omit survives), then ``resolve_locked_fields``
    overlays the widgets -- so tests exercise the same flow as the live node, not
    the shortcut of passing the flat dict straight to ``generate_character``.
    Returns ``(locked, label, covers_face, covers_hair)``.
    """
    flat = _parse_archetype_json(doc)
    label = flat.pop(_COSPLAY_LABEL_KEY, None)
    covers_face = bool(flat.pop(_COVERS_FACE_KEY, None))
    covers_hair = bool(flat.pop(_COVERS_HAIR_KEY, None))
    flat.pop(_COVERS_BODY_KEY, None)
    archetype_locked = {
        k: v for k, v in flat.items()
        if k in FIELD_DEFINITIONS and k not in _CONTROL_FIELDS and v != "Random"
    }
    kwargs = {n: "Random" for n in FIELD_DEFINITIONS}
    kwargs.update(widgets)
    locked = resolve_locked_fields(kwargs, archetype_locked, _SET_ALL_OFF)
    return locked, label, covers_face, covers_hair

def _flat_document(js):
    """Every field of a resolved document, flattened out of its groups."""
    return {k: v for group, fields in json.loads(js).items()
            if group != "_meta" and isinstance(fields, dict)
            for k, v in fields.items()}
