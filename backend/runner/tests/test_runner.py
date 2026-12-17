import subprocess
import sys

import pytest
from abhiyanta_runner.__main__ import main


def test_reports_that_it_is_not_built(capsys: pytest.CaptureFixture[str]) -> None:
    assert main() == 1
    assert "protocol 1" in capsys.readouterr().err


def test_runs_as_a_module() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "abhiyanta_runner"], capture_output=True, text=True, check=False
    )
    assert result.returncode == 1
    assert "not implemented yet" in result.stderr
