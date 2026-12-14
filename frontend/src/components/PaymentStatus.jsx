import { useEffect, useState } from 'react';

import { apiGet, apiPost } from '../api';
import { kes, longDateTime } from '../format';
import PaybillBox from './PaybillBox';

const POLL_EVERY_MS = 3000;

function PaymentStatus({ initialBooking, onStartOver }) {

    const [booking, setBooking] = useState(initialBooking);
    const [now, setNow] = useState(() => Date.now());

    const waiting = booking.status === 'pending_payment';


    useEffect(() => {
        if (!waiting) return;
        const timer = setInterval(() => {
            apiGet(`/api/public/bookings/${booking.ref}/status/`)
                .then(setBooking)
                .catch(() => {});
        }, POLL_EVERY_MS);
        return () => clearInterval(timer);
    }, [booking.ref, waiting]);


    useEffect(() => {
        if (!waiting) return;
        const timer = setInterval(() => setNow(Date.now()), 1000);
        return () => clearInterval(timer);
    }, [waiting]);

    if (booking.status === 'confirmed') {
        return <Confirmed booking={booking} />;
    }

    if (booking.status === 'expired') {
        return (
            <div className="text-center py-4">
                <i className="bi bi-hourglass-bottom display-5 text-muted"></i>
                <h2 className="h5 mt-3">Time ran out</h2>
                <p className="text-muted">
                    We held the slot for 10 minutes but didn't receive the deposit, so it's free again.
                    If money left your M-Pesa, the business will see it and contact you.
                </p>
                <button type="button" className="btn btn-brand" onClick={onStartOver}>Book again</button>
            </div>
        );
    }

    if (!waiting) {
        return (
            <div className="alert alert-secondary">
                Booking {booking.code}: {booking.status_label}.
            </div>
        );
    }

    const secondsLeft = Math.max(0, Math.floor((new Date(booking.hold_expires_at) - now) / 1000));
    const countdown = `${Math.floor(secondsLeft / 60)}:${String(secondsLeft % 60).padStart(2, '0')}`;
    const payment = booking.payment;

    return (
        <div>

            <div className="d-flex justify-content-between align-items-center mb-3">
                <h2 className="step-title mb-0">Pay your deposit</h2>
                <span className="pay-timer" title="Time left on your hold">
                    <i className="bi bi-stopwatch"></i>{countdown}
                </span>
            </div>

            {booking.credit_applied > 0 && (
                <div className="alert alert-success py-2 small">
                    <i className="bi bi-gift me-2"></i>
                    Your credit of {kes(booking.credit_applied)} paid part of the deposit. {kes(booking.due_now)} left to pay.
                </div>
            )}

            {payment?.status === 'pending' && (
                <div className="pay-pending mb-3">
                    <div className="pay-pulse">
                        <i className="bi bi-phone-vibrate"></i>
                    </div>
                    <h3 className="h5 fw-bold mb-1">Check your phone</h3>
                    <p className="small mb-0" style={{ color: '#a3a3a3' }}>
                        Enter your M-Pesa PIN to pay <strong className="text-white">{kes(booking.due_now)}</strong> to {booking.business}.
                    </p>
                </div>
            )}

            {payment?.status === 'failed' && (
                <>
                    <div className="alert alert-warning">
                        <i className="bi bi-exclamation-triangle me-2"></i>
                        {payment.message || 'The M-Pesa payment did not go through.'}
                    </div>
                    <RetryForm booking={booking} onSent={setBooking} />
                </>
            )}

            {!payment && (
                <div className="alert alert-info">
                    <i className="bi bi-phone me-2"></i>
                    This number can't get an M-Pesa prompt. Pay by Paybill below, or use a Safaricom number.
                </div>
            )}

            <PaybillBox paybill={booking.paybill} amount={booking.due_now} />

            {!payment && <RetryForm booking={booking} onSent={setBooking} />}

            <p className="small text-muted mt-3">
                {booking.service} with {booking.staff}, {longDateTime(booking.start)}.
                Your slot is held until the timer runs out.
            </p>
        </div>
    );
}

function RetryForm({ booking, onSent }) {

    const [phone, setPhone] = useState('');
    const [error, setError] = useState('');
    const [sending, setSending] = useState(false);

    const sameNumberWorks = Boolean(booking.payment);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setSending(true);
        try {

            onSent(await apiPost(`/api/public/bookings/${booking.ref}/retry/`, phone ? { phone } : {}));
        } catch (err) {
            setError(err.message);
        }
        setSending(false);
    };

    return (
        <form onSubmit={handleSubmit} className="mb-3">
            <label htmlFor="retry-phone" className="form-label small">
                {sameNumberWorks
                    ? 'Try again (leave empty to use the same number, or enter another)'
                    : 'Have a Safaricom number? Get the M-Pesa prompt on it instead'}
            </label>
            <div className="input-group">
                <input id="retry-phone" type="tel" className="form-control" placeholder="0712 345 678"
                       required={!sameNumberWorks}
                       value={phone} onChange={(e) => setPhone(e.target.value)} />
                <button type="submit" className="btn btn-brand" disabled={sending}>
                    {sending ? 'Sending…' : 'Send prompt'}
                </button>
            </div>
            {error && <div className="small text-danger mt-1">{error}</div>}
        </form>
    );
}

function Confirmed({ booking }) {

    return (
        <div className="text-center py-2">
            <div className="success-mark mx-auto mb-3">
                <i className="bi bi-check-lg"></i>
            </div>
            <h2 className="h4 fw-bold mb-1">You're booked!</h2>
            <p className="text-muted mb-4">
                {booking.due_now === 0 && booking.credit_applied > 0
                    ? 'Your credit covered the deposit, so there was nothing to pay. See you soon.'
                    : 'Deposit received. See you soon.'}
            </p>

            <div className="ticket">
                <div className="ticket-head d-flex justify-content-between align-items-center">
                    <div>
                        <div className="eyebrow" style={{ color: '#a3a3a3', fontSize: 10 }}>Booking code</div>
                        <div className="ticket-code">{booking.code}</div>
                    </div>
                    <span className="badge rounded-pill bg-success-subtle text-success px-3 py-2">Confirmed</span>
                </div>
                <div className="ticket-body">
                    <Row label="Service" value={<strong>{booking.service}</strong>} />
                    <Row label="With" value={booking.staff} />
                    <Row label="When" value={longDateTime(booking.start)} />
                    <Row label="Deposit paid" value={kes(booking.deposit)} />
                    {booking.credit_applied > 0 && (
                        <Row label="From your credit" value={kes(booking.credit_applied)} />
                    )}
                    <Row label="Pay at the appointment" value={<strong className="text-brand">{kes(booking.balance_due)}</strong>} />
                </div>
            </div>
        </div>
    );
}

function Row({ label, value }) {

    return (
        <div className="ticket-row">
            <span className="text-muted">{label}</span>
            <span>{value}</span>
        </div>
    );
}

export default PaymentStatus;
