import { useState } from 'react';

import { kes } from '../format';

// The business's deposit and cancellation rules.
// A change only applies to new bookings: each booking keeps a copy of the rules it was made under.
function PolicyCard({ policy, canEdit, onSave }) {

    const [formData, setFormData] = useState({ ...policy });
    const [saving, setSaving] = useState(false);

    const handleChange = (e) => {
        const { name, value } = e.target;
        setFormData({ ...formData, [name]: value });
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setSaving(true);
        await onSave({
            deposit_type: formData.deposit_type,
            deposit_value: Number(formData.deposit_value),
            cancel_window_hours: Number(formData.cancel_window_hours),
            late_cancel_rule: formData.late_cancel_rule,
        });
        setSaving(false);
    };

    const percent = formData.deposit_type === 'percent';

    // The rules in one sentence, the way a customer will read them
    const deposit = percent ? `${formData.deposit_value || 0}% of the price` : kes(Number(formData.deposit_value) || 0);

    return (
        <div className="card table-card">
            <div className="card-body p-4">
                <h5 className="fw-bold mb-1">Deposit and cancellation</h5>
                <p className="small text-muted mb-4">
                    Applies to new bookings. A service's own deposit (set in Services) overrides this.
                </p>

                <form className="row g-3" onSubmit={handleSubmit}>
                    <div className="col-sm-6 col-lg-3">
                        <label htmlFor="pol-type" className="form-label">Deposit is</label>
                        <select id="pol-type" name="deposit_type" className="form-select" disabled={!canEdit}
                                value={formData.deposit_type} onChange={handleChange}>
                            <option value="fixed">A fixed amount</option>
                            <option value="percent">A percent of the price</option>
                        </select>
                    </div>
                    <div className="col-sm-6 col-lg-3">
                        <label htmlFor="pol-value" className="form-label">{percent ? 'Percent' : 'Amount (KES)'}</label>
                        <input id="pol-value" name="deposit_value" type="number" min="1" max={percent ? 100 : undefined}
                               className="form-control" required disabled={!canEdit}
                               value={formData.deposit_value} onChange={handleChange} />
                    </div>
                    <div className="col-sm-6 col-lg-3">
                        <label htmlFor="pol-window" className="form-label">Free cancel (hours before)</label>
                        <input id="pol-window" name="cancel_window_hours" type="number" min="0" max="336"
                               className="form-control" required disabled={!canEdit}
                               value={formData.cancel_window_hours} onChange={handleChange} />
                    </div>
                    <div className="col-sm-6 col-lg-3">
                        <label htmlFor="pol-late" className="form-label">If they cancel later</label>
                        <select id="pol-late" name="late_cancel_rule" className="form-select" disabled={!canEdit}
                                value={formData.late_cancel_rule} onChange={handleChange}>
                            <option value="forfeit">Keep the deposit</option>
                            <option value="credit">Turn it into credit</option>
                        </select>
                    </div>

                    <div className="col-12 mt-4 pt-3 border-top d-flex flex-wrap justify-content-between align-items-center gap-3">
                        <p className="small text-muted mb-0">
                            <i className="bi bi-info-circle me-1 text-brand"></i>
                            Customers pay <strong className="text-dark">{deposit}</strong> to book.{' '}
                            {formData.late_cancel_rule === 'credit'
                                ? 'If they cancel, at any time, the deposit becomes credit for next time.'
                                : `Cancelling at least ${formData.cancel_window_hours || 0} hours before turns it into credit; after that, the deposit is kept.`}
                        </p>
                        {canEdit && (
                            <button type="submit" className="btn btn-brand" disabled={saving}>
                                {saving ? 'Saving...' : 'Save rules'}
                            </button>
                        )}
                    </div>
                </form>
            </div>
        </div>
    );
}

export default PolicyCard;
