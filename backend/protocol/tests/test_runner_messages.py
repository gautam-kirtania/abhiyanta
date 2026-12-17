from abhiyanta_protocol import PROTOCOL_VERSION, RunnerToServer, ServerToRunner


def test_protocol_version_is_a_positive_integer() -> None:
    assert isinstance(PROTOCOL_VERSION, int)
    assert PROTOCOL_VERSION >= 1


def test_message_names_match_the_design() -> None:
    assert {m.value for m in RunnerToServer} == {
        "hello",
        "event",
        "heartbeat",
        "snapshot.done",
        "terminal.data",
    }
    assert {m.value for m in ServerToRunner} == {
        "welcome",
        "prompt",
        "approval.decision",
        "cancel",
        "snapshot",
        "shutdown",
        "terminal.open",
    }


def test_directions_do_not_share_message_names() -> None:
    assert not {m.value for m in RunnerToServer} & {m.value for m in ServerToRunner}
