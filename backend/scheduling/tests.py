from datetime import datetime, time, timedelta

from django.utils import timezone
from rest_framework.test import APITestCase

from bookings.models import Booking, Customer
from catalog.models import Service
from tenants.test_helpers import make_business

from .models import StaffMember, WorkingHours
from .slots import free_starts


def next_monday():
    today = timezone.localdate()
    return today + timedelta(days=(7 - today.weekday()) % 7 or 7)


class StaffApiTests(APITestCase):
    def setUp(self):
        self.biz_a, self.owner_a = make_business('salon-a')
        self.biz_b, self.owner_b = make_business('salon-b')
        self.service_a = Service.objects.create(business=self.biz_a, name='Cornrows', duration_min=120, price=1500)
        self.service_b = Service.objects.create(business=self.biz_b, name='Nails', duration_min=60, price=1000)
        self.staff_a = StaffMember.objects.create(business=self.biz_a, name='Amina')
        self.hours_a = WorkingHours.objects.create(staff=self.staff_a, weekday=0, start_time=time(8), end_time=time(17))

    def test_create_staff_with_services(self):
        self.client.force_login(self.owner_a)
        resp = self.client.post('/api/staff/', {'name': 'Akinyi', 'services': [self.service_a.id]}, format='json')
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(resp.data['services'], [self.service_a.id])

    def test_cannot_attach_other_business_service(self):
        self.client.force_login(self.owner_a)
        resp = self.client.post('/api/staff/', {'name': 'Akinyi', 'services': [self.service_b.id]}, format='json')
        self.assertEqual(resp.status_code, 400)

    def test_other_business_gets_404_on_staff_and_hours(self):
        self.client.force_login(self.owner_b)
        self.assertEqual(self.client.get(f'/api/staff/{self.staff_a.pk}/').status_code, 404)
        self.assertEqual(self.client.get(f'/api/staff/{self.staff_a.pk}/hours/').status_code, 404)
        resp = self.client.post(f'/api/staff/{self.staff_a.pk}/hours/',
                                {'weekday': 1, 'start_time': '08:00', 'end_time': '12:00'}, format='json')
        self.assertEqual(resp.status_code, 404)
        self.assertEqual(self.client.delete(f'/api/hours/{self.hours_a.pk}/').status_code, 404)
        self.assertTrue(WorkingHours.objects.filter(pk=self.hours_a.pk).exists())

    def test_add_hours_and_reject_end_before_start(self):
        self.client.force_login(self.owner_a)
        url = f'/api/staff/{self.staff_a.pk}/hours/'
        ok = self.client.post(url, {'weekday': 1, 'start_time': '08:00', 'end_time': '12:00'}, format='json')
        self.assertEqual(ok.status_code, 201)
        bad = self.client.post(url, {'weekday': 1, 'start_time': '12:00', 'end_time': '08:00'}, format='json')
        self.assertEqual(bad.status_code, 400)


class SlotTests(APITestCase):
    def setUp(self):
        self.biz, _ = make_business('salon')
        # 60 minutes plus 15 minutes clean-up
        self.service = Service.objects.create(business=self.biz, name='Cut', duration_min=60, price=1000, buffer_min=15)
        self.staff = StaffMember.objects.create(business=self.biz, name='Amina')
        self.staff.services.add(self.service)
        WorkingHours.objects.create(staff=self.staff, weekday=0, start_time=time(9), end_time=time(12))
        self.customer = Customer.objects.create(business=self.biz, name='Joy', phone='254711111111')
        self.day = next_monday()

    def at(self, hour, minute=0):
        return datetime.combine(self.day, time(hour, minute), tzinfo=timezone.get_current_timezone())

    def book(self, start, status='confirmed', hold_expires_at=None):
        end = start + timedelta(minutes=60)
        Booking.objects.create(
            business=self.biz, staff=self.staff, customer=self.customer, service=self.service,
            start=start, end=end, blocked_until=end + timedelta(minutes=15), status=status,
            total_price=1000, deposit_amount=500, hold_expires_at=hold_expires_at,
        )

    def times(self):
        return [s.strftime('%H:%M') for s in free_starts(self.staff, self.service, self.day)]

    def test_empty_day_fills_half_hour_grid(self):
        # Last start is 11:00 because the appointment must end by 12:00.
        self.assertEqual(self.times(), ['09:00', '09:30', '10:00', '10:30', '11:00'])

    def test_booking_and_its_buffer_are_blocked(self):
        self.book(self.at(9))  # busy 09:00 to 10:15 including clean-up
        self.assertEqual(self.times(), ['10:30', '11:00'])

    def test_new_slot_buffer_cannot_run_into_next_booking(self):
        self.book(self.at(11))
        # 10:00 would end 11:00 but its clean-up runs to 11:15, so it is not offered.
        self.assertEqual(self.times(), ['09:00', '09:30'])

    def test_expired_hold_is_free_live_hold_is_not(self):
        self.book(self.at(9), status='pending_payment', hold_expires_at=timezone.now() - timedelta(minutes=1))
        self.assertIn('09:00', self.times())
        self.book(self.at(11), status='pending_payment', hold_expires_at=timezone.now() + timedelta(minutes=5))
        self.assertNotIn('11:00', self.times())

    def test_day_off_has_no_slots(self):
        self.assertEqual(free_starts(self.staff, self.service, self.day + timedelta(days=1)), [])

    def test_past_times_are_hidden(self):
        now = self.at(10, 15)
        times = [s.strftime('%H:%M') for s in free_starts(self.staff, self.service, self.day, now=now)]
        self.assertEqual(times, ['10:30', '11:00'])
