from datetime import timedelta

from django.utils import timezone
from rest_framework.test import APITestCase

from bookings.models import Booking, Customer
from catalog.models import Service
from scheduling.models import StaffMember

from .test_helpers import make_business


class DepositPolicyApiTests(APITestCase):
    def setUp(self):
        self.biz, self.owner = make_business('salon-a')
        self.other_biz, self.other_owner = make_business('salon-b')

    def test_needs_login(self):
        self.assertEqual(self.client.get('/api/policy/').status_code, 403)

    def test_owner_reads_and_changes_own_policy(self):
        self.client.force_login(self.owner)
        self.assertEqual(self.client.get('/api/policy/').data['deposit_value'], 500)
        resp = self.client.patch('/api/policy/', {
            'deposit_type': 'percent', 'deposit_value': 30, 'late_cancel_rule': 'credit',
        }, format='json')
        self.assertEqual(resp.status_code, 200)
        self.biz.policy.refresh_from_db()
        self.assertEqual(self.biz.policy.deposit_for(2000), 600)
        # The other business is untouched
        self.other_biz.policy.refresh_from_db()
        self.assertEqual(self.other_biz.policy.deposit_type, 'fixed')

    def test_rejects_bad_values(self):
        self.client.force_login(self.owner)
        for body in [{'deposit_value': 0},
                     {'deposit_type': 'percent', 'deposit_value': 150},
                     {'cancel_window_hours': 1000}]:
            self.assertEqual(self.client.patch('/api/policy/', body, format='json').status_code, 400, body)

    def test_staff_role_can_read_but_not_change(self):
        _, staff_user = make_business('salon-c', role='staff')
        self.client.force_login(staff_user)
        self.assertEqual(self.client.get('/api/policy/').status_code, 200)
        self.assertEqual(self.client.patch('/api/policy/', {'deposit_value': 1}, format='json').status_code, 403)

    def test_existing_bookings_keep_their_snapshot(self):
        service = Service.objects.create(business=self.biz, name='Braids', duration_min=60, price=2000)
        staff = StaffMember.objects.create(business=self.biz, name='Wanjiru')
        customer = Customer.objects.create(business=self.biz, name='Amina', phone='254712345678')
        start = timezone.now() + timedelta(days=1)
        booking = Booking.objects.create(
            business=self.biz, service=service, staff=staff, customer=customer,
            start=start, end=start + timedelta(hours=1), blocked_until=start + timedelta(hours=1),
            total_price=2000, deposit_amount=500,
            status='confirmed', policy_snapshot=self.biz.policy.as_snapshot(),
        )
        self.client.force_login(self.owner)
        self.client.patch('/api/policy/', {'late_cancel_rule': 'credit', 'cancel_window_hours': 48}, format='json')
        booking.refresh_from_db()
        self.assertEqual(booking.policy_snapshot['late_cancel_rule'], 'forfeit')
        self.assertEqual(booking.policy_snapshot['cancel_window_hours'], 24)
