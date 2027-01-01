"""IdentityForgeTurnaround node — one resolved beast, every camera view at once.

A reference-set builder for image models that accept several views of the same
character (front, three-quarters, profile, back). It takes a **resolved**
character — the ``prompt_json`` output of
:class:`~nodes.identity_forge.IdentityForge` — and emits the whole set of views
as a **list**, so a single queue renders each view as its own full-size image.

Wiring::

    Cosplayer/Archetype -> Redwall Forge -(prompt_json)-> Turnaround
                                                             |
                                             (prompt x N) ---+--> CLIPTextEncode -> ...

Ported from upstream comfyui-identity-forge (0.99.0, commits 3d71e6f and
b7e766e) and re-pointed at the Redwall fields.

**How it differs from the main node's ``render_layout`` sheet.** The sheet asks
the model for five panels on one wide canvas: one image, cheap, and dependent on
the model obeying a layout clause. This node gives N separate images, each with
the scene still in play. They complement each other; neither replaces the other.

**Ownership.** Redwall Forge owns the beast and the scene; this node owns only
the camera, which is why it re-exposes none of the main node's widgets.

Why a list output rather than an index widget: the upstream nodes run once per
queue, so all N views come from the same resolution, and ``is_output_list``
makes ComfyUI run everything downstream once per element while single-valued
inputs (negative prompt, model, latent) broadcast across them.

Why the resolved document is enough: ``prompt_json`` is what Vault Save writes
and Vault Load feeds back, with every field concrete and the species payload
recorded (see ``tests/test_recall.py``). Replaying it with only ``shot_type``
(and optionally ``pose``) overridden reproduces the beast exactly.

No RNG and no auto-advancing widget, so no ``fingerprint_inputs``: this node is
a pure function of its inputs. Text-only, zero new dependencies.
"""
from __future__ import annotations

import json
from typing import Any
import zlib

try:
    from comfy_api.latest import io  # type: ignore[import-not-found]
    _COMFY_AVAILABLE: bool = True
except ImportError:  # pragma: no cover — exercised only outside ComfyUI
    _COMFY_AVAILABLE = False

try:
    from .identity_forge import FIELD_DEFINITIONS
except ImportError:  # pragma: no cover — standalone/test context
    from nodes.identity_forge import FIELD_DEFINITIONS


def _forge_class() -> type:
    """The IdentityForge class, resolved lazily: it only exists inside ComfyUI."""
    try:
        from .identity_forge import IdentityForge
    except ImportError:  # pragma: no cover — standalone/test context
        from nodes.identity_forge import IdentityForge
    return IdentityForge


#: The six rotations, as exact ``shot_type`` pool values. Each describes the
#: subject's orientation to the camera and nothing else; the distance half comes
#: from :data:`_FRAMINGS`.
_FRONT = "straight-on eye level"
_THREE_QUARTER_LEFT = "three-quarter angle facing left"
_THREE_QUARTER_RIGHT = "three-quarter angle facing right"
_PROFILE = "side profile"
_REAR_THREE_QUARTER = "from slightly behind and to the side"
_BACK = "view from directly behind"

#: Rotation -> the short, filename-safe name it is labelled with.
_ROTATION_LABELS: "dict[str, str]" = {
    _FRONT: "front",
    _THREE_QUARTER_LEFT: "three-quarter-left",
    _THREE_QUARTER_RIGHT: "three-quarter-right",
    _PROFILE: "profile",
    _REAR_THREE_QUARTER: "rear-three-quarter",
    _BACK: "back",
}

#: The selectable sets, each a sensible rotation in its own right rather than a
#: truncation of the six.
_VIEW_SETS: "dict[str, tuple[str, ...]]" = {
    "Turnaround (6)": (_FRONT, _THREE_QUARTER_LEFT, _THREE_QUARTER_RIGHT,
                       _PROFILE, _REAR_THREE_QUARTER, _BACK),
    "Turnaround (4)": (_FRONT, _THREE_QUARTER_LEFT, _PROFILE, _BACK),
    "Front + back (2)": (_FRONT, _BACK),
    "Front + profile (2)": (_FRONT, _PROFILE),
}
_DEFAULT_VIEWS = "Turnaround (6)"

