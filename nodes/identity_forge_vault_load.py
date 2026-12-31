"""IdentityForgeVaultLoad node — recall a saved character from the local vault.

Pick a previously saved character and emit its resolved document as ``character_json``
— the *same* output type the Cosplayer / Archetype / Modifier nodes emit — so it wires
into IdentityForge's ``archetype_json`` and even stacks with other presets through the
optional ``upstream`` input.

Recall is deliberately a **string-preset merge**, not a per-widget round-trip: the saved
document flows back through IdentityForge's ``archetype_json`` and is applied by the
existing ``_parse_archetype_json`` / ``merge_preset_documents`` machinery. Because no
Combo widgets are re-populated, recall stays robust if field option lists change later —
renamed / removed options or fields degrade gracefully instead of becoming invalid widget
values.

If the selected character is missing (e.g. a workflow saved a name that was later
deleted), the node logs a warning and emits ``"{}"`` so the upstream passes through and
the graph never hard-fails.

The read / management engine (:func:`list_characters`, :func:`load_character`,
:func:`delete_characters`, :func:`rename_character`) is pure and testable without
ComfyUI; it reuses the path-safety helpers from
:mod:`nodes.identity_forge_vault_save`.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

# Dual import: package-relative inside ComfyUI, absolute when run standalone.
try:
    from .identity_forge import merge_preset_documents
    from .identity_forge_vault_save import (
        _CHARACTER_FILE, _META_FILE, _PROMPT_FILE, _entry_dir,
        _source_label, sanitize_name,
    )
except ImportError:  # pragma: no cover — standalone/test context
    from nodes.identity_forge import merge_preset_documents
    from nodes.identity_forge_vault_save import (
        _CHARACTER_FILE, _META_FILE, _PROMPT_FILE, _entry_dir,
        _source_label, sanitize_name,
    )

try:
    from comfy_api.latest import io  # type: ignore[import-not-found]
    _COMFY_AVAILABLE: bool = True
except ImportError:  # pragma: no cover — exercised only outside ComfyUI
    _COMFY_AVAILABLE = False

#: Shown in the combo when the vault is empty (kept stable so saved workflows match).
_NO_CHARACTERS = "(no characters saved)"


def _is_entry(path: Path) -> bool:
    """A folder is a character iff it holds a ``character.json``.

    Dot-folders are skipped: they are a save's staging folder or a rename's
    hop, never an entry (``sanitize_name`` cannot produce a leading dot).
    """
    return (not path.name.startswith(".") and path.is_dir()
            and (path / _CHARACTER_FILE).is_file())


def list_character_names(vault_root: Path | str) -> list[str]:
    """Sorted names of every saved character (case-insensitive); ``[]`` if none."""
    root = Path(vault_root)
    if not root.is_dir():
        return []
    return sorted(
        (p.name for p in root.iterdir() if _is_entry(p)),
        key=str.lower,
    )


def _entry_info(path: Path) -> dict[str, Any]:
    """Read an entry's display metadata, preferring ``meta.json``.

    Falls back to the resolved document's ``_meta`` (so fork-style or hand-made
    entries without a sidecar still list cleanly).
    """
    name = path.name
    source_label, created = "", ""
    try:
        meta = json.loads((path / _META_FILE).read_text(encoding="utf-8"))
        source_label = str(meta.get("source_label", "") or "")
        created = str(meta.get("created", "") or "")
    except (OSError, ValueError, TypeError, AttributeError):
        pass  # AttributeError: a meta.json that is valid JSON but not an object
    if not source_label:
        try:
            source_label = _source_label((path / _CHARACTER_FILE).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
    return {
        "name": name,
        "source_label": source_label,
        "created": created,
        "has_preview": (path / "preview.png").is_file(),
    }


def list_characters(vault_root: Path | str) -> list[dict[str, Any]]:
    """Sorted ``{name, source_label, created, has_preview}`` for every entry."""
    root = Path(vault_root)
    if not root.is_dir():
        return []
    return [_entry_info(p) for p in sorted(root.iterdir(), key=lambda p: p.name.lower())
            if _is_entry(p)]


#: Fields that existed only in the pre-1.0.0 human schema. Their presence is a
#: reliable tell: no Redwall document can contain them, and every human one
#: contains at least ``ethnicity``.
_PRE_PIVOT_FIELDS: frozenset[str] = frozenset(
    {"ethnicity", "skin_tone", "hair_color", "hair_length", "makeup_style"})


def _is_pre_pivot(character_json: str) -> bool:
    """True when a stored document was written by the human generator.

    Checked on the FIELDS rather than on a version stamp, because the vault
    never stored one -- and adding a stamp now would not help the entries that
    already exist, which are exactly the ones this has to catch.
    """
    try:
        document = json.loads(character_json)
    except (ValueError, TypeError):
        return False
    if not isinstance(document, dict):
        return False
    for group, fields in document.items():
        if group == "_meta" or not isinstance(fields, dict):
            continue
        if _PRE_PIVOT_FIELDS & set(fields):
            return True
    return False


def load_character(vault_root: Path | str, name: str) -> tuple[str, str]:
    """Return ``(character_json, prompt_text)`` for ``name``.

    Missing / unreadable entries yield ``("{}", "")`` so recall degrades to a
    no-op passthrough rather than raising.
    """
    try:
        entry = _entry_dir(Path(vault_root), name)
    except ValueError:
        return "{}", ""
    if not _is_entry(entry):
        return "{}", ""
    try:
        character_json = (entry / _CHARACTER_FILE).read_text(encoding="utf-8")
    except (OSError, ValueError):  # ValueError covers a non-UTF-8 file
        return "{}", ""
    if _is_pre_pivot(character_json):
        # Refuse rather than half-load. A pre-1.0.0 entry describes a human --
        # ethnicity, skin tone, hair -- and none of those are fields any more.
        # Passing it through would drop every one of them silently and roll a
        # random beast in their place, which looks like the vault working.
        print(f"[IdentityForgeVaultLoad] '{name}' was saved by a pre-1.0.0 "
              f"release, when this pack generated humans. Its fields "
              f"(ethnicity, skin tone, hair) no longer exist, so it cannot be "
              f"recalled as a Redwall beast. Delete it, or keep it and pin the "
              f"pack to 0.92.0.")
        return "{}", ""
    try:
        prompt_text = (entry / _PROMPT_FILE).read_text(encoding="utf-8")
    except OSError:
        prompt_text = ""
    return character_json, prompt_text


def _character_fingerprint(vault_root: Path | str, name: str) -> Any:
    """``(mtime_ns, size)`` of ``name``'s character.json, or ``None`` if absent."""
    try:
        stat = (_entry_dir(Path(vault_root), name) / _CHARACTER_FILE).stat()
    except (OSError, ValueError):
        return None
    return (stat.st_mtime_ns, stat.st_size)


