# BookPesa (working name): handoff notes

Solo eMobilis incubation project. **Deadline: 3 days, 2026-11-25 to 2026-11-27.** The demo is at the end of 2026-11-27. (The original 2-week plan was cut on day 1.)

The app is a multi-tenant booking SaaS for appointment businesses such as braiders, lash, nail and makeup artists, and photographers. A customer books a slot through the business's public link. They then pay a deposit by M-Pesa STK Push, and the money goes straight to the business's own Paybill or Till. The platform never holds money. When a customer cancels early, their deposit becomes credit for a later booking.

Full spec: https://claude.ai/artifact/8LL1ZZpXwrZzBFW93fLMZi

## Required stack (assessed by the course, do not swap)
- **Backend:** Django 6.1 with Django REST Framework.
- **Database:** SQLite.
- **Frontend:** React 19 on Vite, using the `bootstrap` and `bootstrap-icons` npm packages. Use plain Bootstrap classes, not react-bootstrap.
- **Pages:** Django templates with Bootstrap for the landing, signup and login pages.
- **Payments:** Safaricom Daraja (STK Push, STK Query, C2B).
- **Auth:** Django's built-in session auth. Do not use Clerk or JWT.
- **Python setup:** a venv and `requirements.txt`, not uv or poetry.

## Coding style: match the user's coursework
- Function-based views, with `@api_view` and `@permission_classes` for the API and `@login_required` for templates.
- ModelSerializer.
- ModelForms with Bootstrap classes set in `widgets`.
- The Django messages framework.
- `@admin.register` with `list_display`, `list_filter` and `search_fields`.
- Short, plain comments that explain *why*. The code should stay readable for a student.

## Run
```bash
cd backend && . venv/bin/activate
python manage.py runserver        # http://127.0.0.1:8000
python manage.py test             # 83 tests, all passing
python manage.py seed_demo        # demo login: demo / demo-pass-2026

cd frontend && npm install && npm run dev   # http://127.0.0.1:5173/b/demo-braids-studio
```
Vite proxies `/api`, `/admin`, `/login`, `/logout`, `/signup` and `/static` to Django on :8000, so open the app on :5173.
Secrets live in `backend/.env`, read with python-decouple. `.env.example` is the template.

## Done (day 1)
- **Settings (`config/settings.py`):**
  - Secrets come from `.env`.
  - `TIME_ZONE='Africa/Nairobi'`.
  - `AUTH_USER_MODEL='accounts.User'`.
  - SQLite uses `transaction_mode: IMMEDIATE` and WAL.
  - DRF defaults to SessionAuthentication and IsAuthenticated.
  - `BOOKING_HOLD_MINUTES=10`.
  - The `SITE_NAME` setting holds the product name and is exposed to templates by a context processor.
- **Apps and models:**
  - `accounts`: User(AbstractUser) with `business` FK, `role` (owner/staff) and `phone`. Also the signup form and view, which creates the Business, its DepositPolicy and the owner as the first StaffMember in one transaction, plus a temporary template dashboard.
  - `tenants`: Business (with a `slug` for the public link), DepositPolicy (`deposit_for(price)`, `as_snapshot()`) and DarajaCredential. The DarajaCredential fields are **not encrypted yet**; Fernet encryption is a TODO for day 13.
  - `catalog`: Service (`duration_min`, `price`, `deposit_override`, `buffer_min`, `deposit_amount()`).
  - `scheduling`: StaffMember (M2M to services) and WorkingHours (weekday, start/end).
  - `bookings`:
    - Customer, unique per business and phone.
    - Booking, with these fields: start, end, `blocked_until` (end plus the service buffer), status, source, prices, `credit_applied`, `policy_snapshot`, `hold_expires_at` and `public_ref` (a random value for public URLs). The `code` property formats it as `BK-0042`.
    - CreditNote.
    - `phone.py` with `normalize_phone()` (output is 2547XXXXXXXX or 2541XXXXXXXX) and `can_receive_stk()` (flags Airtel and Telkom numbers).
  - `payments`: Payment, with `checkout_request_id`, a random `callback_token`, `mpesa_receipt` (unique, for idempotency) and `raw_callback`.
- **Double-booking protection:**
  - `Booking.objects.active()` treats a pending hold whose time has passed as free.
  - `Booking.objects.overlapping(staff, start, blocked_until)` finds clashes.
  - A partial UniqueConstraint on (staff, start) covers active statuses.
