"""Sheet nodes — one resolved beast, varied along one axis, as a list of prompts.

Four nodes, each the Turnaround node's idea applied to a different axis:

* **Expression Sheet** — the same beast with several expressions.
* **Scene Sheet** — the same beast in several places.
* **Outfit Sheet** — the same beast in several garb styles.
* **Age Progression** — the same beast at several life stages.

All take the main node's ``prompt_json`` and emit ``prompt`` and ``view_label``
lists, so one queue renders one image per view. The idea and the node ids come
from upstream comfyui-identity-forge (Expression Sheet 1.10.0, Outfit Sheet and
Age Progression 2.3.0, Scene Sheet 2.6.0). The content is written for Redwall:
upstream's sheets pin human outfits, numeric ages and modern places.

**Pin, release, refuse.** Each view *pins* the axis field (a location, a garb
style, a life stage). Fields that only make sense alongside the old value are
*released*, so the engine draws them again under its own rules: a new place
gets lighting that place allows, a new garb style gets a garment of that
style. A pin the beast cannot carry — a garb style its allegiance bans, a life
stage its office forbids — is *refused* rather than forced, because forcing it
would make the solver quietly change something else about the beast. Refusal
is decided with :func:`data.constraints.lock_clash`, the same rules the solver
enforces.

Released fields are drawn from one seed per beast
(:func:`~nodes.identity_forge_turnaround.character_seed`), so a sheet repeats
for the same beast and differs between beasts. One seed per beast, not per
view, also keeps every view on the same prose plan (sentence order is
seed-chosen). The Scene Sheet is the exception: it picks each place's lighting
itself, from that place's allowed pool, so that eight places are not lit eight
times by whichever light the one seed lands on.
"""
from __future__ import annotations

import copy
import json
import logging
import random
import re
from typing import Any

try:
    from comfy_api.latest import io  # type: ignore[import-not-found]
    _COMFY_AVAILABLE: bool = True
except ImportError:  # pragma: no cover — exercised only outside ComfyUI
    _COMFY_AVAILABLE = False

try:
    from ..data.constraints import lock_clash
    from ..data.fields import (
        ERA_DEFAULT, ERA_ONLY_VALUES, ERA_POOLS, FIELD_DEFINITIONS, FIELD_FAMILIES,
    )
    from .identity_forge import era_filter
    from .identity_forge_turnaround import (
        _FRAMINGS, character_seed, document_fields, parse_document,
        release_fields, render, replay_base,
    )
except ImportError:  # pragma: no cover — standalone/test context
    from data.constraints import lock_clash
    from data.fields import (
        ERA_DEFAULT, ERA_ONLY_VALUES, ERA_POOLS, FIELD_DEFINITIONS, FIELD_FAMILIES,
    )
    from nodes.identity_forge import era_filter
    from nodes.identity_forge_turnaround import (
        _FRAMINGS, character_seed, document_fields, parse_document,
        release_fields, render, replay_base,
    )

_LOG = logging.getLogger(__name__)

#: Leave the beast's own framing alone.
_KEEP_FRAMING = "Keep the character's framing"


def _options(field: str, era: str = ERA_DEFAULT) -> "list[str]":
    """A field's pool for ``era``, both sexes, in pool order."""
    definition = FIELD_DEFINITIONS[field]
    values = list(dict.fromkeys(definition["female_options"] + definition["male_options"]))
    return era_filter(field, values, era)


def _era_of(document: "dict[str, Any]") -> str:
    """The era a resolved document was rolled in."""
    meta = document.get("_meta")
    era = meta.get("era") if isinstance(meta, dict) else None
    return era if era in ERA_POOLS else ERA_DEFAULT


def _era_of_place(location: str, fallback: str) -> str:
    """The era that owns ``location``, so a place is lit by its own period."""
    if location not in ERA_ONLY_VALUES.get("location", ()):
        return fallback if location in _options("location", fallback) else ERA_DEFAULT
    return next(era for era, pools in ERA_POOLS.items() if location in pools["location"])