#: Framing label -> the distance clause prepended to the rotation. Every phrase
#: is an exact ``shot_type`` pool value (``TurnaroundVocabularyTests`` pins it).
_FRAMINGS: "dict[str, str]" = {
    "Full body": "full body shot",
    "Waist up": "medium shot from the waist up",
    "Chest up": "medium close-up from the chest up",
    "Head and shoulders": "close-up portrait",
    "Unspecified": "",
}
_DEFAULT_FRAMING = "Full body"

#: Keep whatever pose the beast resolved to, instead of pinning one.
_KEEP_POSE = "Keep the character's pose"

#: Standing, symmetric stances only — exact ``pose`` pool values. A reference set
#: must differ only in camera, and an asymmetric pose (one paw on a hip, the head
#: turned aside) reads as a different body from each side.
_NEUTRAL_POSES: "tuple[str, ...]" = (
    "standing squarely, paws at the sides",
    "standing at ease",
)

#: Steering the engine reads from kwargs rather than from the document, mapped
#: to the widget default used when ``_meta`` does not record it. The main node
#: deliberately ignores these on its ``archetype_json`` path, because there they
#: would override a live widget. This node is replaying a finished run and has no
#: such widgets, so it must restore them or the replay is not the same beast.
#: ``render_layout`` is absent on purpose: each view here is a single image, so
#: a character saved from a sheet run replays under the "Single image" default.
_REPLAYED_STEERING: "dict[str, str]" = {
    "wardrobe": "Match gender",
    "pelt_color_scope": "Natural only",
    # Recorded only for a non-default era. Without it a sheet that releases a
    # field would redraw it from the Redwall pools for a 1930s beast.
    "era": "Redwall",
}

#: Rotations where the camera is behind the head, so the face is out of frame.
#: Only the straight-back view: "from slightly behind and to the side" still
#: shows a cheek and jaw.
_FACE_OUT_OF_FRAME: "frozenset[str]" = frozenset({_BACK})

#: Fields that describe only the face, omitted from a view behind the subject.
#: Derived from the "Head & Features" group so a field added there later is
#: covered; ``head_shape`` stays because a head's outline reads from behind, and
#: ``expression`` is added because it is filed under Manner.
#:
#: An omission, never a denial: nothing here writes "the face is not visible",
#: since naming a feature to negate it is what makes a t2i model draw it. The
#: mask, ears, pelt and costume all read from behind and are untouched.
#:
#: Known limit: a bird or reptile keeps its head and eyes in the species' own
#: anatomy slots rather than in these fields, so its back view still mentions
#: them. The slots are one authored sentence and cannot be split per view.
_FACE_ONLY_FIELDS: "frozenset[str]" = frozenset(
    name for name, field in FIELD_DEFINITIONS.items()
    if field.get("group") == "Head & Features" and name != "head_shape"
) | {"expression"}

#: Seed for the replay. Its value cannot change the beast, because the resolved
#: document locks every field. It is constant so that all N views share one
#: prose plan (sentence order is seed-chosen) and read as the same description.
_REPLAY_SEED = 0


def compose_shot(framing_name: str, rotation: str) -> str:
    """The ``shot_type`` value for one view: distance clause, then rotation.

    ``shot_type`` mixes distance and orientation in one field, so a turnaround
    composes the two. Free text is safe here because the field's two gender
    pools are identical, which makes the engine's gender gate pass any value.
    """
    distance = _FRAMINGS.get(framing_name, "")
    return f"{distance}, {rotation}" if distance else rotation


def replay_steering(character_json: str) -> "dict[str, str]":
    """Recover the steering controls a resolved document records in ``_meta``.

    Falls back to the widget defaults for anything missing or malformed, so a
    hand-written or truncated document degrades to an ordinary run.
    """
    try:
        document = json.loads(character_json or "{}")
    except (ValueError, TypeError):
        document = None
    meta = document.get("_meta") if isinstance(document, dict) else None
    if not isinstance(meta, dict):
        return dict(_REPLAYED_STEERING)
    return {
        name: meta[name] if isinstance(meta.get(name), str) else default
        for name, default in _REPLAYED_STEERING.items()
    }