def delete_characters(vault_root: Path | str, names: list[str]) -> list[str]:
    """Delete the named entries (ignoring unknown ones); return the survivors."""
    import shutil

    root = Path(vault_root)
    for name in names or []:
        try:
            entry = _entry_dir(root, name)
        except ValueError:
            continue
        if _is_entry(entry):  # never a folder that is not a saved character
            shutil.rmtree(entry, ignore_errors=True)
    return list_character_names(root)


def rename_character(vault_root: Path | str, old: str, new: str) -> str:
    """Rename entry ``old`` → sanitized ``new``; return the final name.

    Raises ``ValueError`` if ``old`` is missing, ``new`` is unusable, or ``new``
    already exists (the caller surfaces a clear message).
    """
    root = Path(vault_root)
    src = _entry_dir(root, old)
    if not _is_entry(src):
        raise ValueError(f"No saved character named {old!r}.")
    if not sanitize_name(new):
        raise ValueError(f"Unusable new name: {new!r}.")
    dst = _entry_dir(root, new)
    wanted = sanitize_name(new)
    if dst == src and src.name != wanted:
        # A case-only rename ("bob" -> "Bob") on a case-insensitive filesystem
        # resolves to the same folder, so go via a temporary name.
        dst = src.with_name(wanted)
        hop = src.with_name(f".{src.name}.renaming")
        src.rename(hop)
        hop.rename(dst)
    elif dst.exists() and dst != src:
        raise ValueError(f"A character named {dst.name!r} already exists.")
    else:
        src.rename(dst)
    # Keep the sidecar's display_name in step with the folder.
    meta_path = dst / _META_FILE
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        meta["display_name"] = dst.name
        meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    except (OSError, ValueError, TypeError):
        pass
    return dst.name


if _COMFY_AVAILABLE:

    def _vault_root() -> Path:
        import folder_paths  # type: ignore[import-not-found]

        root = Path(folder_paths.get_user_directory()) / "identity_forge" / "characters"
        root.mkdir(parents=True, exist_ok=True)
        return root

    class IdentityForgeVaultLoad(io.ComfyNode):  # type: ignore[misc, valid-type]
        """Recall a saved character and emit it as a chainable character_json."""

        @classmethod
        def define_schema(cls) -> "io.Schema":
            names = list_character_names(_vault_root()) or [_NO_CHARACTERS]
            return io.Schema(
                node_id="IdentityForgeVaultLoad",
                display_name="Redwall Forge Vault Load",
                category="conditioning/character",
                description=(
                    "Recall a character saved with Identity Forge Vault Save and emit it as "
                    "character_json — wire it into Identity Forge's 'archetype_json', or chain "
                    "after another preset via 'upstream'. Use the Refresh / Manage Vault "
                    "controls to update the list, preview, rename or delete entries."
                ),
                inputs=[
                    io.Combo.Input(
                        "character",
                        options=names,
                        default=names[0],
                        tooltip="Saved character to recall. Click Refresh after saving new "
                                "ones, or Manage Vault to browse with thumbnails.",
                    ),
                    io.String.Input(
                        "upstream",
                        default="",
                        optional=True,
                        force_input=True,
                        tooltip="Optional: connect another preset's character_json here to "
                                "stack presets. This saved character wins on overlap.",
                    ),
                ],
                outputs=[io.String.Output(display_name="character_json")],
            )

        @classmethod
        def validate_inputs(cls, character: Any = None) -> bool:
            # The vault is per-machine, so a workflow can name an entry that was
            # deleted, renamed or never saved here, or still hold "(no characters
            # saved)" after the first save. ComfyUI's combo check would reject
            # those before execute() could pass the upstream through; naming the
            # input here skips that check.
            return True

        @classmethod
        def fingerprint_inputs(cls, **kwargs: Any) -> Any:
            # Fold the selected entry's mtime and size into the cache key, so
            # overwriting a save under the same name is not served from cache.
            name = kwargs.get("character", _NO_CHARACTERS)
            return (name, _character_fingerprint(_vault_root(), name))

        @classmethod
        def execute(cls, **kwargs: Any) -> "io.NodeOutput":
            character = kwargs.get("character", _NO_CHARACTERS)
            own = "{}"
            if character and character != _NO_CHARACTERS:
                own, _ = load_character(_vault_root(), character)
                if own == "{}":
                    print(f"[IdentityForgeVaultLoad] Saved character {character!r} not "
                          f"found; passing upstream through.")
            character_json = merge_preset_documents(kwargs.get("upstream", ""), own)
            return io.NodeOutput(character_json)