def _slug(text: str) -> str:
    """A short, filename-safe label from a pool value."""
    words = re.findall(r"[a-z0-9]+", text.lower().replace("'", ""))
    words = [w for w in words if w not in {"the", "a", "an", "of", "in", "at", "with"}]
    return "-".join(words[:4]) or "view"


def _spread(values: "list[str]", count: int) -> "list[str]":
    """``count`` values taken evenly across ``values``, in order."""
    if len(values) <= count:
        return list(values)
    step = len(values) / count
    return [values[int(i * step)] for i in range(count)]


def _replay(document: "dict[str, Any]", pins: "dict[str, str]", seed: "int | None") -> str:
    """Render ``document`` with ``pins`` overriding its fields."""
    view = replay_base(json.dumps(document))
    if seed is not None:
        view["seed"] = seed
    view.update(pins)
    return render(view)


def _framing_pin(framing_name: str) -> "dict[str, str]":
    distance = _FRAMINGS.get(framing_name, "")
    return {"shot_type": distance} if distance else {}


# --------------------------------------------------------------------------
# Expression Sheet
# --------------------------------------------------------------------------

#: View name -> (expression, mood). Both are exact pool values, and the mood is
#: chosen to agree with the face so the scene does not argue with it.
_EXPRESSION_VIEWS: "dict[str, tuple[str, str]]" = {
    "neutral": ("neutral", "tranquil"),
    "smiling": ("a warm smile", "cheerful"),
    "laughing": ("laughing", "joyful"),
    "stern": ("stern", "commanding"),
    "startled": ("startled", "tense"),
    "mournful": ("mournful", "sorrowful"),
    "fierce": ("fierce", "fierce"),
    "sly": ("sly", "enigmatic"),
    "weary": ("weary", "somber"),
    "curious": ("curious", "lighthearted"),
}

_EXPRESSION_SHEETS: "dict[str, tuple[str, ...]]" = {
    "Basic (6)": ("neutral", "smiling", "laughing", "stern", "startled", "mournful"),
    "Full (10)": tuple(_EXPRESSION_VIEWS),
    "Light and dark (4)": ("smiling", "laughing", "fierce", "sly"),
}
_DEFAULT_EXPRESSION_SHEET = "Basic (6)"
_DEFAULT_EXPRESSION_FRAMING = "Chest up"


def resolve_expression_sheet(
    character_json: str,
    sheet_name: str = _DEFAULT_EXPRESSION_SHEET,
    framing_name: str = _DEFAULT_EXPRESSION_FRAMING,
) -> "tuple[list[str], list[str]]":
    """One beast, several expressions. Only expression, mood and framing move."""
    document = parse_document(character_json)
    pins = _framing_pin(framing_name)
    meta = document.get("_meta")
    if isinstance(meta, dict) and meta.get("covers_face"):
        _LOG.warning("[IdentityForgeExpressionSheet] This beast's face is covered, "
                     "so it has no visible expression; emitting one view.")
        return [_replay(document, pins, None)], ["1-masked"]
    prompts: "list[str]" = []
    labels: "list[str]" = []
    names = _EXPRESSION_SHEETS.get(sheet_name, _EXPRESSION_SHEETS[_DEFAULT_EXPRESSION_SHEET])
    for position, name in enumerate(names, start=1):
        expression, mood = _EXPRESSION_VIEWS[name]
        prompts.append(_replay(document, {**pins, "expression": expression, "mood": mood},
                               None))
        labels.append(f"{position}-{name}")
    return prompts, labels


# --------------------------------------------------------------------------
# Scene Sheet
# --------------------------------------------------------------------------

#: Chosen afresh for each place, in this order. Lighting and season are
#: constrained by location; composition is included so six scenes are not six
#: copies of one crop.
_SCENE_RELEASED: "tuple[str, ...]" = ("season", "lighting", "composition")

