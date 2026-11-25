from datetime import datetime, time, timedelta

from django.db import IntegrityError
from django.test import TestCase
from django.utils import timezone

from catalog.models import Service
from scheduling.models import StaffMember, WorkingHours
from tenants.models import Business, DepositPolicy
from tenants.test_helpers import make_business

from .models import Booking, Customer
from .phone import can_receive_stk, normalize_phone


class PhoneTests(TestCase):
    def test_formats_normalise(self):
        for raw in ['0712345678', '0712 345 678', '+254712345678', '254712345678', '712345678']:
            self.assertEqual(normalize_phone(raw), '254712345678')
        self.assertEqual(normalize_phone('0110123456'), '254110123456')

    def test_rejects_non_kenyan(self):
        for raw in ['', '12345', '0612345678', '+255712345678']:
            with self.assertRaises(ValueError):
                normalize_phone(raw)

    def test_airtel_flagged(self):
        self.assertTrue(can_receive_stk('254712345678'))
        self.assertFalse(can_receive_stk('254733123456'))   # Airtel
        self.assertFalse(can_receive_stk('254100123456'))   # Airtel 010x


class BookingRulesTests(TestCase):
    def setUp(self):
        self.biz = Business.objects.create(name='Test', slug='test', phone='254712345678')
        DepositPolicy.objects.create(business=self.biz)
        self.service = Service.objects.create(business=self.biz, name='Cut', duration_min=60, price=1000, buffer_min=15)
        self.staff = StaffMember.objects.create(business=self.biz, name='Amina')
        self.customer = Customer.objects.create(business=self.biz, name='Joy', phone='254711111111')
        self.start = timezone.now().replace(microsecond=0) + timedelta(days=1)

    def make(self, start, status='confirmed', hold_expires_at=None):
        end = start + timedelta(minutes=60)
        return Booking.objects.create(
            business=self.biz, staff=self.staff, customer=self.customer, service=self.service,
            start=start, end=end, blocked_until=end + timedelta(minutes=15), status=status,
            total_price=1000, deposit_amount=500, hold_expires_at=hold_expires_at,
        )

    def test_overlap_detected_including_buffer(self):
        self.make(self.start)
        # Starts during the 15-minute buffer after the first booking
        new_start = self.start + timedelta(minutes=70)
        clash = Booking.objects.overlapping(self.staff, new_start, new_start + timedelta(minutes=75))
        self.assertTrue(clash.exists())
        # Starts after the buffer: free
        later = self.start + timedelta(minutes=75)
        self.assertFalse(Booking.objects.overlapping(self.staff, later, later + timedelta(minutes=75)).exists())

    def test_expired_hold_frees_slot(self):
        self.make(self.start, status='pending_payment', hold_expires_at=timezone.now() - timedelta(minutes=1))
        self.assertFalse(Booking.objects.overlapping(self.staff, self.start, self.start + timedelta(hours=1)).exists())

    def test_live_hold_blocks_slot(self):
        self.make(self.start, status='pending_payment', hold_expires_at=timezone.now() + timedelta(minutes=5))
        self.assertTrue(Booking.objects.overlapping(self.staff, self.start, self.start + timedelta(hours=1)).exists())

    def test_database_blocks_same_start(self):
        self.make(self.start)
        with self.assertRaises(IntegrityError):
            self.make(self.start)

    def test_cancelled_booking_does_not_block_same_start(self):
        self.make(self.start, status='cancelled')
        self.make(self.start)  # no error

    def test_code_and_deposit(self):
        b = self.make(self.start)
        self.assertEqual(b.code, f'BK-{b.pk:04d}')
        self.assertEqual(self.service.deposit_amount(), 500)
        self.assertEqual(b.balance_due, 500)


class PublicApiTests(TestCase):
    """The booking page endpoints: no login needed."""

    def setUp(self):
        self.biz, _ = make_business('glam')
        self.service = Service.objects.create(business=self.biz, name='Cut', duration_min=60, price=1000)
        Service.objects.create(business=self.biz, name='Old', duration_min=60, price=1000, is_active=False)
        self.amina = StaffMember.objects.create(business=self.biz, name='Amina')
        self.zawadi = StaffMember.objects.create(business=self.biz, name='Zawadi')
        for member in [self.amina, self.zawadi]:
            member.services.add(self.service)
            WorkingHours.objects.create(staff=member, weekday=0, start_time=time(9), end_time=time(11))
        today = timezone.localdate()
        self.monday = today + timedelta(days=(7 - today.weekday()) % 7 or 7)

    def slots(self, **params):
        return self.client.get('/api/public/glam/slots/', {'service': self.service.id,
                                                           'date': self.monday.isoformat(), **params})

    def test_business_page_lists_active_services_only(self):
        resp = self.client.get('/api/public/glam/')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual([s['name'] for s in resp.json()['services']], ['Cut'])
        self.assertEqual(len(resp.json()['staff']), 2)

    def test_inactive_or_unknown_business_is_404(self):
        self.assertEqual(self.client.get('/api/public/nope/').status_code, 404)
        self.biz.is_active = False
        self.biz.save()
        self.assertEqual(self.client.get('/api/public/glam/').status_code, 404)

    def test_anyone_slots_fall_back_to_second_staff(self):
        tz = timezone.get_current_timezone()
        start = datetime.combine(self.monday, datetime.min.time(), tzinfo=tz).replace(hour=9)
        customer = Customer.objects.create(business=self.biz, name='Joy', phone='254711111111')
        Booking.objects.create(
            business=self.biz, staff=self.amina, customer=customer, service=self.service,
            start=start, end=start + timedelta(hours=1), blocked_until=start + timedelta(hours=1),
            status='confirmed', total_price=1000, deposit_amount=500,
        )
        slots = {s['time']: s['staff'] for s in self.slots().json()['slots']}
        self.assertEqual(slots['09:00'], self.zawadi.id)   # Amina is busy, Zawadi is free
        self.assertEqual(slots['10:00'], self.amina.id)    # both free: first by name

    def test_one_staff_member(self):
        times = [s['time'] for s in self.slots(staff=self.zawadi.id).json()['slots']]
        self.assertEqual(times, ['09:00', '09:30', '10:00'])

    def test_bad_query_is_400_not_500(self):
        self.assertEqual(self.slots(service='abc').status_code, 400)
        self.assertEqual(self.slots(date='2020-01-01').status_code, 400)

    def test_other_business_service_is_404(self):
        other, _ = make_business('other')
        theirs = Service.objects.create(business=other, name='X', duration_min=30, price=100)
        self.assertEqual(self.slots(service=theirs.id).status_code, 404)
