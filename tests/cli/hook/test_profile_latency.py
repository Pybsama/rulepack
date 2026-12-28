from pathlib import Path

import pytest

from scripts.profile_latency import read_result
from tests.cli.helpers import RunCommand


@pytest.mark.usefixtures("_unset_timings")
def test_profiler_accepts_hook_output_when_the_report_is_capped(
    lint_sandbox: Path, run_hook: RunCommand
) -> None:
    (lint_sandbox / "target.py").write_text("print(1)\n" * 20, encoding="utf-8")
    result = run_hook(
        repository=lint_sandbox,
        event="post-edit",
        min_severity="warning",
        tool_input={"file_path": "target.py"},
    )

    assert 0 < result.stderr.count("sample-warning") < 20
    outcome, _ = read_result(completed=result, mode="hook", count=20)

    assert outcome == (2, "", result.stderr.splitlines())


@pytest.mark.usefixtures("_write_violating_target")
def test_profiler_rejects_hook_output_when_the_sample_warning_is_missing(
    run_post_edit: RunCommand,
) -> None:
    result = run_post_edit()

    assert result.returncode == 2
    assert "sample-error" in result.stderr
    with pytest.raises(ValueError, match="Unexpected result for hook"):
        read_result(completed=result, mode="hook", count=1)
