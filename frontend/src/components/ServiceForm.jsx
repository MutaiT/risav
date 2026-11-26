import { useState } from 'react';

// Add a new service, or edit one when `service` is given.
function ServiceForm({ service, onSave, onCancel }) {

    const [formData, setFormData] = useState({
        name: service?.name || '',
        duration_min: service?.duration_min || 60,
        price: service?.price ?? '',
        deposit_override: service?.deposit_override ?? '',
        buffer_min: service?.buffer_min ?? 0,
    });
    const [saving, setSaving] = useState(false);

    const handleChange = (e) => {
        const { name, value } = e.target;
        setFormData({ ...formData, [name]: value });
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setSaving(true);
        await onSave({
            name: formData.name,
            duration_min: Number(formData.duration_min),
            price: Number(formData.price),
            // Empty means "use the business's deposit policy"
            deposit_override: formData.deposit_override === '' ? null : Number(formData.deposit_override),
            buffer_min: Number(formData.buffer_min),
        });
        setSaving(false);
    };

    return (
        <form className="border rounded-3 p-3 mb-4 bg-light" onSubmit={handleSubmit}>
            <h6 className="fw-bold mb-3">{service ? `Edit ${service.name}` : 'New service'}</h6>

            <div className="row g-3">
                <div className="col-md-6">
                    <label htmlFor="svc-name" className="form-label">Name</label>
                    <input id="svc-name" name="name" className="form-control" required
                           placeholder="e.g. Knotless braids, medium" value={formData.name} onChange={handleChange} />
                </div>
                <div className="col-6 col-md-3">
                    <label htmlFor="svc-duration" className="form-label">Minutes</label>
                    <input id="svc-duration" name="duration_min" type="number" min="5" step="5" className="form-control"
                           required value={formData.duration_min} onChange={handleChange} />
                </div>
                <div className="col-6 col-md-3">
                    <label htmlFor="svc-buffer" className="form-label">Clean-up (min)</label>
                    <input id="svc-buffer" name="buffer_min" type="number" min="0" step="5" className="form-control"
                           value={formData.buffer_min} onChange={handleChange} />
                </div>
                <div className="col-6 col-md-3">
                    <label htmlFor="svc-price" className="form-label">Price (KES)</label>
                    <input id="svc-price" name="price" type="number" min="1" className="form-control"
                           required value={formData.price} onChange={handleChange} />
                </div>
                <div className="col-6 col-md-3">
                    <label htmlFor="svc-deposit" className="form-label">Deposit (KES)</label>
                    <input id="svc-deposit" name="deposit_override" type="number" min="1" className="form-control"
                           placeholder="Default" value={formData.deposit_override} onChange={handleChange} />
                </div>
                <div className="col-md-6 d-flex align-items-end">
                    <small className="text-muted">
                        Leave the deposit empty to use your usual deposit. Clean-up time is blocked after
                        each appointment so the next customer doesn't start late.
                    </small>
                </div>
            </div>

            <div className="d-flex gap-2 mt-3">
                <button type="submit" className="btn btn-brand" disabled={saving}>
                    {service ? 'Save changes' : 'Add service'}
                </button>
                <button type="button" className="btn btn-light" onClick={onCancel}>Cancel</button>
            </div>
        </form>
    );
}

export default ServiceForm;
