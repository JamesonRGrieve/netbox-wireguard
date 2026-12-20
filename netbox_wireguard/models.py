# SPDX-License-Identifier: AGPL-3.0-or-later
"""Native WireGuard topology model — the **non-secret** half only.

Tunnel private keys and per-peer pre-shared keys live in OpenBao, never here. Each
non-secret WireGuard field is a real column → a zero-loss SoT for the intended topology,
which the ansible-tofu reconcilers read back 1:1.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, ClassVar

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.urls import reverse
from netbox.models import NetBoxModel
from vpn.choices import TunnelEncapsulationChoices

if TYPE_CHECKING:
    from django.db.models.manager import RelatedManager
    from utilities.querysets import RestrictedQuerySet

WIREGUARD = TunnelEncapsulationChoices.ENCAP_WIREGUARD


class WireGuardTunnel(NetBoxModel):
    """A WireGuard tunnel interface on exactly one host — a ``dcim.Device`` (e.g. OPNsense
    ``tun_wg0``) or a ``virtualization.VirtualMachine`` (e.g. a guest's ``wg-airvpn1``).

    Holds the non-secret tunnel shape: listen port, interface CIDR, the tunnel's own
    public key, MTU, resolvers. The private key lives in OpenBao, NOT here.

    N6 (card 593): it is the WireGuard extension of a native ``vpn.Tunnel`` (``vpn_tunnel``,
    encapsulation ``wireguard``). The link is optional until prod's rows are moved onto native
    tunnels and the readers follow; then ``name``, ``description`` and ``enabled`` give way to the
    tunnel's own name, description and status.
    """

    vpn_tunnel: models.OneToOneField[Any | None] = models.OneToOneField(
        "vpn.Tunnel",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="wireguard",
        help_text="The native NetBox tunnel this extends (N6); its encapsulation must be WireGuard.",
    )

    device: models.ForeignKey[Any | None] = models.ForeignKey(
        "dcim.Device", on_delete=models.CASCADE, null=True, blank=True, related_name="wg_tunnels"
    )
    virtual_machine: models.ForeignKey[Any | None] = models.ForeignKey(
        "virtualization.VirtualMachine",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="wg_tunnels",
    )
    device_id: int | None
    virtual_machine_id: int | None
    name: models.CharField[str] = models.CharField(max_length=64, help_text="Tunnel/interface name (e.g. tun_wg0).")
    listen_port: models.PositiveIntegerField[int | None] = models.PositiveIntegerField(null=True, blank=True)
    address: models.CharField[str] = models.CharField(
        max_length=64,
        blank=True,
        help_text="Tunnel interface CIDR (e.g. 172.20.20.254/24); blank if none.",
    )
    public_key: models.CharField[str] = models.CharField(
        max_length=128,
        blank=True,
        help_text="Tunnel public key (NON-secret; the private key lives in OpenBao).",
    )
    mtu: models.PositiveIntegerField[int | None] = models.PositiveIntegerField(null=True, blank=True)
    dns: models.CharField[str] = models.CharField(
        max_length=255,
        blank=True,
        help_text="Resolvers used while the tunnel is up, comma-separated (wg-quick DNS=); blank if none.",
    )
    description: models.CharField[str] = models.CharField(max_length=200, blank=True)
    enabled: models.BooleanField[bool] = models.BooleanField(default=True)
    assign_interface: models.BooleanField[bool] = models.BooleanField(
        default=False,
        help_text="Assign this tunnel as an OPNsense/pfSense interface (optN) so firewall/NAT rules can target it by name.",
    )
    interface_name: models.CharField[str] = models.CharField(
        max_length=64,
        blank=True,
        help_text="Interface description when assigned (e.g. WG_RW); the stable name rules reference. Required when assign_interface is set.",
    )
    wg_instance: models.PositiveSmallIntegerField[int | None] = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        help_text="WireGuard instance number → interface device wg<instance> (e.g. 0 → wg0). Required when assign_interface is set.",
    )

    if TYPE_CHECKING:
        peers: RelatedManager[WireGuardPeer, RestrictedQuerySet[WireGuardPeer]]

    class Meta:
        ordering: ClassVar[list[str]] = ["device", "virtual_machine", "name"]
        verbose_name = "WireGuard Tunnel"
        constraints: tuple[models.UniqueConstraint, models.UniqueConstraint, models.CheckConstraint] = (
            models.UniqueConstraint(fields=["device", "name"], name="netbox_wireguard_tunnel_device_name"),
            models.UniqueConstraint(fields=["virtual_machine", "name"], name="netbox_wireguard_tunnel_vm_name"),
            models.CheckConstraint(
                condition=Q(device__isnull=False, virtual_machine__isnull=True)
                | Q(device__isnull=True, virtual_machine__isnull=False),
                name="netbox_wireguard_tunnel_one_host",
            ),
        )

    @property
    def host(self) -> Any:
        """The tunnel's host — the device or the VM, whichever is set."""
        return self.device or self.virtual_machine

    def clean(self) -> None:
        super().clean()
        if bool(self.device_id) == bool(self.virtual_machine_id):
            raise ValidationError("Set exactly one of device or virtual_machine as the host.")
        tunnel: Any = getattr(self, "vpn_tunnel", None)
        if tunnel is not None and tunnel.encapsulation != WIREGUARD:
            raise ValidationError({"vpn_tunnel": "The native tunnel's encapsulation must be WireGuard."})
        if self.assign_interface:
            missing = [f for f in ("interface_name", "wg_instance") if not getattr(self, f) and getattr(self, f) != 0]
            if missing:
                raise ValidationError({f: "Required when assign_interface is set." for f in missing})

    def __str__(self) -> str:
        return f"{self.host}: {self.name}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_wireguard:wireguardtunnel", args=[self.pk])


