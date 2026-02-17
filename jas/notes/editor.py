"""Editor integration for notes."""

import os
import subprocess
import tempfile
from pathlib import Path

from jas.config import get_config


def edit_text(initial_text: str = "", title: str = "Edit") -> str | None:
    """Open text in editor and return edited content.

    Args:
        initial_text: Initial text to edit
        title: Title/context for the edit

    Returns:
        Edited text, or None if editing was cancelled
    """
    config = get_config()
    editor = config.editor

    # Create temporary file
    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".md",
        delete=False,
        encoding="utf-8",
    ) as f:
        f.write(initial_text)
        temp_path = f.name

    try:
        # Open in editor
        result = _open_editor(editor, temp_path)

        if result:
            # Read edited content
            with open(temp_path, encoding="utf-8") as f:
                edited_text = f.read()

            # Check if content changed
            if edited_text != initial_text:
                return edited_text

        return None

    finally:
        # Clean up temp file
        Path(temp_path).unlink(missing_ok=True)


def edit_file(file_path: Path) -> bool:
    """Open file in editor.

    Args:
        file_path: Path to file to edit

    Returns:
        True if editor opened successfully
    """
    config = get_config()
    editor = config.editor

    return _open_editor(editor, str(file_path))


def _open_editor(editor: str, file_path: str) -> bool:
    """Open editor with file.

    Args:
        editor: Editor command
        file_path: Path to file

    Returns:
        True if successful
    """
    try:
        subprocess.run([editor, file_path], check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        # Try fallback editors
        for fallback in ["vim", "nano", "vi", "emacs"]:
            try:
                subprocess.run([fallback, file_path], check=True)
                return True
            except (subprocess.CalledProcessError, FileNotFoundError):
                continue

    return False


def get_editor() -> str:
    """Get configured editor command.

    Returns:
        Editor command
    """
    config = get_config()
    return config.editor
