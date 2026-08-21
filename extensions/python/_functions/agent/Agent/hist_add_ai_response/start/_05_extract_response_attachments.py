from __future__ import annotations

from typing import Any

from usr.plugins.response_attachments.helpers.markers import process_response_attachments
from helpers.extension import Extension


class ExtractResponseAttachmentsBeforePersistence(Extension):
    """Resolve file markers before the assistant row and final log are written."""

    def execute(self, data: dict[str, Any] | None = None, **kwargs) -> None:
        if not self.agent or not isinstance(data, dict):
            return

        call_args = data.get("args")
        call_kwargs = data.get("kwargs")
        if not isinstance(call_kwargs, dict):
            call_kwargs = {}
            data["kwargs"] = call_kwargs

        message = call_kwargs.get("message")
        message_in_kwargs = isinstance(message, str)
        if not message_in_kwargs and isinstance(call_args, tuple) and len(call_args) > 1:
            message = call_args[1]
        if not isinstance(message, str) or "<<file:" not in message:
            return

        result = process_response_attachments(self.agent, message)
        if message_in_kwargs:
            call_kwargs["message"] = result.text
            return

        args = list(call_args)
        args[1] = result.text
        data["args"] = tuple(args)