class WireGuardPeer(NetBoxModel):
    """A peer of a :class:`WireGuardTunnel` — the non-secret peer shape.

    Holds the peer's public key, endpoint, allowed-IPs, and keepalive. The pre-shared
    key (if any) lives in OpenBao; ``has_preshared_key`` is a flag only — it records
    *that* a PSK exists so reconcilers know to fetch one, never the value itself.
    """

    tunnel: models.ForeignKey[WireGuardTunnel] = models.ForeignKey(
        WireGuardTunnel, on_delete=models.CASCADE, related_name="peers"
    )
    tunnel_id: int
    name: models.CharField[str] = models.CharField(
        max_length=128, help_text="Peer description (e.g. JamesGrieveDesktop)."
    )
    public_key: models.CharField[str] = models.CharField(max_length=128)
    endpoint: models.CharField[str] = models.CharField(
        max_length=255,
        blank=True,
        help_text="Peer endpoint host/FQDN; blank for roadwarrior peers with no fixed endpoint.",
    )
    endpoint_port: models.PositiveIntegerField[int | None] = models.PositiveIntegerField(null=True, blank=True)
    allowed_ips: models.TextField[str] = models.TextField(
        blank=True,
        help_text="Allowed CIDRs, one per line or comma-separated.",
    )
    persistent_keepalive: models.PositiveIntegerField[int | None] = models.PositiveIntegerField(null=True, blank=True)
    has_preshared_key: models.BooleanField[bool] = models.BooleanField(
        default=False,
        help_text="Flag only: a PSK exists for this peer (the value lives in OpenBao, NOT here).",
    )
    failover_priority: models.PositiveSmallIntegerField[int | None] = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        help_text=(
            "Failover order among this tunnel's alternative peers (lowest = preferred). "
            "Peers carrying a priority are mutually exclusive: the host runs one at a time "
            "and moves to the next when the active one stops handshaking. Blank = always-on peer."
        ),
    )
    description: models.CharField[str] = models.CharField(max_length=200, blank=True)
    enabled: models.BooleanField[bool] = models.BooleanField(default=True)

    class Meta:
        ordering: ClassVar[list[str]] = ["tunnel", "failover_priority", "name"]
        verbose_name = "WireGuard Peer"
        constraints: tuple[models.UniqueConstraint, ...] = (
            models.UniqueConstraint(fields=["tunnel", "name"], name="netbox_wireguard_peer_tunnel_name"),
            models.UniqueConstraint(
                fields=["tunnel", "failover_priority"],
                condition=models.Q(failover_priority__isnull=False),
                name="netbox_wireguard_peer_tunnel_failover_priority",
            ),
        )

    def __str__(self) -> str:
        return f"{self.tunnel}: {self.name}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_wireguard:wireguardpeer", args=[self.pk])
