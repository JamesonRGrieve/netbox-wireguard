# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

import django_filters
from dcim.models import Device
from django.db.models import Q, QuerySet
from netbox.filtersets import NetBoxModelFilterSet
from netbox_services.orm import all_of
from virtualization.models import VirtualMachine
from vpn.models import Tunnel

from .models import WireGuardPeer, WireGuardTunnel


class WireGuardTunnelFilterSet(NetBoxModelFilterSet):
    # Explicit FK filters: django-filter does NOT derive `<fk>_id` from a bare FK in
    # Meta.fields, so `?device_id=` would be silently ignored. NetBox convention is
    # `<fk>_id` (by PK) + `<fk>` (by natural key).
    device_id: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="device",
        queryset=all_of(Device),
        label="Device (ID)",
    )
    device: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="device__name",
        to_field_name="name",
        queryset=all_of(Device),
        label="Device (name)",
    )
    virtual_machine_id: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="virtual_machine",
        queryset=all_of(VirtualMachine),
        label="VM (ID)",
    )
    virtual_machine: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="virtual_machine__name",
        to_field_name="name",
        queryset=all_of(VirtualMachine),
        label="VM (name)",
    )
    vpn_tunnel_id: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="vpn_tunnel",
        queryset=all_of(Tunnel),
        label="Native tunnel (ID)",
    )

    class Meta:
        model = WireGuardTunnel
        fields: tuple[str, ...] = (
            "id",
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
        )

    def search(self, queryset: QuerySet[WireGuardTunnel], name: str, value: str) -> QuerySet[WireGuardTunnel]:
        return queryset.filter(
            Q(name__icontains=value)
            | Q(address__icontains=value)
            | Q(interface_name__icontains=value)
            | Q(description__icontains=value)
        )


class WireGuardPeerFilterSet(NetBoxModelFilterSet):
    tunnel_id: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="tunnel",
        queryset=all_of(WireGuardTunnel),
        label="Tunnel (ID)",
    )
    tunnel: django_filters.ModelMultipleChoiceFilter = django_filters.ModelMultipleChoiceFilter(
        field_name="tunnel__name",
        to_field_name="name",
        queryset=all_of(WireGuardTunnel),
        label="Tunnel (name)",
    )

    class Meta:
        model = WireGuardPeer
        fields: tuple[str, ...] = (
            "id",
            "name",
            "public_key",
            "endpoint",
            "endpoint_port",
            "persistent_keepalive",
            "has_preshared_key",
            "failover_priority",
            "enabled",
        )

    def search(self, queryset: QuerySet[WireGuardPeer], name: str, value: str) -> QuerySet[WireGuardPeer]:
        return queryset.filter(
            Q(name__icontains=value)
            | Q(public_key__icontains=value)
            | Q(endpoint__icontains=value)
            | Q(allowed_ips__icontains=value)
            | Q(description__icontains=value)
        )