- **Templates:** `templates/base.html`, `home.html` and `registration/login.html` (Django's LoginView), plus `accounts/signup.html` and `accounts/dashboard.html`.
- **Admin:** every model is registered. The Django admin serves as the platform-admin panel.
- **Tests:** phone formats, overlap including the buffer, hold expiry, the DB constraint, signup and the login redirect.

## API so far (day 1 afternoon)
- **Owner API** (session login, `accounts/permissions.py` `IsBusinessOwner`: staff role read-only, platform admins 403):
  - `/api/policy/` (GET, PATCH): the business's deposit and cancellation rules; new bookings only, old ones keep their snapshot
  - `/api/services/`, `/api/services/<pk>/` (GET, POST / GET, PATCH, DELETE)
  - `/api/staff/`, `/api/staff/<pk>/`, `/api/staff/<pk>/hours/`, `/api/hours/<pk>/`
  - DELETE on a service or staff member that has bookings sets `is_active=False` instead (bookings PROTECT them).
- **Slots:** `scheduling/slots.py` `free_starts(staff, service, day)`, a 30-minute grid. The appointment must end by closing; the buffer may run past it.
- **Public API** (AllowAny, `bookings/views.py`):
  - `GET /api/public/<slug>/` returns the active services (with deposit), staff and cancellation policy.
  - `GET /api/public/<slug>/slots/?service=&date=[&staff=]` returns `{start, time, staff}` entries. Without `staff` ("anyone"), each time goes to the first free staff member by name.
- `tenants/test_helpers.py` `make_business(slug, role)` for tests.
- **Money flow (built on the 25th, ahead of plan; tested with mocks, not yet against the real sandbox):**
  - `payments/daraja.py` `DarajaClient`: `get_token` (cached 55 min), `stk_push`, `stk_query` (returns None while still processing). `DarajaError` messages are safe to show.
  - `payments/services.py`: `send_stk_push` (never raises; saves a failed Payment instead), `mark_paid` (idempotent), `mark_failed`, `confirm_booking` (paid after the slot was taken → CreditNote), `check_with_daraja` (STK Query fallback).
  - `POST /api/public/<slug>/bookings/`, `GET /api/public/bookings/<ref>/status/` (runs STK Query when the callback is >20 s late, at most every 10 s), `POST /api/public/bookings/<ref>/retry/` (optional new `phone`; 409 within 30 s of the last prompt).
  - `POST /api/payments/callback/<token>/`.
  - **Owner dashboard API** (`IsBusinessMember`: owner or staff):
    - `GET /api/bookings/?date=` lists one day's bookings (expired holds hidden), with `paid` and `balance_due`.
    - `POST /api/bookings/<pk>/complete/`, `no-show/` (only after the start time; adds to `no_show_count`; deposit kept),
      `cancel/` (`{"by": "customer"|"business"}`; `Booking.deposit_on_cancel()` decides credit or kept from the snapshot),
      `mark-paid/` (`{"method": "paybill"|"cash", "mpesa_receipt"}`; a receipt can be used only once).
  - `GET /api/me/` (403 when logged out) and `GET /api/csrf/` both set the `csrftoken` cookie.
  - `seed_demo` now records a paid deposit (receipt `DEMO000123`) for each confirmed demo booking.
  - Airtel/Telkom numbers are not blocked: the booking is held with no STK Push, and the response's `paybill` block tells the customer to pay by Paybill with the booking code.

## Rules that must hold
- **Tenant isolation:** owner views get the business from `request.user.business` and never from the URL or request body. Use `get_object_or_404(Model, pk=pk, business=request.user.business)`. Every owner endpoint needs a test that business B gets a 404 on business A's objects.
- **Atomic booking creation:** inside `transaction.atomic()`, mark this staff member's lapsed `pending_payment` holds as `expired`, run `overlapping()`, return 409 on a clash, then create the booking. This works because of IMMEDIATE mode.
- **Daraja callbacks are unsigned. Before marking a booking paid:**
  - look up the payment by `callback_token` from the URL
  - match `CheckoutRequestID` and the amount
  - confirm the result with STK Query
  - stay idempotent (a duplicate callback or receipt is a no-op)
  - always return 200 to Safaricom
- **Money is whole KES in PositiveIntegerFields.**
- **Policy snapshots:** save `policy_snapshot` on every booking. Cancel, no-show and credit decisions use the snapshot, not the current policy.

## Remaining plan (3 days, backend first so the money flow is never at risk)
- [x] **Day 1 (25th), afternoon: backend core.** Done, see "API so far" below.
- [x] **Day 2 (26th): money flow, then React booking page.**
  - [x] Daraja client, booking creation, status, retry and callback (done on the 25th).
  - [x] Real sandbox test (26th, no tunnel yet, `PUBLIC_BASE_URL=https://example.com` for the run): STK Push accepted, the status poll's STK Query works, retry works. Found and fixed: Safaricom sends "still processing" as `ResultCode 4999`.
  - [x] Real successful payment (26th, 12:32): BK-0024, KES 1 "Test booking" service, user's phone, receipt UKQ9A3QJD8. The status poll's STK Query confirmed first, the callback came through the tunnel 1 s later and only added the receipt.
  - Tunnel: `cloudflared tunnel --url http://127.0.0.1:8000` (quick mode, no account). The address changes on every start: copy it into `PUBLIC_BASE_URL` in `.env` and restart Django. `.trycloudflare.com` is already in `ALLOWED_HOSTS`.
  - [x] Owner booking actions and the React helper endpoints (done on the 25th; see "API so far").
  - [x] Bottom-up explanation for the presentation: https://claude.ai/artifact/Fm6hXL95X98gUAYgxTbhrQ (update it when React lands).
  - [x] `frontend/` (same package versions as the user's hospital-frontend). No react-router: `App.jsx` matches `window.location.pathname` (`/b/<slug>`), add `/dashboard` the same way. `src/api.js` (`apiGet`, `apiPost` with `X-CSRFToken`), `src/format.js`.
  - [x] Public booking page (`components/BookingPage.jsx` and its step components): service → staff (skipped when only one person does it) → day chips + time grid → details → `PaymentStatus` (polls every 3 s, countdown, retry, Paybill fallback, confirmed screen). Checked headlessly at phone width with Playwright; no console errors.
- [ ] **Day 3 (27th): dashboard and demo.**
  - [x] React dashboard (built on the 26th): `/dashboard` → `components/Dashboard.jsx` (Sidebar, TopBar, StatCard, BookingTable, ActionModal; hospital-project layout). Logged out → `/login/` (Django) → back to `/dashboard/`. Day navigation, refresh every 15 s, Done / No-show / Cancel (modal: customer or business) / Mark paid (modal: Paybill receipt or cash), "Show expired holds" switch.
  - `GET /api/bookings/` now marks lapsed holds `expired` first and hides them unless `?include_expired=1`.
  - `CSRF_TRUSTED_ORIGINS` (settings, from `.env`, defaults to the Vite addresses): without it Django rejected the login form and API POSTs coming through the Vite proxy.
  - [x] Services & hours page (`/dashboard/setup` → `SetupView.jsx`, `ServiceForm`, `ServiceTable`, `StaffCard`): add/edit/hide services, add staff, tick services per person, add/remove hours, one-click "Monday to Saturday, 08:00 to 18:00", a warning box listing what stops customers booking. Staff role sees it read-only. Tested with a fresh signup → service → hours → the public page offers times. `Dashboard.jsx` is now the layout (login check + sidebar); `BookingsView.jsx` holds the bookings page.
  - Vite runs with `strictPort` on 5173 (CSRF trusts only that address). Stop the user's hospital project servers first if they're running: they use 8000 and 5173 too.
  - Services & hours also has the "Deposit and cancellation" card (fixed or percent, free-cancel window, keep or credit on late cancel) and a pencil to rename staff (the signup owner starts as their username).
  - [x] Credit at checkout (27th): `bookings/credit.py` `use_credit()` runs inside the booking transaction, oldest note first, splitting a note when only part is needed. `Booking.due_now` = deposit − credit_applied is what STK Push and Mark paid ask for. Credit covering the whole deposit → confirmed at once, no prompt. `BookingQuerySet.expire()` (used everywhere lapsed holds are expired) and cancelling a pending booking give the credit back. Cancelling a confirmed booking counts paid + credit. `balance_due` = price − deposit.
  - [x] Landing page redone (27th): honest features only, a "Try a demo booking" link, brand green on the template pages. Vite proxies exactly `/` (`'^/$'`) to Django so landing, booking page and dashboard share :5173.
  - [x] `.vscode/settings.json` points VS Code at `backend/venv` (it only auto-finds a venv at the workspace root).
  - [x] README rewritten for assessors (run steps, Daraja + tunnel, real-money warning, rules the code keeps).
  - [x] `seed_demo` (26th): adds the **Test booking (KES 1)** service (use it for real-phone payments), a completed and a no-show visit yesterday, and Joy Wairimu today with a no-show badge. Bookings are relative to today, so **run it again on the morning of the 27th**. Test signup businesses (`nails-by-test-*`, `policy-test-*`) were deleted by hand; seed_demo only rebuilds the demo business, so delete any rehearsal signups the same way.
  - Demo script, a rehearsal over the tunnel on the laptop, update the walkthrough artifact.

**Cut until after the demo:** `expire_holds` command (lapsed holds already count as free), Fernet encryption of DarajaCredential, money-saved report, walk-in entry, add-ons, time off, C2B auto-matching, SMS reminders, reschedules, CSV export, throttling, live deployment.

## Open items
- **Sandbox STK Push to a real phone takes real money** (confirmed 26 Nov: KES 1 left the user's M-Pesa, paid to test Paybill 174379, not refundable). In the demo, only pay from a real phone with a KES 1 service.
- **Urgent (needed by the morning of the 26th):** the user needs Daraja sandbox keys from developer.safaricom.co.ke, to go in `.env`, and a tunnel tool (cloudflared or ngrok) installed.
