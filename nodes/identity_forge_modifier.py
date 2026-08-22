"""IdentityForgeModifier node — prepend a custom descriptor to single elements.

Sometimes you want *one* element to get a stylistic tilt — frost-rimed armour, a
storm-lit scene, a moss-grown cloak — without theming the whole image. This node
lets you prepend a free-text descriptor in front of a chosen field's (or whole
group's) randomized value. The descriptor lands right before the noun, which is
exactly how text-to-image models pick up textures and moods.

Wire its ``character_json`` output into the ``archetype_json`` input of an
:class:`~nodes.identity_forge.IdentityForge` node (or chain it after an Archetype /
Cosplayer node via the optional ``upstream`` input — presets stack, this node only
adds modifiers and never fights over field locks).

Usage — one ``key: descriptor`` per line in the ``style_modifiers`` box::

    pawwear: mud-caked           # a FIELD -> only the pawwear changes
    ear_rings: tarnished         # a FIELD -> only the ear-rings
    pelt_color: frost-rimed      # a FIELD -> only the pelt colour
    Garb: travel-stained         # a GROUP -> every garment

``key`` is either a **field name** (the same labels shown on the main node:
``pawwear``, ``pelt_color``, ``weapon``, ``ear_rings`` …) for pin-point control,
or a **group header** (``Beast``, ``Species & Anatomy``, ``Bearing``,
``Head & Features``, ``Garb``, ``Arms & Gear``, ``Adornment``, ``Manner``,
``Setting & Shot``) to tilt the whole group. Keys
are case-insensitive; a field key beats a group key when both touch the same field.
Blank lines and ``#`` comments are ignored, and unknown keys are skipped with a note.

Modifiers only **decorate values that are present** — they style an element, they do
not force an absent / ``None`` element to appear. Clearing the box (or muting the
node) disables it entirely.

The engine half (:func:`build_modifier_json`) is a pure function, testable without
ComfyUI.
"""
from __future__ import annotations

import json
from collections import OrderedDict
from typing import Any

# Dual import: package-relative inside ComfyUI, absolute when run standalone.
try:
    from ..data.fields import FIELD_DEFINITIONS
    from .identity_forge import merge_preset_documents, _GROUP_ORDER, _MODIFIERS_DOC_KEY
except ImportError:  # pragma: no cover — standalone/test context
    from data.fields import FIELD_DEFINITIONS
    from nodes.identity_forge import merge_preset_documents, _GROUP_ORDER, _MODIFIERS_DOC_KEY

try:
    from comfy_api.latest import io  # type: ignore[import-not-found]
    _COMFY_AVAILABLE: bool = True
except ImportError:  # pragma: no cover — exercised only outside ComfyUI
    _COMFY_AVAILABLE = False


#: Pre-filled, self-documenting help shown right inside the node's text box. Every
#: line is a comment or blank, so an untouched node emits nothing (passes upstream
#: through). Users delete a ``#`` to switch a line on.
_HELP_DEFAULT = (
    "# Prepend a descriptor to ONE element (or a whole group).\n"
    "# One per line ->  key: descriptor      (delete the # to use a line)\n"
    "# key = a FIELD (pawwear, pelt_color, weapon, garb_style, eye_color, ...)\n"
    "#    or a GROUP (Beast, Species & Anatomy, Bearing, Head & Features, Garb,\n"
    "#               Arms & Gear, Adornment, Manner, Setting & Shot)\n"
    "# Field names are the same labels shown on the main node.\n"
    "#\n"
    "# THE ONE RULE: the descriptor goes IN FRONT of the value, it does not\n"
    "# replace it. So keep it to a 1-3 word adjective that reads naturally there.\n"
    "#   good ->  pelt_color: frost-rimed    (becomes 'frost-rimed russet brown')\n"
    "#   bad  ->  tail: coiled like a rope  (becomes 'coiled like a rope a bushy brush')\n"
    "#\n"
    "# --- weather and wear ------------------------------------------------\n"
    "# pelt_color: frost-rimed\n"
    "# pelt_color: soot-streaked\n"
    "# pelt_condition: rain-soaked\n"
    "# Garb: travel-stained\n"
    "# Garb: smoke-blackened\n"
    "# pawwear: mud-caked\n"
    "#\n"
    "# --- a whole group at once --------------------------------------------\n"
    "# Arms & Gear: notched and battle-worn\n"
    "# Adornment: tarnished\n"
    "# Setting & Shot: storm-lit\n"
    "# Setting & Shot: snowbound\n"
    "#\n"
    "# --- the uncanny --------------------------------------------------------\n"
    "# eye_color: faintly glowing\n"
    "# markings: rune-scored\n"
    "# armour: verdigris-eaten\n"
)


