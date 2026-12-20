# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

from dcim.api.serializers import DeviceSerializer
from netbox.api.serializers import NetBoxModelSerializer
from rest_framework import serializers
from virtualization.api.serializers import VirtualMachineSerializer
from vpn.api.serializers import TunnelSerializer

from ..models import WireGuardPeer, WireGuardTunnel


class WireGuardTunnelSerializer(NetBoxModelSerializer):
    url: serializers.HyperlinkedIdentityField = serializers.HyperlinkedIdentityField(
        view_name="plugins-api:netbox_wireguard-api:wireguardtunnel-detail"
    )
    device: DeviceSerializer = DeviceSerializer(nested=True, required=False, allow_null=True)
    virtual_machine: VirtualMachineSerializer = VirtualMachineSerializer(nested=True, required=False, allow_null=True)
    vpn_tunnel: TunnelSerializer = TunnelSerializer(nested=True, required=False, allow_null=True)

    class Meta:
        model = WireGuardTunnel
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "vpn_tunnel",
            "device",
            "virtual_machine",
            "name",
            "listen_port",
            "address",
            "public_key",
            "mtu",
            "dns",
            "description",
            "enabled",
            "assign_interface",
            "interface_name",
            "wg_instance",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "device", "virtual_machine", "name")


class WireGuardPeerSerializer(NetBoxModelSerializer):
    url: serializers.HyperlinkedIdentityField = serializers.HyperlinkedIdentityField(
        view_name="plugins-api:netbox_wireguard-api:wireguardpeer-detail"
    )
    tunnel: WireGuardTunnelSerializer = WireGuardTunnelSerializer(nested=True)

    class Meta:
        model = WireGuardPeer
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "tunnel",
            "name",
            "public_key",
            "endpoint",
            "endpoint_port",
            "allowed_ips",
            "persistent_keepalive",
            "has_preshared_key",
            "failover_priority",
            "description",
            "enabled",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "tunnel", "name")
