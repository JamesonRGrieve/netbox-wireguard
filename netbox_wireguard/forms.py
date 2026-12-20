# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

from dcim.models import Device
from django import forms
from netbox.forms import NetBoxModelFilterSetForm, NetBoxModelForm
from netbox_services.orm import all_of
from utilities.forms.fields import DynamicModelChoiceField, DynamicModelMultipleChoiceField, TagFilterField
from utilities.forms.rendering import FieldSet
from virtualization.models import VirtualMachine
from vpn.models import Tunnel

from .models import WireGuardPeer, WireGuardTunnel


class WireGuardTunnelForm(NetBoxModelForm):
    device: DynamicModelChoiceField = DynamicModelChoiceField(queryset=all_of(Device), required=False)
    virtual_machine: DynamicModelChoiceField = DynamicModelChoiceField(queryset=all_of(VirtualMachine), required=False)
    vpn_tunnel: DynamicModelChoiceField = DynamicModelChoiceField(
        queryset=all_of(Tunnel), required=False, label="Native tunnel"
    )

    fieldsets: tuple[FieldSet, ...] = (
        FieldSet("vpn_tunnel", "device", "virtual_machine", "name", "enabled", name="Tunnel"),
        FieldSet("listen_port", "address", "mtu", "dns", name="Interface"),
        FieldSet("assign_interface", "interface_name", "wg_instance", name="Interface assignment"),
        FieldSet("public_key", name="Key (non-secret)"),
        FieldSet("description", "tags", name="Misc"),
    )

    class Meta:
        model = WireGuardTunnel
        fields: tuple[str, ...] = (
            "vpn_tunnel",
            "device",
            "virtual_machine",
            "name",
            "listen_port",
            "address",
            "public_key",
            "mtu",
            "dns",
            "assign_interface",
            "interface_name",
            "wg_instance",
            "description",
            "enabled",
            "tags",
        )


class WireGuardPeerForm(NetBoxModelForm):
    tunnel: DynamicModelChoiceField = DynamicModelChoiceField(queryset=all_of(WireGuardTunnel))

    fieldsets: tuple[FieldSet, ...] = (
        FieldSet("tunnel", "name", "enabled", name="Peer"),
        FieldSet("public_key", "has_preshared_key", name="Keys (non-secret)"),
        FieldSet("endpoint", "endpoint_port", "allowed_ips", "persistent_keepalive", name="Connection"),
        FieldSet("failover_priority", name="Failover"),
        FieldSet("description", "tags", name="Misc"),
    )

    class Meta:
        model = WireGuardPeer
        fields: tuple[str, ...] = (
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
        )


class WireGuardTunnelFilterForm(NetBoxModelFilterSetForm):
    model = WireGuardTunnel
    device_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=all_of(Device), required=False, label="Device"
    )
    virtual_machine_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=all_of(VirtualMachine), required=False, label="VM"
    )
    vpn_tunnel_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=all_of(Tunnel), required=False, label="Native tunnel"
    )
    enabled: forms.NullBooleanField = forms.NullBooleanField(required=False)
    tag: TagFilterField = TagFilterField(WireGuardTunnel)


class WireGuardPeerFilterForm(NetBoxModelFilterSetForm):
    model = WireGuardPeer
    tunnel_id: DynamicModelMultipleChoiceField = DynamicModelMultipleChoiceField(
        queryset=all_of(WireGuardTunnel), required=False, label="Tunnel"
    )
    has_preshared_key: forms.NullBooleanField = forms.NullBooleanField(required=False)
    enabled: forms.NullBooleanField = forms.NullBooleanField(required=False)
    tag: TagFilterField = TagFilterField(WireGuardPeer)