def replay_base(character_json: str) -> "dict[str, Any]":
    """Main-node kwargs that replay ``character_json`` unchanged.

    Every input sits on the main node's own schema default: each field on
    "Random", so the document's values pass straight through, and each control
    on the value that means "defer" (gender "Any", size_scale "Auto"). Reading
    the defaults rather than writing "Random" everywhere matters: "Random" is
    not "Any" to gender, and would re-roll the beast's sex between views.
    """
    base: "dict[str, Any]" = {
        spec.id: getattr(spec, "default", None)
        for spec in _forge_class().define_schema().inputs
    }
    base["seed"] = _REPLAY_SEED
    base["archetype_json"] = character_json or ""
    base.update(replay_steering(character_json))
    return base


def character_seed(character_json: str) -> int:
    """A replay seed for sheets that RELEASE fields (scene, outfit, age).

    The fixed :data:`_REPLAY_SEED` suits a replay that redraws nothing, but a
    released field redrawn from it lands on the same value for every beast.
    Hashing the document makes the redraw differ between beasts and repeat for
    the same one. It is one seed per beast, not per view, so every view of a
    sheet shares one prose plan.
    """
    return zlib.crc32((character_json or "").encode("utf-8"))


def parse_document(character_json: str) -> "dict[str, Any]":
    """The resolved document as a dict, or ``{}`` for anything malformed."""
    try:
        document = json.loads(character_json or "{}")
    except (ValueError, TypeError):
        return {}
    return document if isinstance(document, dict) else {}


def document_fields(document: "dict[str, Any]") -> "dict[str, str]":
    """Every concrete field value in the document, flattened out of its groups."""
    return {
        name: value
        for key, group in document.items() if key != "_meta" and isinstance(group, dict)
        for name, value in group.items()
        if name in FIELD_DEFINITIONS and isinstance(value, str)
    }


def release_fields(document: "dict[str, Any]", names: "set[str] | frozenset[str]") -> None:
    """Unlock ``names`` in place, so a replay draws them again under the rules.

    A field is locked twice over in a resolved document: by its value in a
    group and, when it was deliberately absent, by ``_meta.omitted``. Both go.
    """
    for key, group in document.items():
        if key != "_meta" and isinstance(group, dict):
            for name in names:
                group.pop(name, None)
    meta = document.get("_meta")
    if isinstance(meta, dict) and isinstance(meta.get("omitted"), list):
        meta["omitted"] = [n for n in meta["omitted"] if n not in names]


def render(view: "dict[str, Any]") -> str:
    """Run the main node on ``view`` kwargs and return the prose."""
    return str(_unwrap(_forge_class().execute(**view))[0])


def resolve_turnaround(
    character_json: str,
    views_name: str = _DEFAULT_VIEWS,
    framing_name: str = _DEFAULT_FRAMING,
    pose_name: str = _NEUTRAL_POSES[0],
) -> "tuple[list[str], list[str]]":
    """Render one resolved beast from every view in the chosen set.

    Returns ``(prompts, labels)``, the same length and in rotation order. A pure
    function with no ComfyUI types, so it is testable without a frontend.
    """
    rotations = _VIEW_SETS.get(views_name, _VIEW_SETS[_DEFAULT_VIEWS])
    base = replay_base(character_json)
    if pose_name != _KEEP_POSE:
        base["pose"] = pose_name

    prompts: "list[str]" = []
    labels: "list[str]" = []
    for position, rotation in enumerate(rotations, start=1):
        view = dict(base)
        view["shot_type"] = compose_shot(framing_name, rotation)
        if rotation in _FACE_OUT_OF_FRAME:
            # "None" is the engine's explicit-omit token and beats the wired
            # character's own value, so it works on a canon beast too.
            view.update(dict.fromkeys(_FACE_ONLY_FIELDS, "None"))
        prompts.append(render(view))
        # Numbered so a reference set sorts in rotation order when the label is
        # wired into Save Image's filename_prefix.
        labels.append(f"{position}-{_ROTATION_LABELS[rotation]}")
    return prompts, labels


