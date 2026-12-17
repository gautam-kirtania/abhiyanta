"""Entry point. The runner is the next milestone and does nothing yet."""

import sys

from abhiyanta_protocol import PROTOCOL_VERSION


def main() -> int:
    print(f"abhiyanta-runner (protocol {PROTOCOL_VERSION}): not implemented yet", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
