"""OpenCode, the default agent."""

from abhiyanta_adapters.base import CredentialMode, LaunchSpec, SessionContext


class OpenCodeAdapter:
    id: str = "opencode"
    credential_mode: CredentialMode = "gateway"

    def launch(self, ctx: SessionContext) -> LaunchSpec:
        # Pointing OpenCode at the gateway and choosing ctx.model come with the gateway.
        return LaunchSpec(command=("opencode", "acp"))
