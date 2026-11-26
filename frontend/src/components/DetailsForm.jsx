import { useState } from 'react';

import { apiPost } from '../api';
import { kes } from '../format';

function DetailsForm({ slug, business, service, slot, staffName, onBooked, onSlotTaken }) {

    const [formData, setFormData] = useState({ name: '', phone: '', email: '' });
    const [error, setError] = useState('');
    const [slotTaken, setSlotTaken] = useState(false);
    const [sending, setSending] = useState(false);

    const handleChange = (e) => {
        const { name, value } = e.target;
        setFormData({ ...formData, [name]: value });
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setSending(true);
        try {
            const booking = await apiPost(`/api/public/${slug}/bookings/`, {
                service: service.id,
                staff: slot.staff,
                start: slot.start,
                ...formData,
            });
            onBooked(booking);
        } catch (err) {
            setError(err.message);
            setSlotTaken(err.status === 409);   // someone else just booked this time
            setSending(false);
        }
    };

    const policy = business.policy;

    return (
        <form onSubmit={handleSubmit}>

            <h2 className="h6 step-title">Your details</h2>

            <div className="mb-3">
                <label htmlFor="name" className="form-label">Full name</label>
                <input id="name" name="name" className="form-control" required
                       autoComplete="name" value={formData.name} onChange={handleChange} />
            </div>

            <div className="mb-3">
                <label htmlFor="phone" className="form-label">M-Pesa phone number</label>
                <input id="phone" name="phone" type="tel" className="form-control" required
                       placeholder="0712 345 678" autoComplete="tel"
                       value={formData.phone} onChange={handleChange} />
                <div className="form-text">We'll send the M-Pesa prompt to this number.</div>
            </div>

            <div className="mb-4">
                <label htmlFor="email" className="form-label">
                    Email <span className="text-muted">(optional)</span>
                </label>
                <input id="email" name="email" type="email" className="form-control"
                       autoComplete="email" value={formData.email} onChange={handleChange} />
            </div>

            {/* What they're paying now and later */}
            <div className="card summary-card mb-3">
                <div className="card-body">
                    <div className="d-flex justify-content-between">
                        <span>{service.name} with {staffName}</span>
                        <span>{kes(service.price)}</span>
                    </div>
                    <div className="d-flex justify-content-between fw-semibold mt-2">
                        <span>Deposit to pay now</span>
                        <span className="text-brand">{kes(service.deposit)}</span>
                    </div>
                    <div className="d-flex justify-content-between small text-muted">
                        <span>Pay at the appointment</span>
                        <span>{kes(service.price - service.deposit)}</span>
                    </div>
                </div>
            </div>

            <p className="small text-muted">
                <i className="bi bi-info-circle me-1"></i>
                Cancel for free up to {policy.cancel_window_hours} hours before and your deposit
                becomes credit for next time. Later than that: {policy.late_cancel_rule.toLowerCase()}.
                If you don't come, the deposit is kept.
            </p>

            {error && (
                <div className="alert alert-danger">
                    {error}
                    {slotTaken && (
                        <button type="button" className="btn btn-link p-0 ms-2 align-baseline" onClick={onSlotTaken}>
                            Pick another time
                        </button>
                    )}
                </div>
            )}

            <div className="d-grid">
                <button type="submit" className="btn btn-brand btn-lg" disabled={sending}>
                    {sending
                        ? <><span className="spinner-border spinner-border-sm me-2"></span>Booking…</>
                        : <>Pay {kes(service.deposit)} deposit with M-Pesa</>}
                </button>
            </div>

        </form>
    );
}

export default DetailsForm;
