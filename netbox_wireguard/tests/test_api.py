# SPDX-License-Identifier: AGPL-3.0-or-later
"""REST API CRUD tests against a real DB + real API client (no mocks).

Endpoints are mounted at /api/plugins/wireguard/tunnels/ and /api/plugins/wireguard/peers/.
"""

from __future__ import annotations

import unittest
from typing import TYPE_CHECKING, Any, ClassVar

from netbox_services.orm import manager
from utilities.testing import APIViewTestCases, create_test_device
from virtualization.models import Cluster, ClusterType, VirtualMachine

from netbox_wireguard.models import WireGuardPeer, WireGuardTunnel

if TYPE_CHECKING:
    from django.db.models import Model


class _CRUD(
    APIViewTestCases.GetObjectViewTestCase,
    APIViewTestCases.ListObjectsViewTestCase,
    APIViewTestCases.CreateObjectViewTestCase,
    APIViewTestCases.UpdateObjectViewTestCase,
    APIViewTestCases.DeleteObjectViewTestCase,
):
    """Shared CRUD bases. A TestCase subclass with no model would itself be collected, so skip it."""

    @classmethod
    def setUpClass(cls) -> None:
        if cls is _CRUD:
            raise unittest.SkipTest("abstract API test base")
        super().setUpClass()


# Plugin API URLs live under the `plugins-api` namespace; NetBox appends `-api`.
VIEW_NAMESPACE = "plugins-api:netbox_wireguard"


class WireGuardTunnelAPITest(_CRUD):
    view_namespace = VIEW_NAMESPACE
    model: type[Model] = WireGuardTunnel
    brief_fields: ClassVar[Any] = ["device", "display", "id", "name", "url", "virtual_machine"]
    bulk_update_data: ClassVar[Any] = {"enabled": False}

    create_data: ClassVar[list[dict[str, Any]]]

    @classmethod
    def setUpTestData(cls) -> None:
        device = create_test_device("fw1")
        manager(WireGuardTunnel).bulk_create(
            [
                WireGuardTunnel(device=device, name="tun_wg0", listen_port=51820, address="172.20.20.254/24"),
                WireGuardTunnel(device=device, name="tun_wg1", listen_port=51821),
                WireGuardTunnel(device=device, name="tun_wg2"),
            ]
        )
        cls.create_data = [
            {
                "device": device.pk,
                "name": "tun_wg10",
                "listen_port": 51830,
                "address": "10.10.10.1/24",
                "public_key": "pubkey10",
                "mtu": 1420,
            },
            {"device": device.pk, "name": "tun_wg11", "listen_port": 51831},
            {"device": device.pk, "name": "tun_wg12", "enabled": False},
        ]


class WireGuardVMTunnelAPITest(_CRUD):
    """Tunnels hosted on a virtual machine (e.g. a guest's own VPN client)."""

    view_namespace = VIEW_NAMESPACE
    # Its own query-count key: it lists the same model as another API test with other rows (NetBox 4.7).
    query_count_model_label: ClassVar[str] = "wireguardtunnel-vm"
    model: type[Model] = WireGuardTunnel
    brief_fields: ClassVar[Any] = ["device", "display", "id", "name", "url", "virtual_machine"]
    bulk_update_data: ClassVar[Any] = {"dns": "10.128.0.1"}

    create_data: ClassVar[list[dict[str, Any]]]

    @classmethod
    def setUpTestData(cls) -> None:
        cluster_type = manager(ClusterType).create(name="ct1", slug="ct1")
        vm = manager(VirtualMachine).create(
            name="vm1",
            cluster=manager(Cluster).create(name="cluster1", type=cluster_type),
        )
        manager(WireGuardTunnel).bulk_create(
            [
                WireGuardTunnel(virtual_machine=vm, name="wg-airvpn1", address="10.150.0.2/32"),
                WireGuardTunnel(virtual_machine=vm, name="wg-airvpn2"),
                WireGuardTunnel(virtual_machine=vm, name="wg-airvpn3"),
            ]
        )
        cls.create_data = [
            {"virtual_machine": vm.pk, "name": "wg-a", "address": "10.150.0.5/32", "dns": "10.128.0.1", "mtu": 1320},
            {"virtual_machine": vm.pk, "name": "wg-b", "wg_instance": 2},
            {"virtual_machine": vm.pk, "name": "wg-c", "enabled": False},
        ]


class WireGuardPeerAPITest(_CRUD):
    view_namespace = VIEW_NAMESPACE
    model: type[Model] = WireGuardPeer
    brief_fields: ClassVar[Any] = ["display", "id", "name", "tunnel", "url"]
    bulk_update_data: ClassVar[Any] = {"enabled": False}

    create_data: ClassVar[list[dict[str, Any]]]

    @classmethod
    def setUpTestData(cls) -> None:
        device = create_test_device("fw1")
        tunnel = manager(WireGuardTunnel).create(
            device=device,
            name="tun_wg0",
            listen_port=51820,
            address="172.20.20.254/24",
        )
        manager(WireGuardPeer).bulk_create(
            [
                WireGuardPeer(
                    tunnel=tunnel,
                    name="desktop",
                    public_key="pk1",
                    endpoint="desktop.example.com",
                    endpoint_port=51820,
                    allowed_ips="172.20.20.1/32",
                ),
                WireGuardPeer(tunnel=tunnel, name="phone", public_key="pk2", has_preshared_key=True),
                WireGuardPeer(tunnel=tunnel, name="site", public_key="pk3", allowed_ips="10.0.0.0/24\n192.168.50.0/24"),
            ]
        )
        cls.create_data = [
            {
                "tunnel": tunnel.pk,
                "name": "laptop",
                "public_key": "pk10",
                "endpoint": "laptop.example.com",
                "endpoint_port": 51820,
                "allowed_ips": "172.20.20.2/32",
            },
            {
                "tunnel": tunnel.pk,
                "name": "tablet",
                "public_key": "pk11",
                "has_preshared_key": True,
                "persistent_keepalive": 25,
            },
            {
                "tunnel": tunnel.pk,
                "name": "branch",
                "public_key": "pk12",
                "allowed_ips": "10.1.0.0/16",
                "enabled": False,
                "failover_priority": 1,
            },
        ]
