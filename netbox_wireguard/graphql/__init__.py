# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from typing import Any

from .schema import WireGuardPeerQuery, WireGuardTunnelQuery

schema: list[Any] = [WireGuardTunnelQuery, WireGuardPeerQuery]