def _parse_modifier_text(text: str) -> "OrderedDict[str, str]":
    """Parse the ``key: descriptor`` box into a ``{canonical_key: descriptor}`` map.

    ``key`` matches a :data:`FIELD_DEFINITIONS` field name or a group header from
    :data:`~nodes.identity_forge._GROUP_ORDER`, case-insensitively, and is stored in
    its canonical casing. Blank / ``#`` lines and lines without a ``key: value`` pair
    are skipped; unknown keys are reported and dropped so the emitted payload is clean.
    """
    field_by_lc = {name.lower(): name for name in FIELD_DEFINITIONS}
    group_by_lc = {group.lower(): group for group in _GROUP_ORDER}

    mods: "OrderedDict[str, str]" = OrderedDict()
    for raw in (text or "").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line:
            print(f"[IdentityForgeModifier] Skipping line without 'key: descriptor' -> {raw!r}")
            continue
        key, _, descriptor = line.partition(":")
        key, descriptor = key.strip(), descriptor.strip()
        if not key or not descriptor:
            continue
        canonical = field_by_lc.get(key.lower()) or group_by_lc.get(key.lower())
        if canonical is None:
            print(f"[IdentityForgeModifier] Unknown key {key!r}; use a field name or a "
                  f"group header. Skipping.")
            continue
        mods[canonical] = descriptor  # a later line for the same key wins
    return mods


def build_modifier_json(text: str = "") -> str:
    """Return a preset document carrying only a ``_modifiers`` section.

    Empty / all-comment input yields ``"{}"`` so an inactive node simply passes its
    ``upstream`` through (mirrors the other preset nodes' "None" behaviour).
    """
    mods = _parse_modifier_text(text)
    if not mods:
        return "{}"
    document: "OrderedDict[str, Any]" = OrderedDict()
    document[_MODIFIERS_DOC_KEY] = mods
    return json.dumps(document, indent=2)


if _COMFY_AVAILABLE:

    class IdentityForgeModifier(io.ComfyNode):  # type: ignore[misc, valid-type]
        """Prepend custom descriptors to individual fields / groups of IdentityForge."""

        @classmethod
        def define_schema(cls) -> "io.Schema":
            return io.Schema(
                node_id="IdentityForgeModifier",
                display_name="Redwall Forge Modifier",
                category="conditioning/character",
                description=(
                    "Give ONE element a stylistic tilt (mud-caked pawwear, a "
                    "frost-rimed pelt, travel-stained garb) without theming the whole "
                    "image. Type 'key: "
                    "descriptor' lines; the descriptor is prepended to that field's (or "
                    "group's) randomized value. Wire 'character_json' into Redwall "
                    "Forge's 'archetype_json', or chain after a Role / Canon Beast "
                    "via 'upstream'. Clear the box (or mute the node) to disable."
                ),
                inputs=[
                    io.String.Input(
                        "style_modifiers",
                        multiline=True,
                        default=_HELP_DEFAULT,
                        tooltip=(
                            "One 'key: descriptor' per line. The descriptor is prepended "
                            "to the randomized value of that element.\n"
                            "  key = a FIELD (pawwear, pelt_color, weapon, garb_style, "
                            "eye_color, tail, charm, …) to change just that item,\n"
                            "      or a GROUP (Beast, Species & Anatomy, Bearing, "
                            "Head & Features, Garb, Arms & Gear, Adornment, Manner, "
                            "Setting & Shot) to tilt the whole group.\n"
                            "Field names are exactly the labels on the main node. "
                            "Keys are case-insensitive; a field key wins over a "
                            "group key. '#' lines and blanks are ignored; unknown keys "
                            "are skipped.\n"
                            "The descriptor is PREPENDED, never substituted, so keep "
                            "it to a 1-3 word adjective that reads naturally in front "
                            "of the value: 'pelt_color: frost-rimed' becomes "
                            "'frost-rimed russet brown', but 'tail: coiled like a rope' "
                            "becomes 'coiled like a rope a bushy brush'.\n"
                            "Example:  pawwear: mud-caked\n"
                            "The text box ships with a curated set of ideas, all "
                            "commented out — delete a '#' to switch one on.\n"
                            "Modifiers only decorate elements that are present — they do "
                            "not force an absent item to appear."
                        ),
                    ),
                    io.String.Input(
                        "upstream",
                        default="",
                        optional=True,
                        force_input=True,
                        tooltip="Optional: connect an Archetype / Cosplayer (or another "
                                "Modifier) character_json here to stack presets. This "
                                "node only adds modifiers, so it never overrides their "
                                "field locks.",
                    ),
                ],
                outputs=[io.String.Output(display_name="character_json")],
            )

        @classmethod
        def execute(cls, **kwargs: Any) -> "io.NodeOutput":
            own = build_modifier_json(kwargs.get("style_modifiers", ""))
            character_json = merge_preset_documents(kwargs.get("upstream", ""), own)
            return io.NodeOutput(character_json)