#: Words in a lighting value that tie it to one season. No constraint rule
#: links lighting to season, so the sheet keeps "snow-reflected daylight" and
#: "hazy overcast winter light" out of a summer scene itself.
_SEASON_WORDS: "dict[str, str]" = {
    "spring": "spring", "summer": "summer", "autumn": "autumn",
    "winter": "winter", "snow": "winter",
}


def _suits_season(value: str, season: "str | None") -> bool:
    return all(owner == season for word, owner in _SEASON_WORDS.items() if word in value)

_LOCATION_FAMILIES: "dict[str, list[str]]" = {
    name: list(family["variants"])
    for name, family in FIELD_FAMILIES.get("location", {}).items()
}
_TOUR = "Tour of Mossflower country"

#: Sheet name -> locations. Built from the location families, so a place added
#: to the data joins its family's sheet without anyone editing this file.
_REDWALL_PLACES = set(_options("location"))
_TOUR_STOPS = [v[0] for v in _LOCATION_FAMILIES.values() if v[0] in _REDWALL_PLACES]
_SCENE_SHEETS: "dict[str, list[str]]" = {
    # The tour stays in Mossflower: an era's families get sheets of their own.
    f"{_TOUR} ({len(_TOUR_STOPS)})": _TOUR_STOPS,
    **{f"{name} (6)": _spread(variants, 6) for name, variants in _LOCATION_FAMILIES.items()},
}
_DEFAULT_SCENE_SHEET = next(iter(_SCENE_SHEETS))


def resolve_scene_sheet(
    character_json: str,
    sheet_name: str = _DEFAULT_SCENE_SHEET,
    framing_name: str = _KEEP_FRAMING,
) -> "tuple[list[str], list[str]]":
    """One beast in several places, each lit as that place allows."""
    document = parse_document(character_json)
    release_fields(document, frozenset(_SCENE_RELEASED))
    context = document_fields(document)
    context.pop("location", None)
    seed = character_seed(character_json)
    framing = _framing_pin(framing_name)
    prompts: "list[str]" = []
    labels: "list[str]" = []
    for location in _SCENE_SHEETS.get(sheet_name, _SCENE_SHEETS[_DEFAULT_SCENE_SHEET]):
        if lock_clash("location", location, context):
            _LOG.warning("[IdentityForgeSceneSheet] Skipping %r: this beast cannot "
                         "be placed there.", location)
            continue
        # Each released field is picked here, from the values this place and
        # everything already picked allow, with a draw of its own per place.
        era = _era_of_place(location, _era_of(document))
        pins = {**framing, "location": location, "era": era}
        rng = random.Random(f"{seed}|{location}")
        for name in _SCENE_RELEASED:
            allowed = [value for value in _options(name, era)
                       if not lock_clash(name, value, {**context, **pins})
                       and (name != "lighting" or _suits_season(value, pins.get("season")))]
            if allowed:
                pins[name] = rng.choice(allowed)
        prompts.append(_replay(document, pins, None))
        labels.append(f"{len(prompts)}-{_slug(location)}")
    return prompts, labels


# --------------------------------------------------------------------------
# Outfit Sheet
# --------------------------------------------------------------------------

#: The Garb group apart from the style: the garment and what is worn with it.
#: The garment (``outfit_description``) is always redrawn for a new style; the
#: rest keep the beast's own values unless the new style rules them out, so a
#: beast keeps its cloak and colours across the sheet where it can.
_GARB_FIELDS: "frozenset[str]" = frozenset(
    name for name, field in FIELD_DEFINITIONS.items()
    if field.get("group") == "Garb" and name != "garb_style"
)

_OUTFIT_SHEETS: "dict[str, int]" = {"Wardrobe (4)": 4, "Wardrobe (6)": 6, "Wardrobe (12)": 12}
_DEFAULT_OUTFIT_SHEET = "Wardrobe (6)"