def _unwrap(output: Any) -> tuple:
    """Get the positional results out of a ``NodeOutput`` (stub or real)."""
    for attribute in ("args", "result"):
        values = getattr(output, attribute, None)
        if isinstance(values, (tuple, list)):
            return tuple(values)
    if isinstance(output, (tuple, list)):
        return tuple(output)
    raise TypeError(f"Cannot read node output of type {type(output).__name__}")


if _COMFY_AVAILABLE:

    class IdentityForgeTurnaround(io.ComfyNode):  # type: ignore[misc, valid-type]
        """Emit every camera view of one resolved beast, as a list."""

        @classmethod
        def define_schema(cls) -> "io.Schema":
            return io.Schema(
                node_id="IdentityForgeTurnaround",
                display_name="Redwall Forge Turnaround",
                category="conditioning/character",
                description=(
                    "One beast, every camera angle, from a single queue: a "
                    "reference set for models that accept several views of the "
                    "same character. Wire Redwall Forge's 'prompt_json' in; the "
                    "'prompt' output is a LIST, so everything downstream runs "
                    "once per view and each view is its own full-size image. Set "
                    "the beast and the scene on Redwall Forge itself — this node "
                    "only moves the camera. (For all views on ONE image, use "
                    "Redwall Forge's 'render_layout' sheet instead.)"
                ),
                inputs=[
                    io.String.Input(
                        "character_json",
                        default="",
                        force_input=True,
                        tooltip="The beast to turn around: connect Redwall "
                                "Forge's 'prompt_json' output here. It is fully "
                                "resolved, so every view reproduces it exactly — "
                                "nothing is re-rolled between angles.",
                    ),
                    io.Combo.Input(
                        "views",
                        options=list(_VIEW_SETS),
                        default=_DEFAULT_VIEWS,
                        tooltip="Which set of angles to emit, and so how many "
                                "images one queue produces. Turnaround (6) = "
                                "front, both three-quarters, profile, rear "
                                "three-quarter and back; Turnaround (4) = front, "
                                "three-quarter, profile, back.\n"
                                "The straight-back view leaves out the face "
                                "(muzzle, eyes, whiskers, expression) so the "
                                "model draws a back instead of turning the head; "
                                "ears, pelt, garb and any mask are kept.",
                    ),
                    io.Combo.Input(
                        "framing",
                        options=list(_FRAMINGS),
                        default=_DEFAULT_FRAMING,
                        tooltip="How much of the beast each view frames. It "
                                "replaces whatever framing the beast resolved "
                                "to. 'Unspecified' states the angle only and "
                                "lets the model choose the distance.",
                    ),
                    io.Combo.Input(
                        "pose",
                        options=list(_NEUTRAL_POSES) + [_KEEP_POSE],
                        default=_NEUTRAL_POSES[0],
                        tooltip="Pins a standing, symmetric stance so the only "
                                "thing changing between views is the camera. "
                                "Choose 'Keep the character's pose' for a looser "
                                "character sheet.",
                    ),
                ],
                outputs=[
                    io.String.Output(
                        display_name="prompt",
                        is_output_list=True,
                        tooltip="One prompt per view, as a list. Wire into "
                                "CLIPTextEncode: the graph below then runs once "
                                "per angle from a single queue.",
                    ),
                    io.String.Output(
                        display_name="view_label",
                        is_output_list=True,
                        tooltip="Matching list of short, sortable names "
                                "('1-front', '2-three-quarter-left', …). Wire "
                                "into Save Image's filename_prefix to keep the "
                                "set in rotation order on disk.",
                    ),
                ],
            )

        @classmethod
        def execute(cls, **kwargs: Any) -> "io.NodeOutput":
            prompts, labels = resolve_turnaround(
                kwargs.get("character_json", ""),
                kwargs.get("views", _DEFAULT_VIEWS),
                kwargs.get("framing", _DEFAULT_FRAMING),
                kwargs.get("pose", _NEUTRAL_POSES[0]),
            )
            return io.NodeOutput(prompts, labels)
