from __future__ import annotations

from helpers.extension import Extension
from usr.plugins.response_attachments.helpers.markers import process_response_attachments


class ExtractFileMarkersFromStream(Extension):
    async def execute(self, loop_data=None, **kwargs):
        if not self.agent or not loop_data:
            return
        params = getattr(loop_data, "params_temporary", {}) or {}
        for key in ("log_item_generating", "log_item_response"):
            item = params.get(key)
            text = getattr(item, "content", None)
            if not isinstance(text, str) or "<<file:" not in text:
                continue
            result = process_response_attachments(self.agent, text)
            item.update(content=result.text)
            # Surface attachments in the web UI: the stock frontend renders
            # kvps.attachments on log items (same mechanism as user uploads).
            if result.paths:
                filenames = [str(p).rsplit("/", 1)[-1] for p in result.paths]
                existing = getattr(item, "kvps", None)
                kvps = dict(existing) if isinstance(existing, dict) else {}
                kvps["attachments"] = filenames
                item.update(kvps=kvps)
