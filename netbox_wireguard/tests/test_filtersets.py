# SPDX-License-Identifier: AGPL-3.0-or-later
"""FilterSet tests against a real DB (no mocks): the free-text ``q`` search on tunnels and peers."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from django.test import TestCase
from netbox_services.orm import manager
from utilities.testing import create_test_device

from netbox_wireguard.filtersets import WireGuardPeerFilterSet, WireGuardTunnelFilterSet
from netbox_wireguard.models import WireGuardPeer, WireGuardTunnel

if TYPE_CHECKING:
    from utilities.querysets import RestrictedQuerySet


class WireGuardTunnelFilterSetTest(TestCase):
    beta: Any
    alpha: Any
    queryset: RestrictedQuerySet[WireGuardTunnel, WireGuardTunnel] = WireGuardTunnel.objects.all()

    @classmethod
    def setUpTestData(cls) -> None:
        device = create_test_device("fw1")
        cls.alpha = manager(WireGuardTunnel).create(
            device=device, name="tun_alpha", address="192.0.2.1/24", description="office uplink"
        )
        cls.beta = manager(WireGuardTunnel).create(
            device=device, name="tun_beta", address="198.51.100.1/24", interface_name="wgbeta"
        )

    def names(self, query: str) -> set[str]:
        return set(WireGuardTunnelFilterSet({"q": query}, self.queryset).qs.values_list("name", flat=True))

    def test_search_by_name(self) -> None:
        self.assertEqual(self.names("tun_alpha"), {"tun_alpha"})

    def test_search_by_address(self) -> None:
        self.assertEqual(self.names("198.51.100"), {"tun_beta"})

    def test_search_by_interface_name(self) -> None:
        self.assertEqual(self.names("wgbeta"), {"tun_beta"})

    def test_search_by_description(self) -> None:
        self.assertEqual(self.names("uplink"), {"tun_alpha"})


class WireGuardPeerFilterSetTest(TestCase):
    queryset: RestrictedQuerySet[WireGuardPeer, WireGuardPeer] = WireGuardPeer.objects.all()

    @classmethod
    def setUpTestData(cls) -> None:
        tunnel = manager(WireGuardTunnel).create(device=create_test_device("fw1"), name="tun_wg0")
        manager(WireGuardPeer).create(
            tunnel=tunnel,
            name="laptop",
            public_key="pubkey-one",
            endpoint="vpn.example.com",
            allowed_ips="192.0.2.10/32",
            description="field laptop",
        )
        manager(WireGuardPeer).create(tunnel=tunnel, name="phone", public_key="pubkey-two")

    def names(self, query: str) -> set[str]:
        return set(WireGuardPeerFilterSet({"q": query}, self.queryset).qs.values_list("name", flat=True))

    def test_search_by_name(self) -> None:
        self.assertEqual(self.names("phone"), {"phone"})

    def test_search_by_public_key(self) -> None:
        self.assertEqual(self.names("pubkey-one"), {"laptop"})

    def test_search_by_endpoint(self) -> None:
        self.assertEqual(self.names("vpn.example.com"), {"laptop"})

    def test_search_by_allowed_ips(self) -> None:
        self.assertEqual(self.names("192.0.2.10"), {"laptop"})

    def test_search_by_description(self) -> None:
        self.assertEqual(self.names("field"), {"laptop"})