def wearable_styles(document: "dict[str, Any]") -> "list[str]":
    """Garb styles this beast can wear, its own first.

    A style is refused when it clashes with anything the sheet keeps: its
    allegiance (no vermin in an Abbey habit), its armour, its adornments.
    """
    fields = document_fields(document)
    own = fields.get("garb_style")
    context = {name: value for name, value in fields.items()
               if name != "garb_style" and name not in _GARB_FIELDS}
    allowed = [style for style in _options("garb_style", _era_of(document))
               if not lock_clash("garb_style", style, context)]
    if own in allowed:
        allowed.remove(own)
        return [own] + allowed
    return allowed


def resolve_outfit_sheet(
    character_json: str,
    sheet_name: str = _DEFAULT_OUTFIT_SHEET,
    framing_name: str = "Full body",
) -> "tuple[list[str], list[str]]":
    """One beast in several garb styles its allegiance and kit allow."""
    document = parse_document(character_json)
    styles = wearable_styles(document)
    count = _OUTFIT_SHEETS.get(sheet_name, _OUTFIT_SHEETS[_DEFAULT_OUTFIT_SHEET])
    # Its own style leads, when it has one; the rest are spread across the
    # pool so the sheet is not the first few entries of one faction.
    own = document_fields(document).get("garb_style")
    if styles and styles[0] == own:
        chosen = styles[:1] + _spread(styles[1:], count - 1)
    else:
        chosen = _spread(styles, count)
    fields = document_fields(document)
    seed = character_seed(character_json)
    pins = _framing_pin(framing_name)
    prompts: "list[str]" = []
    for style in chosen:
        if style == own:
            # Its own outfit, exactly as resolved.
            prompts.append(_replay(document, pins, None))
            continue
        view = copy.deepcopy(document)
        release_fields(view, {"outfit_description"} | {
            name for name in _GARB_FIELDS
            if name in fields and lock_clash("garb_style", style, {name: fields[name]})})
        prompts.append(_replay(view, {**pins, "garb_style": style}, seed))
    labels = [f"{n}-{_slug(style)}" for n, style in enumerate(chosen, start=1)]
    return prompts, labels


# --------------------------------------------------------------------------
# Age Progression
# --------------------------------------------------------------------------

_LIFE_STAGES: "list[str]" = _options("life_stage")

_AGE_SHEETS: "dict[str, tuple[str, ...]]" = {
    f"Whole life ({len(_LIFE_STAGES)})": tuple(_LIFE_STAGES),
    "Grown (3)": tuple(s for s in _LIFE_STAGES if s in ("young", "full-grown", "elder")),
}
_DEFAULT_AGE_SHEET = next(iter(_AGE_SHEETS))

#: What makes this beast THIS beast. A life stage that clashes with one of
#: these is refused; a clash with anything else is released and redrawn.
_AGE_IDENTITY: "frozenset[str]" = frozenset({
    "species", "role", "allegiance", "homeland", "pelt_color", "pelt_pattern",
    "eye_color", "eye_shape", "head_shape",
})


def resolve_age_progression(
    character_json: str,
    sheet_name: str = _DEFAULT_AGE_SHEET,
    framing_name: str = _KEEP_FRAMING,
) -> "tuple[list[str], list[str]]":
    """One beast at several life stages.

    ``age_seasons`` is always redrawn for the stage. Beyond that only the
    fields the stage rules out are redrawn (a Dibbun carries no weapon and has
    no battle scars; an elder is not sleek), so everything the stage permits
    stays exactly as resolved.
    """
    source = parse_document(character_json)
    fields = document_fields(source)
    fields.pop("life_stage", None)
    seed = character_seed(character_json)
    pins = _framing_pin(framing_name)
    prompts: "list[str]" = []
    labels: "list[str]" = []
    for stage in _AGE_SHEETS.get(sheet_name, _AGE_SHEETS[_DEFAULT_AGE_SHEET]):
        clashing = {name for name, value in fields.items()
                    if lock_clash("life_stage", stage, {name: value})}
        refused = sorted(clashing & _AGE_IDENTITY)
        if refused:
            _LOG.warning("[IdentityForgeAgeProgression] Skipping %r: it conflicts "
                         "with this beast's %s.", stage, ", ".join(refused))
            continue
        document = copy.deepcopy(source)
        release_fields(document, clashing | {"age_seasons"})
        prompts.append(_replay(document, {**pins, "life_stage": stage}, seed))
        labels.append(f"{len(prompts)}-{_slug(stage)}")
    return prompts, labels


