# BookPesa

Booking links for salons, braiders, lash and nail artists and photographers.

A customer opens the business's link, picks a service, a person and a time, and pays a deposit by
**M-Pesa STK Push**. The money goes straight to the business's own Paybill or Till; BookPesa never holds it.
If the customer cancels early enough, the deposit becomes credit for next time instead of a refund.

The problem it solves: no-shows. A slot is only confirmed once the deposit is paid.

## Stack

| Part | What |
| --- | --- |
| Backend | Django 6.1, Django REST Framework, SQLite |
| Owner pages | Django templates + Bootstrap (landing, signup, login) |
| App | React 19 on Vite, Bootstrap 5 and Bootstrap Icons (no react-bootstrap) |
| Payments | Safaricom Daraja: STK Push, STK Query, callbacks |
| Auth | Django session login (the React app shares the same cookie) |

## What it does

**Customers** (public page `/b/<business-slug>`, no account needed)
- Choose a service, then a person (skipped when only one person does it), then a day and a free time.
- Pay the deposit from an M-Pesa prompt on their phone. The page shows a countdown, updates on its own
  when the payment lands, and offers "send the prompt again" or another number if it fails.
- Credit from an earlier cancellation pays the deposit first. If it covers all of it, the booking is confirmed
  with nothing to pay.
- Airtel and Telkom numbers can't get an STK prompt, so they're shown the Paybill number and the booking code instead.

**Business owners** (`/dashboard`)
- Today's bookings with deposits paid and balances to collect; move day by day.
- Mark a booking Done, No-show (after its start time) or Cancelled. Cancelling decides from the business's
  rules whether the deposit is kept or becomes credit.
- Mark paid by Paybill receipt or cash, for customers who paid outside the prompt.
- Services & hours: services with prices and deposits, staff and the services each does, working hours,
  deposit and cancellation rules. A warning box lists anything that stops customers from booking.
- Staff accounts can see everything but change nothing.

**Platform admin**: the Django admin at `/admin/`.

## Run it

You need Python 3.12+ and Node 20.19+ (or 22.12+).

**1. Backend** (terminal 1)

```bash
cd backend
python3 -m venv venv
. venv/bin/activate                 # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                # then set SECRET_KEY (and the Daraja keys, see below)
python manage.py migrate
python manage.py seed_demo          # demo business, login: demo / demo-pass-2026
python manage.py createsuperuser    # optional, for /admin/
python manage.py runserver          # http://127.0.0.1:8000
```

**2. Frontend** (terminal 2)

```bash
cd frontend
npm install
npm run dev                         # http://127.0.0.1:5173
```

Open the app on **http://127.0.0.1:5173**. Vite sends `/api`, `/login`, `/logout`, `/signup`, `/admin`
and `/static` to Django, so the browser sees one site and the login cookie works for both.
Vite always uses port 5173 (Django trusts that address for CSRF); if something else is using it, stop that first.

| Page | Address |
| --- | --- |
| Landing page (Django template) | http://127.0.0.1:8000/ |
| Sign up a new business | http://127.0.0.1:5173/signup/ |
| Owner dashboard | http://127.0.0.1:5173/dashboard (demo / demo-pass-2026) |
| Demo booking page | http://127.0.0.1:5173/b/demo-braids-studio |

`seed_demo` can be run again at any time. It deletes and rebuilds the demo business, with bookings placed
around today's date (yesterday's completed and no-show visits, today's and tomorrow's appointments).

### Tests

```bash
cd backend && . venv/bin/activate
python manage.py test               # 83 tests
```

Daraja is mocked in the tests, so they run offline.

## M-Pesa (Daraja sandbox)

1. Create an app at https://developer.safaricom.co.ke with **M-Pesa Express Sandbox** ticked.
2. Put its Consumer Key and Consumer Secret in `backend/.env`. The sandbox passkey is on the
   M-Pesa Express simulator page; the shortcode stays `174379` (Safaricom's test Paybill).
3. Safaricom needs a public HTTPS address to send the payment result to. Start a free tunnel:

   ```bash
   cloudflared tunnel --url http://127.0.0.1:8000
   ```

   Copy the `https://....trycloudflare.com` address it prints into `PUBLIC_BASE_URL` in `.env`,
   then restart `runserver`. The address changes every time the tunnel starts.

Without the tunnel, payments still confirm: the booking page asks Daraja directly (STK Query)
when the callback is late. The callback just makes it faster.

> **Warning:** the sandbox sends a real prompt to a real phone, and paying it takes **real money**
> from that M-Pesa account (to the test Paybill, not refundable). Use the **Test booking (KES 1)**
> service when paying from your own phone.

## How it's built

| App | Holds |
| --- | --- |
| `accounts` | User (with `business` and `role`), signup, login, `/api/me/` |
| `tenants` | Business, DepositPolicy, DarajaCredential, `/api/policy/` |
| `catalog` | Service, `/api/services/` |
| `scheduling` | StaffMember, WorkingHours, free-slot finder (`slots.py`), `/api/staff/` |
| `bookings` | Customer, Booking, CreditNote, phone rules, the public booking API and the owner bookings API |
| `payments` | Payment, the Daraja client (`daraja.py`), payment logic (`services.py`), the callback |

`frontend/src/` has `App.jsx` (picks the page from the address), `api.js` (fetch helpers that send the
CSRF token), `format.js` (KES and dates) and `components/` (booking page steps and dashboard parts).

### Rules the code keeps

- **One business never sees another's data.** Every business-owned row has a `business` field, and owner
  views take the business from the logged-in user, never from the URL or request body. Another business's
  id returns 404, and the tests check this.
- **No double-booking.** Booking creation runs inside `transaction.atomic()` with SQLite in IMMEDIATE mode,
  so two customers can't take the same slot at once. A database constraint backs this up.
- **Holds.** An unpaid booking holds its slot for 10 minutes. After that it counts as free and is marked expired.
- **Callbacks are checked before money counts.** Daraja callbacks aren't signed, so a payment is only marked
  paid if the secret token in the callback URL, the CheckoutRequestID and the amount all match, and
  STK Query confirms it. A repeated callback or receipt changes nothing. Safaricom always gets a 200.
- **Rules are frozen per booking.** Each booking saves a copy of the deposit and cancellation rules it was
  made under, so changing the rules later never changes what a customer agreed to.
- **Money is whole shillings**, stored as integers.

## Not done yet

Encrypting each business's own Daraja keys (the demo uses the sandbox keys from `.env`), SMS reminders, rescheduling, walk-in entry, and live deployment.
