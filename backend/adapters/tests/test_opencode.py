from pathlib import PurePosixPath
from uuid import uuid4

from abhiyanta_adapters import OpenCodeAdapter, SessionContext


def test_opencode_runs_as_an_acp_server() -> None:
    spec = OpenCodeAdapter().launch(
        SessionContext(session_id=uuid4(), workspace=PurePosixPath("/workspace"))
    )

    assert spec.command == ("opencode", "acp")
    assert spec.env == {}
