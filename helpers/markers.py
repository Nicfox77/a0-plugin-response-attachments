"""Parse and persist ``<<file:path>>`` response markers."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from typing import Any

from helpers import files


RESPONSE_ATTACHMENTS_KEY = "_response_attachments"
FILE_MARKER_PATTERN = re.compile(r"<<file:([^>\r\n]+)>>")


@dataclass
class AttachmentExtraction:
    text: str
    paths: list[str]
    missing: list[str]


def extract_file_markers(text: str | None) -> AttachmentExtraction:
    raw = text or ""
    paths: list[str] = []
    missing: list[str] = []
    for match in FILE_MARKER_PATTERN.finditer(raw):
        path = match.group(1).strip()
        if _valid_file(path):
            paths.append(files.get_abs_path(path))
        else:
            missing.append(path)
    cleaned = FILE_MARKER_PATTERN.sub("", raw)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
    return AttachmentExtraction(cleaned, _dedupe(paths), missing)


def strip_file_markers(text: str | None) -> str:
    return extract_file_markers(text).text


def process_response_attachments(agent: Any, text: str | None) -> AttachmentExtraction:
    result = extract_file_markers(text)
    if result.paths:
        store_response_attachments(agent, result.paths)
    return result


def store_response_attachments(agent: Any, paths: list[str]) -> list[str]:
    clean = [files.get_abs_path(path) for path in paths if _valid_file(path)]
    clean = _dedupe(clean)
    if not clean:
        return []

    loop_data = getattr(agent, "loop_data", None)
    params = getattr(loop_data, "params_persistent", None)
    if isinstance(params, dict):
        existing = params.get(RESPONSE_ATTACHMENTS_KEY)
        params[RESPONSE_ATTACHMENTS_KEY] = _dedupe(
            [*(existing if isinstance(existing, list) else []), *clean]
        )

    data = getattr(getattr(agent, "context", None), "data", None)
    if isinstance(data, dict):
        try:
            from plugins._telegram_integration.helpers.constants import (
                CTX_TG_ATTACHMENTS,
            )
        except Exception:
            CTX_TG_ATTACHMENTS = "_telegram_response_attachments"
        existing = data.get(CTX_TG_ATTACHMENTS)
        data[CTX_TG_ATTACHMENTS] = _dedupe(
            [*(existing if isinstance(existing, list) else []), *clean]
        )
    return clean


def _valid_file(path: str) -> bool:
    if not path:
        return False
    try:
        return os.path.isfile(files.get_abs_path(path))
    except Exception:
        return False


def _dedupe(paths: list[str]) -> list[str]:
    return list(dict.fromkeys(paths))
