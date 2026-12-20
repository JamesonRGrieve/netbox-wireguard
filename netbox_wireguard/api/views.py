# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

from typing import TYPE_CHECKING

from netbox.api.viewsets import NetBoxModelViewSet

from .. import filtersets
from ..models import WireGuardPeer, WireGuardTunnel
from .serializers import WireGuardPeerSerializer, WireGuardTunnelSerializer

if TYPE_CHECKING:
    from django.db.models import QuerySet
    from rest_framework.serializers import BaseSerializer


class WireGuardTunnelViewSet(NetBoxModelViewSet):
    queryset: QuerySet[WireGuardTunnel] = WireGuardTunnel.objects.prefetch_related("device", "tags")
    serializer_class: type[BaseSerializer] | None = WireGuardTunnelSerializer
    filterset_class = filtersets.WireGuardTunnelFilterSet


class WireGuardPeerViewSet(NetBoxModelViewSet):
    queryset: QuerySet[WireGuardPeer] = WireGuardPeer.objects.prefetch_related("tunnel", "tags")
    serializer_class: type[BaseSerializer] | None = WireGuardPeerSerializer
    filterset_class = filtersets.WireGuardPeerFilterSet