# --------------------------------------------------------------------------
# Nodes
# --------------------------------------------------------------------------

if _COMFY_AVAILABLE:

    def _character_input(what: str) -> "Any":
        return io.String.Input(
            "character_json",
            default="",
            force_input=True,
            tooltip="Connect Redwall Forge's 'prompt_json' output. It is a fully "
                    f"resolved beast, so only {what} changes between views.",
        )

    def _framing_input(default: str) -> "Any":
        return io.Combo.Input(
            "framing",
            options=[_KEEP_FRAMING] + [name for name in _FRAMINGS if _FRAMINGS[name]],
            default=default,
            tooltip="How much of the beast each view frames. 'Keep the "
                    "character's framing' leaves the shot as it was resolved.",
        )

    def _list_outputs(label_example: str) -> "list[Any]":
        return [
            io.String.Output(
                display_name="prompt",
                is_output_list=True,
                tooltip="One prompt per view, as a list. Wire into CLIPTextEncode: "
                        "the graph below runs once per view from a single queue.",
            ),
            io.String.Output(
                display_name="view_label",
                is_output_list=True,
                tooltip=f"Matching list of short, sortable names ({label_example}). "
                        "Wire into Save Image's filename_prefix.",
            ),
        ]

    class IdentityForgeExpressionSheet(io.ComfyNode):  # type: ignore[misc, valid-type]
        """One resolved beast with several expressions, as a list."""

        @classmethod
        def define_schema(cls) -> "io.Schema":
            return io.Schema(
                node_id="IdentityForgeExpressionSheet",
                display_name="Redwall Forge Expression Sheet",
                category="conditioning/character",
                description=(
                    "One beast, several expressions, from a single queue. Wire "
                    "Redwall Forge's 'prompt_json' in; the 'prompt' output is a "
                    "LIST, so everything downstream runs once per expression. Only "
                    "the expression, the mood and the framing change."
                ),
                inputs=[
                    _character_input("the expression"),
                    io.Combo.Input(
                        "sheet",
                        options=list(_EXPRESSION_SHEETS),
                        default=_DEFAULT_EXPRESSION_SHEET,
                        tooltip="Which expressions to emit, and so how many images "
                                "one queue produces. A beast whose face is covered "
                                "by a mask or helm gets a single view.",
                    ),
                    _framing_input(_DEFAULT_EXPRESSION_FRAMING),
                ],
                outputs=_list_outputs("'1-neutral', '2-smiling', …"),
            )

        @classmethod
        def execute(cls, **kwargs: Any) -> "io.NodeOutput":
            return io.NodeOutput(*resolve_expression_sheet(
                kwargs.get("character_json", ""),
                kwargs.get("sheet", _DEFAULT_EXPRESSION_SHEET),
                kwargs.get("framing", _DEFAULT_EXPRESSION_FRAMING)))

    class IdentityForgeSceneSheet(io.ComfyNode):  # type: ignore[misc, valid-type]
        """One resolved beast in several places, as a list."""

        @classmethod
        def define_schema(cls) -> "io.Schema":
            return io.Schema(
                node_id="IdentityForgeSceneSheet",
                display_name="Redwall Forge Scene Sheet",
                category="conditioning/character",
                description=(
                    "One beast in several places, from a single queue. Wire "
                    "Redwall Forge's 'prompt_json' in; the 'prompt' output is a "
                    "LIST. The beast, its garb and its pose stay as resolved; the "
                    "location changes, and the lighting, season and composition "
                    "are redrawn to suit each place."
                ),
                inputs=[
                    _character_input("the place"),
                    io.Combo.Input(
                        "sheet",
                        options=list(_SCENE_SHEETS),
                        default=_DEFAULT_SCENE_SHEET,
                        tooltip="Which places to emit. The tour takes one place "
                                "from each region; the others take six from one "
                                "region.",
                    ),
                    _framing_input(_KEEP_FRAMING),
                ],
                outputs=_list_outputs("'1-great-hall-redwall-abbey', …"),
            )

        @classmethod
        def execute(cls, **kwargs: Any) -> "io.NodeOutput":
            return io.NodeOutput(*resolve_scene_sheet(
                kwargs.get("character_json", ""),
                kwargs.get("sheet", _DEFAULT_SCENE_SHEET),
                kwargs.get("framing", _KEEP_FRAMING)))

    class IdentityForgeOutfitSheet(io.ComfyNode):  # type: ignore[misc, valid-type]
        """One resolved beast in several garb styles, as a list."""

        @classmethod
        def define_schema(cls) -> "io.Schema":
            return io.Schema(
                node_id="IdentityForgeOutfitSheet",
                display_name="Redwall Forge Outfit Sheet",
                category="conditioning/character",
                description=(
                    "One beast in several outfits, from a single queue. Wire "
                    "Redwall Forge's 'prompt_json' in; the 'prompt' output is a "
                    "LIST. The beast and the scene stay as resolved; each view "
                    "wears a different garb style with a freshly drawn garment, "
                    "keeping its own cloak, headgear and colours where the style "
                    "allows them. Only styles this beast's "
                    "allegiance and armour allow are used, so a horde rat is never "
                    "shown in an Abbey habit."
                ),
                inputs=[
                    _character_input("the outfit"),
                    io.Combo.Input(
                        "sheet",
                        options=list(_OUTFIT_SHEETS),
                        default=_DEFAULT_OUTFIT_SHEET,
                        tooltip="How many outfits to emit. The beast's own garb "
                                "style comes first when it has one. Fewer views "
                                "come back when fewer styles are allowed.",
                    ),
                    _framing_input("Full body"),
                ],
                outputs=_list_outputs("'1-abbey-habit', '2-festival-best', …"),
            )

        @classmethod
        def execute(cls, **kwargs: Any) -> "io.NodeOutput":
            return io.NodeOutput(*resolve_outfit_sheet(
                kwargs.get("character_json", ""),
                kwargs.get("sheet", _DEFAULT_OUTFIT_SHEET),
                kwargs.get("framing", "Full body")))

    class IdentityForgeAgeProgression(io.ComfyNode):  # type: ignore[misc, valid-type]
        """One resolved beast at several life stages, as a list."""

        @classmethod
        def define_schema(cls) -> "io.Schema":
            return io.Schema(
                node_id="IdentityForgeAgeProgression",
                display_name="Redwall Forge Age Progression",
                category="conditioning/character",
                description=(
                    "One beast from Dibbun to elder, from a single queue. Wire "
                    "Redwall Forge's 'prompt_json' in; the 'prompt' output is a "
                    "LIST. Species, pelt, eyes, office and garb stay as resolved; "
                    "the life stage changes, the age in seasons is redrawn to "
                    "match, and only what that stage rules out is replaced (a "
                    "Dibbun carries no weapon and bears no scars). A stage the "
                    "beast's office cannot hold is skipped."
                ),
                inputs=[
                    _character_input("the age"),
                    io.Combo.Input(
                        "sheet",
                        options=list(_AGE_SHEETS),
                        default=_DEFAULT_AGE_SHEET,
                        tooltip="Which life stages to emit.",
                    ),
                    _framing_input(_KEEP_FRAMING),
                ],
                outputs=_list_outputs("'1-dibbun', '2-young', …"),
            )

        @classmethod
        def execute(cls, **kwargs: Any) -> "io.NodeOutput":
            return io.NodeOutput(*resolve_age_progression(
                kwargs.get("character_json", ""),
                kwargs.get("sheet", _DEFAULT_AGE_SHEET),
                kwargs.get("framing", _KEEP_FRAMING)))
