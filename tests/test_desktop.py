from __future__ import annotations

import pytest

from scape.desktop import main


def test_desktop_check_does_not_open_a_window(capsys) -> None:
    if main.__globals__["tk"] is None:
        pytest.skip("Tkinter desktop support is not installed in this Python environment.")
    assert main(["--check"]) == 0
    assert "Tkinter desktop support is available" in capsys.readouterr().out


def test_desktop_help_lists_runtime_checks(capsys) -> None:
    with pytest.raises(SystemExit) as error:
        main(["--help"])
    assert error.value.code == 0
    output = capsys.readouterr().out
    assert "--data-dir" in output
    assert "--check" in output
    assert "--self-test" in output
