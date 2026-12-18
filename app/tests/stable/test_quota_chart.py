import json
from datetime import timedelta
from decimal import Decimal

import pytest
from django.test import override_settings
from django.urls import reverse
from django.utils.timezone import now
from django_scopes import scope

from eventyay.base.models import Checkin, Order, OrderPosition, Product, Quota


@override_settings(SITE_URL='https://testserver')
@pytest.mark.parametrize(
    ('size', 'paid', 'pending', 'exited', 'expected'),
    [
        (120, 0, 0, False, {'available': 120}),
        (400, 10, 1, False, {'paid': 10, 'pending': 1, 'available': 389}),
        (None, 0, 0, False, {}),
        (None, 1, 0, False, {'paid': 1}),
        (1, 2, 0, False, {'paid': 2}),
        (0, 0, 0, False, {}),
        (5, 2, 0, True, {'orders': 1, 'available': 4}),
    ],
)
def test_quota_chart(organizer_client, event, size, paid, pending, exited, expected):
    with scope(organizer=event.organizer, event=event):
        product = Product.objects.create(event=event, name='Ticket', default_price=Decimal('10.00'))
        quota = Quota.objects.create(event=event, name='Tickets', size=size, release_after_exit=exited)
        quota.products.add(product)
        for status, count in ((Order.STATUS_PAID, paid), (Order.STATUS_PENDING, pending)):
            if not count:
                continue
            order = Order.objects.create(
                event=event,
                status=status,
                datetime=now(),
                expires=now() + timedelta(days=1),
                total=product.default_price * count,
                locale='en',
            )
            for index in range(count):
                position = OrderPosition.objects.create(order=order, product=product, price=product.default_price)
                if exited and index == 0 and status == Order.STATUS_PAID:
                    checkin_list = event.checkin_lists.create(name='Entry', allow_entry_after_exit=False)
                    position.checkins.create(
                        list=checkin_list, type=Checkin.TYPE_ENTRY, datetime=now() - timedelta(minutes=5)
                    )
                    position.checkins.create(list=checkin_list, type=Checkin.TYPE_EXIT, datetime=now())

    url = reverse(
        'control:event.products.quotas.show',
        kwargs={'organizer': event.organizer.slug, 'event': event.slug, 'quota': quota.pk},
    )
    response = organizer_client.get(url)
    assert response.status_code == 200
    if expected:
        rows = json.loads(response.context['quota_chart_data'])
        assert {row['category']: row['value'] for row in rows} == expected
    else:
        assert b'Nothing sold or reserved yet' in response.content
        assert b'id="quota_chart"' not in response.content
