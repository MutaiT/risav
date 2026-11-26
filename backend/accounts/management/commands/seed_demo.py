"""python manage.py seed_demo

Creates a demo business you can log in to: username demo, password demo-pass-2026.
Safe to run again: it deletes and recreates the demo business.
"""

from datetime import datetime, time, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from bookings.models import Booking, Customer
from catalog.models import Service
from payments.models import Payment
from scheduling.models import StaffMember, WorkingHours
from tenants.models import Business, DepositPolicy

DEMO_USERNAME = 'demo'
DEMO_PASSWORD = 'demo-pass-2026'


class Command(BaseCommand):
    help = 'Create a demo business with services, staff, hours and a few bookings.'

    @transaction.atomic
    def handle(self, *args, **options):
        # Bookings protect their service, staff and customer (and payments protect bookings), so they go first.
        Payment.objects.filter(business__slug='demo-braids-studio').delete()
        Booking.objects.filter(business__slug='demo-braids-studio').delete()
        Business.objects.filter(slug='demo-braids-studio').delete()
        User.objects.filter(username=DEMO_USERNAME).delete()

        biz = Business.objects.create(
            name='Demo Braids Studio', slug='demo-braids-studio',
            phone='254708374149', location='Kilimani, Nairobi',
        )
        DepositPolicy.objects.create(business=biz, deposit_type='fixed', deposit_value=500,
                                     cancel_window_hours=24, late_cancel_rule='forfeit')
        owner = User.objects.create_user(DEMO_USERNAME, 'demo@example.com', DEMO_PASSWORD,
                                         business=biz, role='owner', first_name='Wanjiru')

        services = [
            Service.objects.create(business=biz, name='Knotless braids, medium', duration_min=300, price=4500, buffer_min=15),
            Service.objects.create(business=biz, name='Cornrows', duration_min=120, price=1500, buffer_min=10),
            Service.objects.create(business=biz, name='Classic lash extensions', duration_min=90, price=2500,
                                   deposit_override=800, buffer_min=10),
            # Sandbox STK Push takes real money from a real phone, so the live demo pays with this one.
            Service.objects.create(business=biz, name='Test booking (KES 1)', duration_min=15, price=1),
        ]

        wanjiru = StaffMember.objects.create(business=biz, user=owner, name='Wanjiru')
        akinyi = StaffMember.objects.create(business=biz, name='Akinyi')
        wanjiru.services.set(services[:2])
        wanjiru.services.add(services[3])
        akinyi.services.set(services)
        for staff in [wanjiru, akinyi]:
            for day in range(6):  # Monday to Saturday
                WorkingHours.objects.create(staff=staff, weekday=day, start_time=time(8), end_time=time(18))

        # A few bookings so the dashboard isn't empty
        tz = timezone.get_current_timezone()
        today = timezone.localdate()
        customers = [
            Customer.objects.create(business=biz, name='Mercy Njeri', phone='254712345678'),
            Customer.objects.create(business=biz, name='Faith Otieno', phone='254798765432'),
            Customer.objects.create(business=biz, name='Brian Kiprop', phone='254110123456'),
            # Missed an appointment yesterday, so the dashboard shows her no-show badge today.
            Customer.objects.create(business=biz, name='Joy Wairimu', phone='254722000111', no_show_count=1),
        ]
        # (customer, service, staff, days from today, time, status)
        plan = [
            (customers[0], services[1], wanjiru, -1, time(10), 'completed'),
            (customers[3], services[1], akinyi, -1, time(11), 'no_show'),
            (customers[0], services[0], wanjiru, 0, time(9), 'confirmed'),
            (customers[1], services[2], akinyi, 0, time(10), 'confirmed'),
            (customers[3], services[2], akinyi, 0, time(15), 'confirmed'),
            (customers[2], services[1], akinyi, 1, time(14), 'confirmed'),
        ]
        for customer, service, staff, days_ahead, at, status in plan:
            start = datetime.combine(today + timedelta(days=days_ahead), at, tzinfo=tz)
            end = start + timedelta(minutes=service.duration_min)
            booking = Booking.objects.create(
                business=biz, staff=staff, customer=customer, service=service,
                start=start, end=end, blocked_until=end + timedelta(minutes=service.buffer_min),
                status=status, total_price=service.price, deposit_amount=service.deposit_amount(),
                policy_snapshot=biz.policy.as_snapshot(),
            )
            # Every one of these paid its deposit, so record it like a real M-Pesa payment.
            Payment.objects.create(
                business=biz, booking=booking, method='stk', amount=booking.deposit_amount,
                phone=customer.phone, status='success', result_code=0, result_desc='Paid',
                mpesa_receipt=f'DEMO{booking.pk:06d}',
            )

        self.stdout.write(self.style.SUCCESS(
            f'Demo ready. Log in at /login/ as {DEMO_USERNAME} / {DEMO_PASSWORD}'
        ))
