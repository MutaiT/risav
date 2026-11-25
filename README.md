# BookPesa (working name)

Booking links for salons, braiders, lash and nail artists and photographers.
Clients pay a deposit by M-Pesa STK Push, straight to the business's own Paybill or Till.

Stack: Django + Django REST Framework, SQLite, React + Bootstrap (week 2), Safaricom Daraja.

## Run it

```bash
cd backend
python3 -m venv venv && . venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # then set SECRET_KEY
python manage.py migrate
python manage.py seed_demo      # demo login: demo / demo-pass-2026
python manage.py createsuperuser  # for /admin/ (platform admin)
python manage.py runserver
```

Open http://127.0.0.1:8000. Run tests with `python manage.py test`.

## Apps

| App | Holds |
| --- | --- |
| accounts | Custom User (business, role), signup, login, dashboard |
| tenants | Business, DepositPolicy, DarajaCredential |
| catalog | Service |
| scheduling | StaffMember, WorkingHours |
| bookings | Customer, Booking, CreditNote, phone helpers |
| payments | Payment (Daraja STK Push records) |

## Rules worth knowing

- Every business-owned row has a `business` field; owner views always filter on `request.user.business`.
- No double-booking: SQLite runs in IMMEDIATE transaction mode, bookings check `Booking.objects.overlapping(...)`
  inside `transaction.atomic()`, and a partial unique constraint backs it up.
- A `pending_payment` booking holds its slot for 10 minutes; after that it counts as free automatically.
