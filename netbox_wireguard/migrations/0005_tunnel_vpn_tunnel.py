# SPDX-License-Identifier: AGPL-3.0-or-later
"""N6 (card 593): a WireGuard tunnel becomes the extension of a native vpn.Tunnel. Additive; prod's 20 rows are linked
by a data step, then the readers move and the duplicate fields go."""

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("netbox_wireguard", "0004_peer_failover_priority"),
        ("vpn", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="wireguardtunnel",
            name="vpn_tunnel",
            field=models.OneToOneField(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="wireguard",
                to="vpn.tunnel",
            ),
        ),
    ]
