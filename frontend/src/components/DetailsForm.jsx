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
            setSlotTaken(err.status === 409);
            setSending(false);
        }
    };

    const policy = business.policy;

    return (
        <form onSubmit={handleSubmit}>

            <h2 className="step-title">Your details</h2>
            <p className="step-sub">We'll send an M-Pesa prompt to your phone to confirm the slot.</p>

            <div className="mb-3">
                <label htmlFor="name" className="form-label">Full name</label>
                <input id="name" name="name" className="form-control" required
                       placeholder="e.g. Wanjiku Kamau" autoComplete="name"
                       value={formData.name} onChange={handleChange} />
            </div>

            <div className="mb-3">
                <label htmlFor="phone" className="form-label">M-Pesa phone number</label>
                <input id="phone" name="phone" type="tel" className="form-control" required
                       placeholder="0712 345 678" autoComplete="tel"
                       value={formData.phone} onChange={handleChange} />
                <div className="form-text">Safaricom numbers get an instant prompt; Airtel &amp; Telkom get Paybill details.</div>
            </div>

            <div className="mb-4">
                <label htmlFor="email" className="form-label">
                    Email <span className="text-muted fw-normal">(optional)</span>
                </label>
                <input id="email" name="email" type="email" className="form-control"
                       placeholder="you@example.com" autoComplete="email"
                       value={formData.email} onChange={handleChange} />
            </div>

            <div className="pay-total mb-3">
                <div className="d-flex justify-content-between align-items-baseline">
                    <span className="small" style={{ color: '#a3a3a3' }}>Deposit due now</span>
                    <span className="pay-total-amount">{kes(service.deposit)}</span>
                </div>
                <div className="d-flex justify-content-between small mt-2 pt-2" style={{ borderTop: '1px solid rgba(255,255,255,0.1)', color: '#a3a3a3' }}>
                    <span>{service.name} with {staffName}</span>
                    <span>Total {kes(service.price)}</span>
                </div>
                <div className="d-flex justify-content-between small mt-1" style={{ color: '#a3a3a3' }}>
                    <span>Pay at the appointment</span>
                    <span className="text-white fw-semibold">{kes(service.price - service.deposit)}</span>
                </div>
            </div>

            <p className="small text-muted mb-4">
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
                        ? <><span className="spinner-border spinner-border-sm me-2"></span>Sending M-Pesa prompt…</>
                        : <>Pay {kes(service.deposit)} deposit with M-Pesa<i className="bi bi-arrow-right ms-2"></i></>}
                </button>
            </div>

        </form>
    );
}

export default DetailsForm;
