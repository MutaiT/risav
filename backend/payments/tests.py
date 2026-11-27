"""Booking + M-Pesa flow. Safaricom is never called: DarajaClient methods are mocked."""

import base64
import itertools
from datetime import datetime, time, timedelta
from unittest.mock import MagicMock, patch

from django.core.cache import cache
from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APITestCase

from accounts.models import User
from bookings.models import Booking, CreditNote, Customer
from catalog.models import Service
from scheduling.models import StaffMember, WorkingHours
from tenants.test_helpers import make_business

from .daraja import DarajaClient, DarajaError
from .models import Payment

DARAJA_SETTINGS = dict(
    DARAJA_CONSUMER_KEY='key', DARAJA_CONSUMER_SECRET='secret', DARAJA_PASSKEY='passkey',
    DARAJA_SHORTCODE='174379', DARAJA_ENV='sandbox', PUBLIC_BASE_URL='https://tunnel.example',
)
SAFARICOM = '254708374149'
AIRTEL = '254733123456'


def fake_response(status, data):
    resp = MagicMock(status_code=status)
    resp.json.return_value = data
    return resp


@override_settings(**DARAJA_SETTINGS)
class DarajaClientTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.client_ = DarajaClient.from_settings()

    @patch('payments.daraja.requests.get')
    @patch('payments.daraja.requests.post')
    def test_push_sends_password_and_caches_token(self, post, get):
        get.return_value = fake_response(200, {'access_token': 'tok', 'expires_in': '3599'})
        post.return_value = fake_response(200, {'ResponseCode': '0', 'CheckoutRequestID': 'ws_CO_1'})

        self.assertEqual(self.client_.stk_push(SAFARICOM, 500, 'BK-0001', 'https://x/cb/'), 'ws_CO_1')
        self.client_.stk_push(SAFARICOM, 500, 'BK-0001', 'https://x/cb/')

        self.assertEqual(get.call_count, 1)  # second push reused the cached token
        body = post.call_args.kwargs['json']
        expected = base64.b64encode(f'174379passkey{body["Timestamp"]}'.encode()).decode()
        self.assertEqual(body['Password'], expected)
        self.assertEqual(body['TransactionType'], 'CustomerPayBillOnline')
        self.assertEqual(body['Amount'], 500)

    @patch('payments.daraja.requests.get')
    @patch('payments.daraja.requests.post')
    def test_push_error_raises(self, post, get):
        get.return_value = fake_response(200, {'access_token': 'tok'})
        post.return_value = fake_response(400, {'errorCode': '400.002.02', 'errorMessage': 'Bad Request - Invalid PhoneNumber'})
        with self.assertRaisesMessage(DarajaError, 'Invalid PhoneNumber'):
            self.client_.stk_push('254700000000', 500, 'BK-0001', 'https://x/cb/')

    @patch('payments.daraja.requests.get')
    @patch('payments.daraja.requests.post')
    def test_query_while_processing_returns_none(self, post, get):
        get.return_value = fake_response(200, {'access_token': 'tok'})
        post.return_value = fake_response(500, {'errorCode': '500.001.1001', 'errorMessage': 'The transaction is being processed'})
        self.assertIsNone(self.client_.stk_query('ws_CO_1'))
        # Seen in the real sandbox on 26 Nov: "still processing" sent as result code 4999
        post.return_value = fake_response(200, {'ResponseCode': '0', 'ResultCode': '4999',
                                                'ResultDesc': 'The transaction is still under processing'})
        self.assertIsNone(self.client_.stk_query('ws_CO_1'))
        post.return_value = fake_response(200, {'ResponseCode': '0', 'ResultCode': '1032', 'ResultDesc': 'Request cancelled by user'})
        self.assertEqual(self.client_.stk_query('ws_CO_1'), (1032, 'Request cancelled by user'))

    @override_settings(DARAJA_CONSUMER_KEY='')
    def test_missing_keys_is_a_clear_error(self):
        with self.assertRaisesMessage(DarajaError, 'keys missing'):
            DarajaClient.from_settings()


