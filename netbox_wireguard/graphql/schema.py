# SPDX-License-Identifier: AGPL-3.0-or-later

import strawberry
import strawberry_django

from .types import WireGuardPeerType, WireGuardTunnelType


@strawberry.type(name="Query")
class WireGuardTunnelQuery:
    netbox_wireguard_tunnel: WireGuardTunnelType = strawberry_django.field()
    netbox_wireguard_tunnel_list: list[WireGuardTunnelType] = strawberry_django.field()


@strawberry.type(name="Query")
class WireGuardPeerQuery:
    netbox_wireguard_peer: WireGuardPeerType = strawberry_django.field()
    netbox_wireguard_peer_list: list[WireGuardPeerType] = strawberry_django.field()
