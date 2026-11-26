from datetime import datetime, time, timedelta

from django.db import IntegrityError
from django.test import TestCase
from django.utils import timezone

from accounts.models import User
from catalog.models import Service
from payments.models import Payment
from scheduling.models import StaffMember, WorkingHours
from tenants.models import Business, DepositPolicy
from tenants.test_helpers import make_business

from .models import Booking, CreditNote, Customer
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


class OwnerBookingTests(TestCase):
    """Dashboard list and the complete / no-show / cancel / mark-paid buttons."""

    def setUp(self):
        self.biz, self.owner = make_business('glam')
        self.other_biz, self.other_owner = make_business('rival')
        self.service = Service.objects.create(business=self.biz, name='Cut', duration_min=60, price=1500)
        self.staff = StaffMember.objects.create(business=self.biz, name='Amina')
        self.customer = Customer.objects.create(business=self.biz, name='Joy', phone='254711111111')
        self.client.force_login(self.owner)

    def make(self, hours_from_now, status='confirmed', paid=True, late_rule='forfeit'):
        start = timezone.now().replace(microsecond=0) + timedelta(hours=hours_from_now)
        booking = Booking.objects.create(
            business=self.biz, staff=self.staff, customer=self.customer, service=self.service,
            start=start, end=start + timedelta(hours=1), blocked_until=start + timedelta(hours=1),
            status=status, total_price=1500, deposit_amount=500,
            hold_expires_at=timezone.now() + timedelta(minutes=10) if status == 'pending_payment' else None,
            policy_snapshot={'cancel_window_hours': 24, 'late_cancel_rule': late_rule},
        )
        if paid:
            Payment.objects.create(business=self.biz, booking=booking, amount=500, status='success')
        return booking

    def post(self, booking, action, data=None):
        return self.client.post(f'/api/bookings/{booking.pk}/{action}/', data or {}, content_type='application/json')

    def test_list_for_today(self):
        self.make(0)
        self.make(0, status='expired', paid=False)  # hidden
        resp = self.client.get('/api/bookings/')
        self.assertEqual(resp.status_code, 200)
        rows = resp.json()['bookings']
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0]['paid'], rows[0]['balance_due']), (500, 1000))

    def test_lapsed_hold_is_expired_and_hidden_unless_asked(self):
        hold = self.make(0, status='pending_payment', paid=False)
        Booking.objects.filter(pk=hold.pk).update(hold_expires_at=timezone.now() - timedelta(minutes=1))
        self.assertEqual(self.client.get('/api/bookings/').json()['bookings'], [])
        hold.refresh_from_db()
        self.assertEqual(hold.status, 'expired')
        rows = self.client.get('/api/bookings/?include_expired=1').json()['bookings']
        self.assertEqual([r['status'] for r in rows], ['expired'])
        # A late Paybill payment can still be recorded
        self.assertEqual(self.post(hold, 'mark-paid', {'method': 'cash'}).json()['booking']['status'], 'confirmed')

    def test_staff_role_can_run_bookings(self):
        staff_user = User.objects.create_user('amina', password='x-pass-2026', business=self.biz, role='staff')
        self.client.force_login(staff_user)
        self.assertEqual(self.post(self.make(-2), 'complete').status_code, 200)

    def test_other_business_gets_404_everywhere(self):
        booking = self.make(-2)
        self.client.force_login(self.other_owner)
        self.assertEqual(self.client.get('/api/bookings/').json()['bookings'], [])
        for action in ['complete', 'no-show', 'cancel', 'mark-paid']:
            self.assertEqual(self.post(booking, action, {'method': 'cash'}).status_code, 404, action)
        booking.refresh_from_db()
        self.assertEqual(booking.status, 'confirmed')

    def test_complete(self):
        resp = self.post(self.make(-2), 'complete')
        self.assertEqual(resp.json()['booking']['status'], 'completed')
        self.assertIn('KES 1000', resp.json()['message'])

    def test_no_show_keeps_deposit_and_counts(self):
        resp = self.post(self.make(-1), 'no-show')
        self.assertEqual(resp.status_code, 200)
        self.customer.refresh_from_db()
        self.assertEqual(self.customer.no_show_count, 1)
        self.assertFalse(CreditNote.objects.exists())

    def test_no_show_not_before_start(self):
        self.assertEqual(self.post(self.make(3), 'no-show').status_code, 400)

    def test_early_cancel_gives_credit(self):
        self.post(self.make(48), 'cancel')
        self.assertEqual(self.customer.credit_balance(), 500)

    def test_late_cancel_follows_snapshot_not_current_policy(self):
        # The policy changed to "credit" after booking; the customer agreed to "forfeit".
        self.biz.policy.late_cancel_rule = 'credit'
        self.biz.policy.save()
        resp = self.post(self.make(2, late_rule='forfeit'), 'cancel')
        self.assertIn('kept', resp.json()['message'])
        self.assertEqual(self.customer.credit_balance(), 0)

    def test_late_cancel_with_credit_rule(self):
        self.post(self.make(2, late_rule='credit'), 'cancel')
        self.assertEqual(self.customer.credit_balance(), 500)

    def test_business_cancel_always_credits(self):
        self.post(self.make(2), 'cancel', {'by': 'business'})
        self.assertEqual(self.customer.credit_balance(), 500)

    def test_cancel_unpaid_hold_gives_nothing(self):
        self.post(self.make(48, status='pending_payment', paid=False), 'cancel')
        self.assertFalse(CreditNote.objects.exists())

    def test_mark_paid_confirms_and_receipt_used_once(self):
        first = self.make(5, status='pending_payment', paid=False)
        resp = self.post(first, 'mark-paid', {'method': 'paybill', 'mpesa_receipt': 'tkr9abc'})
        self.assertEqual(resp.json()['booking']['status'], 'confirmed')
        self.assertEqual(Payment.objects.get(booking=first).mpesa_receipt, 'TKR9ABC')

        second = self.make(8, status='pending_payment', paid=False)
        resp = self.post(second, 'mark-paid', {'method': 'paybill', 'mpesa_receipt': 'TKR9ABC'})
        self.assertEqual(resp.status_code, 400)

    def test_mark_paid_on_confirmed_is_400(self):
        self.assertEqual(self.post(self.make(5), 'mark-paid', {'method': 'cash'}).status_code, 400)