@override_settings(**DARAJA_SETTINGS)
class BookingFlowTests(APITestCase):
    def setUp(self):
        self.biz, _ = make_business('glam')  # default policy: KES 500 fixed deposit
        self.service = Service.objects.create(business=self.biz, name='Cut', duration_min=60, price=1500, buffer_min=15)
        self.staff = StaffMember.objects.create(business=self.biz, name='Amina')
        self.staff.services.add(self.service)
        today = timezone.localdate()
        self.day = today + timedelta(days=(7 - today.weekday()) % 7 or 7)  # next Monday
        WorkingHours.objects.create(staff=self.staff, weekday=0, start_time=time(9), end_time=time(17))
        self.start = datetime.combine(self.day, time(10), tzinfo=timezone.get_current_timezone())

        # Safaricom gives every prompt its own CheckoutRequestID: ws_CO_1, ws_CO_2, ...
        ids = itertools.count(1)
        push = patch.object(DarajaClient, 'stk_push', side_effect=lambda *a, **kw: f'ws_CO_{next(ids)}')
        query = patch.object(DarajaClient, 'stk_query', return_value=(0, 'The service request is processed successfully.'))
        self.stk_push = push.start()
        self.stk_query = query.start()
        self.addCleanup(push.stop)
        self.addCleanup(query.stop)

    def book(self, phone='0708 374 149', start=None):
        return self.client.post('/api/public/glam/bookings/', {
            'service': self.service.id, 'staff': self.staff.id,
            'start': (start or self.start).isoformat(), 'name': 'Joy', 'phone': phone,
        }, format='json')

    def callback(self, payment, result_code=0, amount=500, receipt='TKR123ABC', checkout_id=None, token=None):
        body = {'Body': {'stkCallback': {
            'MerchantRequestID': 'm1', 'CheckoutRequestID': checkout_id or payment.checkout_request_id,
            'ResultCode': result_code, 'ResultDesc': 'done',
        }}}
        if result_code == 0:
            body['Body']['stkCallback']['CallbackMetadata'] = {'Item': [
                {'Name': 'Amount', 'Value': amount}, {'Name': 'MpesaReceiptNumber', 'Value': receipt},
                {'Name': 'PhoneNumber', 'Value': int(SAFARICOM)},
            ]}
        return self.client.post(f'/api/payments/callback/{token or payment.callback_token}/', body, format='json')

    # --- Creating the booking ---

    def test_booking_holds_slot_and_sends_prompt(self):
        resp = self.book()
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(resp.data['status'], 'pending_payment')
        self.assertEqual(resp.data['deposit'], 500)
        self.assertGreater(resp.data['seconds_left'], 9 * 60)

        booking = Booking.objects.get()
        self.assertEqual(booking.customer.phone, SAFARICOM)  # normalised
        self.assertEqual(booking.policy_snapshot['deposit_value'], 500)
        payment = Payment.objects.get()
        self.assertEqual(payment.checkout_request_id, 'ws_CO_1')
        phone, amount, ref, url = self.stk_push.call_args.args
        self.assertEqual((phone, amount, ref), (SAFARICOM, 500, booking.code))
        self.assertEqual(url, f'https://tunnel.example/api/payments/callback/{payment.callback_token}/')

    def test_taken_slot_is_409(self):
        self.book()
        resp = self.book(phone='0711 111 111', start=self.start + timedelta(minutes=30))
        self.assertEqual(resp.status_code, 409)
        self.assertEqual(Booking.objects.count(), 1)

    def test_lapsed_hold_is_replaced(self):
        self.book()
        Booking.objects.update(hold_expires_at=timezone.now() - timedelta(minutes=1))
        resp = self.book(phone='0711 111 111')  # same start time
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(sorted(Booking.objects.values_list('status', flat=True)), ['expired', 'pending_payment'])

    def test_time_outside_working_hours_is_400(self):
        resp = self.book(start=self.start.replace(hour=20))
        self.assertEqual(resp.status_code, 400)

    def test_airtel_number_gets_paybill_not_prompt(self):
        resp = self.book(phone='0733 123 456')
        self.assertEqual(resp.status_code, 201)
        self.assertIsNone(resp.data['payment'])
        self.assertEqual(resp.data['paybill']['account'], resp.data['code'])
        self.stk_push.assert_not_called()

    def test_daraja_failure_keeps_hold_and_explains(self):
        self.stk_push.side_effect = DarajaError('Could not reach M-Pesa. Try again.')
        resp = self.book()
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(resp.data['payment'], {'status': 'failed', 'message': 'Could not reach M-Pesa. Try again.'})
        self.assertEqual(resp.data['status'], 'pending_payment')

    # --- Callback ---

    def test_paid_callback_confirms_once(self):
        self.book()
        payment = Payment.objects.get()
        self.assertEqual(self.callback(payment).status_code, 200)
        self.assertEqual(self.callback(payment).status_code, 200)  # Safaricom sent it twice

        payment.refresh_from_db()
        self.assertEqual((payment.status, payment.mpesa_receipt), ('success', 'TKR123ABC'))
        self.assertEqual(Booking.objects.get().status, 'confirmed')
        self.stk_query.assert_called_with(payment.checkout_request_id)  # double-checked with Safaricom

    def test_unknown_token_still_200_and_changes_nothing(self):
        self.book()
        payment = Payment.objects.get()
        self.assertEqual(self.callback(payment, token='made-up').status_code, 200)
        self.assertEqual(Booking.objects.get().status, 'pending_payment')

    def test_wrong_amount_or_checkout_id_is_ignored(self):
        self.book()
        payment = Payment.objects.get()
        self.callback(payment, amount=1)
        self.callback(payment, checkout_id='ws_CO_other')
        self.assertEqual(Booking.objects.get().status, 'pending_payment')

    def test_forged_success_not_confirmed_when_query_disagrees(self):
        self.stk_query.return_value = (1032, 'Request cancelled by user')
        self.book()
        self.callback(Payment.objects.get())
        self.assertEqual(Booking.objects.get().status, 'pending_payment')

    def test_cancelled_prompt_marks_payment_failed_keeps_hold(self):
        self.book()
        self.callback(Payment.objects.get(), result_code=1032)
        self.assertEqual(Payment.objects.get().result_desc, 'The M-Pesa prompt was cancelled.')
        self.assertEqual(Booking.objects.get().status, 'pending_payment')

    def test_paid_after_slot_was_taken_becomes_credit(self):
        self.book()
        first = Booking.objects.get()
        Booking.objects.update(hold_expires_at=timezone.now() - timedelta(minutes=1))
        self.book(phone='0711 111 111')  # someone else takes the freed slot
        Booking.objects.exclude(pk=first.pk).update(status='confirmed')

        self.callback(Payment.objects.get(booking=first))
        first.refresh_from_db()
        self.assertEqual(first.status, 'expired')
        self.assertEqual(CreditNote.objects.get().amount, 500)

    # --- Credit from an earlier cancellation ---

    def give_credit(self, amount, phone=SAFARICOM):
        customer, _ = Customer.objects.get_or_create(business=self.biz, phone=phone, defaults={'name': 'Joy'})
        return CreditNote.objects.create(business=self.biz, customer=customer, amount=amount)

    def test_credit_covering_the_deposit_confirms_without_a_prompt(self):
        note = self.give_credit(500)
        resp = self.book()
        self.assertEqual(resp.status_code, 201)
        self.assertEqual((resp.data['status'], resp.data['credit_applied'], resp.data['due_now']), ('confirmed', 500, 0))
        self.stk_push.assert_not_called()
        note.refresh_from_db()
        self.assertEqual(note.used_on, Booking.objects.get())

    def test_part_credit_prompts_for_the_rest(self):
        self.give_credit(200)
        resp = self.book()
        self.assertEqual((resp.data['status'], resp.data['due_now']), ('pending_payment', 300))
        self.assertEqual(self.stk_push.call_args.args[1], 300)

        self.callback(Payment.objects.get(), amount=300)
        booking = Booking.objects.get()
        self.assertEqual(booking.status, 'confirmed')
        self.assertEqual(booking.balance_due, 1000)  # 1500 price - 500 deposit (200 credit + 300 M-Pesa)

    def test_bigger_credit_is_split_and_the_rest_kept(self):
        self.give_credit(800)
        self.book()
        notes = sorted((n.amount, n.used_on is None) for n in CreditNote.objects.all())
        self.assertEqual(notes, [(300, True), (500, False)])

    def test_lapsed_hold_gives_credit_back(self):
        note = self.give_credit(200)
        ref = self.book().data['ref']
        self.stk_query.return_value = None
        Booking.objects.update(hold_expires_at=timezone.now() - timedelta(seconds=1))
        self.assertEqual(self.client.get(f'/api/public/bookings/{ref}/status/').data['status'], 'expired')
        note.refresh_from_db()
        self.assertIsNone(note.used_on)
        self.assertEqual(Booking.objects.get().credit_applied, 0)

    def test_credit_from_another_business_is_not_used(self):
        other, _ = make_business('other')
        customer = Customer.objects.create(business=other, name='Joy', phone=SAFARICOM)
        CreditNote.objects.create(business=other, customer=customer, amount=500)
        self.assertEqual(self.book().data['due_now'], 500)

    def test_cancelling_a_credit_booking_returns_paid_and_credit(self):
        self.give_credit(200)
        self.book()
        self.callback(Payment.objects.get(), amount=300)
        booking = Booking.objects.get()
        self.client.force_login(User.objects.get(business=self.biz))
        resp = self.client.post(f'/api/bookings/{booking.pk}/cancel/', {'by': 'business'}, format='json')
        self.assertEqual(resp.status_code, 200)
        # The new credit is the whole deposit: 300 by M-Pesa plus the 200 credit it used
        self.assertEqual(CreditNote.objects.filter(used_on__isnull=True).get().amount, 500)

    # --- Status poll and retry ---

    def test_status_asks_daraja_when_callback_is_late(self):
        ref = self.book().data['ref']
        Payment.objects.update(created_at=timezone.now() - timedelta(minutes=1),
                               updated_at=timezone.now() - timedelta(minutes=1))
        resp = self.client.get(f'/api/public/bookings/{ref}/status/')
        self.assertEqual(resp.data['status'], 'confirmed')

    def test_status_shows_expired_after_hold(self):
        ref = self.book().data['ref']
        self.stk_query.return_value = None  # customer never answered
        Booking.objects.update(hold_expires_at=timezone.now() - timedelta(seconds=1))
        self.assertEqual(self.client.get(f'/api/public/bookings/{ref}/status/').data['status'], 'expired')

    def test_unknown_ref_is_404(self):
        self.assertEqual(self.client.get('/api/public/bookings/nope/status/').status_code, 404)

    def test_retry_waits_then_sends_new_prompt(self):
        ref = self.book().data['ref']
        resp = self.client.post(f'/api/public/bookings/{ref}/retry/', {}, format='json')
        self.assertEqual(resp.status_code, 409)  # first prompt is too recent

        self.stk_query.return_value = (1032, 'Request cancelled by user')
        Payment.objects.update(created_at=timezone.now() - timedelta(minutes=1))
        resp = self.client.post(f'/api/public/bookings/{ref}/retry/', {'phone': '0722 000 000'}, format='json')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(Payment.objects.count(), 2)
        self.assertEqual(Payment.objects.first().phone, '254722000000')

    def test_retry_rejects_airtel(self):
        ref = self.book().data['ref']
        Payment.objects.update(status='failed')
        resp = self.client.post(f'/api/public/bookings/{ref}/retry/', {'phone': '0733 123 456'}, format='json')
        self.assertEqual(resp.status_code, 400)
