# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

from typing import TYPE_CHECKING

import django_tables2 as tables
from netbox.tables import NetBoxTable, columns

from .models import WireGuardPeer, WireGuardTunnel

if TYPE_CHECKING:
    from collections.abc import Sequence

    from django.db.models import Model


class WireGuardTunnelTable(NetBoxTable):
    device: tables.Column = tables.Column(linkify=True)
    virtual_machine: tables.Column = tables.Column(linkify=True)
    vpn_tunnel: tables.Column = tables.Column(linkify=True)
    name: tables.Column = tables.Column(linkify=True)
    enabled: columns.BooleanColumn = columns.BooleanColumn()
    assign_interface: columns.BooleanColumn = columns.BooleanColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_wireguard:wireguardtunnel_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = WireGuardTunnel
        fields: Sequence[str] = (
            "pk",
            "id",
            "device",
            "virtual_machine",
            "vpn_tunnel",
            "name",
            "listen_port",
            "address",
            "public_key",
            "mtu",
            "dns",
            "enabled",
            "assign_interface",
            "interface_name",
            "wg_instance",
            "description",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("device", "virtual_machine", "name", "listen_port", "address", "enabled")


class WireGuardPeerTable(NetBoxTable):
    tunnel: tables.Column = tables.Column(linkify=True)
    name: tables.Column = tables.Column(linkify=True)
    has_preshared_key: columns.BooleanColumn = columns.BooleanColumn()
    enabled: columns.BooleanColumn = columns.BooleanColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_wireguard:wireguardpeer_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = WireGuardPeer
        fields: Sequence[str] = (
            "pk",
            "id",
            "tunnel",
            "name",
            "public_key",
            "endpoint",
            "endpoint_port",
            "allowed_ips",
            "persistent_keepalive",
            "has_preshared_key",
            "failover_priority",
            "enabled",
            "description",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = (
            "tunnel",
            "name",
            "endpoint",
            "allowed_ips",
            "has_preshared_key",
            "failover_priority",
            "enabled",
        )
