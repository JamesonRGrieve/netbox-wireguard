# SPDX-License-Identifier: AGPL-3.0-or-later
"""Global search: NetBox's search box finds these records by name first, then by their other text."""

from __future__ import annotations

from netbox.search import SearchIndex

from .models import WireGuardPeer, WireGuardTunnel


class WireGuardPeerIndex(SearchIndex):
    model = WireGuardPeer
    fields: tuple[tuple[str, int], ...] = (("name", 100), ("public_key", 150), ("endpoint", 150), ("description", 500))
    display_attrs: tuple[str, ...] = ("description",)


class WireGuardTunnelIndex(SearchIndex):
    model = WireGuardTunnel
    fields: tuple[tuple[str, int], ...] = (
        ("name", 100),
        ("interface_name", 150),
        ("public_key", 150),
        ("description", 500),
    )
    display_attrs: tuple[str, ...] = ("description",)


indexes: tuple[type[SearchIndex], ...] = (
    WireGuardPeerIndex,
    WireGuardTunnelIndex,
)
