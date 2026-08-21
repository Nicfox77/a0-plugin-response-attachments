from __future__ import annotations

from helpers.extension import Extension
from usr.plugins.response_attachments.helpers.markers import strip_file_markers


class StripFileMarkersFromHistory(Extension):
    def execute(self, content_data: dict | None = None, ai: bool = False, **kwargs):
        if not self.agent or not ai or not content_data:
            return
        content = content_data.get("content")
        if isinstance(content, str):
            content_data["content"] = strip_file_markers(content)
            return

        if isinstance(content, dict):
            changed = dict(content)
            for key in ("raw_content", "preview"):
                value = changed.get(key)
                if isinstance(value, str):
                    changed[key] = strip_file_markers(value)
            content_data["content"] = changed
