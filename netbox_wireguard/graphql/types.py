# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from typing import TYPE_CHECKING, Annotated

import strawberry
import strawberry_django
from netbox.graphql.types import NetBoxObjectType

from ..models import WireGuardPeer, WireGuardTunnel
from .filters import WireGuardPeerFilter, WireGuardTunnelFilter

if TYPE_CHECKING:
    from dcim.graphql.types import DeviceType
    from virtualization.graphql.types import VirtualMachineType


@strawberry_django.type(WireGuardTunnel, fields="__all__", filters=WireGuardTunnelFilter, pagination=True)
class WireGuardTunnelType(NetBoxObjectType):
    name: str
    device: Annotated[DeviceType, strawberry.lazy("dcim.graphql.types")] | None
    virtual_machine: Annotated[VirtualMachineType, strawberry.lazy("virtualization.graphql.types")] | None
    peers: list[Annotated[WireGuardPeerType, strawberry.lazy("netbox_wireguard.graphql.types")]]


@strawberry_django.type(WireGuardPeer, fields="__all__", filters=WireGuardPeerFilter, pagination=True)
class WireGuardPeerType(NetBoxObjectType):
    name: str
    public_key: str
    tunnel: Annotated["WireGuardTunnelType", strawberry.lazy("netbox_wireguard.graphql.types")]
