# SPDX-License-Identifier: AGPL-3.0-or-later

from __future__ import annotations

from typing import TYPE_CHECKING

from netbox.views import generic

from . import filtersets, forms, models, tables

if TYPE_CHECKING:
    from django.db.models import QuerySet


class WireGuardTunnelView(generic.ObjectView):
    queryset: QuerySet[models.WireGuardTunnel] = models.WireGuardTunnel.objects.all()


class WireGuardTunnelListView(generic.ObjectListView):
    queryset: QuerySet[models.WireGuardTunnel] = models.WireGuardTunnel.objects.all()
    table = tables.WireGuardTunnelTable
    filterset = filtersets.WireGuardTunnelFilterSet
    filterset_form = forms.WireGuardTunnelFilterForm


class WireGuardTunnelEditView(generic.ObjectEditView):
    queryset: QuerySet[models.WireGuardTunnel] = models.WireGuardTunnel.objects.all()
    form = forms.WireGuardTunnelForm


class WireGuardTunnelDeleteView(generic.ObjectDeleteView):
    queryset: QuerySet[models.WireGuardTunnel] = models.WireGuardTunnel.objects.all()


class WireGuardTunnelBulkDeleteView(generic.BulkDeleteView):
    queryset: QuerySet[models.WireGuardTunnel] = models.WireGuardTunnel.objects.all()
    table = tables.WireGuardTunnelTable


class WireGuardPeerView(generic.ObjectView):
    queryset: QuerySet[models.WireGuardPeer] = models.WireGuardPeer.objects.all()


class WireGuardPeerListView(generic.ObjectListView):
    queryset: QuerySet[models.WireGuardPeer] = models.WireGuardPeer.objects.all()
    table = tables.WireGuardPeerTable
    filterset = filtersets.WireGuardPeerFilterSet
    filterset_form = forms.WireGuardPeerFilterForm


class WireGuardPeerEditView(generic.ObjectEditView):
    queryset: QuerySet[models.WireGuardPeer] = models.WireGuardPeer.objects.all()
    form = forms.WireGuardPeerForm


class WireGuardPeerDeleteView(generic.ObjectDeleteView):
    queryset: QuerySet[models.WireGuardPeer] = models.WireGuardPeer.objects.all()


class WireGuardPeerBulkDeleteView(generic.BulkDeleteView):
    queryset: QuerySet[models.WireGuardPeer] = models.WireGuardPeer.objects.all()
    table = tables.WireGuardPeerTable
