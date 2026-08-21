from types import SimpleNamespace

from usr.plugins.response_attachments.helpers.markers import (
    RESPONSE_ATTACHMENTS_KEY,
    extract_file_markers,
    process_response_attachments,
)


def test_extracts_existing_file_and_reports_missing(tmp_path):
    present = tmp_path / "report.md"
    present.write_text("ok", encoding="utf-8")
    result = extract_file_markers(
        f"Done\n<<file:{present}>>\n<<file:{tmp_path / 'missing'}>>"
    )
    assert result.text == "Done"
    assert result.paths == [str(present)]
    assert result.missing == [str(tmp_path / "missing")]


def test_persists_response_attachment_without_core_helper(tmp_path):
    present = tmp_path / "report.md"
    present.write_text("ok", encoding="utf-8")
    agent = SimpleNamespace(
        loop_data=SimpleNamespace(params_persistent={}),
        context=SimpleNamespace(data={}),
    )
    result = process_response_attachments(agent, f"Done\n<<file:{present}>>")
    assert result.text == "Done"
    assert agent.loop_data.params_persistent[RESPONSE_ATTACHMENTS_KEY] == [str(present)]
