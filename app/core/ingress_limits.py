"""Fixed HTTP ingress body budgets (issue #1340 / PRINCIPLES.md P2).

Leaf module shared by the request-body guard middleware and the CLI so the
downstream websocket ceiling (``--ws-max-size``) stays in lockstep with the
Responses HTTP budget instead of drifting as two hard-coded numbers.
"""

from __future__ import annotations

from typing import Final

# General raw and decompressed request-body budget for every guarded HTTP path.
MAX_DECOMPRESSED_BODY_BYTES: Final[int] = 32 * 1024 * 1024
# Both reconnects and compaction can send the full conversation history,
# including inline screenshots, in a single Responses request.
MAX_DECOMPRESSED_RESPONSES_BODY_BYTES: Final[int] = 128 * 1024 * 1024
