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
        <>
            <div className="modal-backdrop fade show" onClick={onCancel}></div>
            <div className="modal d-block" tabIndex="-1" role="dialog" aria-modal="true"
                 aria-labelledby="service-modal-title">
                <div className="modal-dialog modal-dialog-centered">
                    <form className="modal-content border-0 shadow" onSubmit={handleSubmit}>
                        <div className="modal-header border-bottom-0 pb-0">
                            <h5 className="modal-title fw-bold" id="service-modal-title">
                                {service ? `Edit ${service.name}` : 'Add a service'}
                            </h5>
                            <button type="button" className="btn-close" aria-label="Close" onClick={onCancel}></button>
                        </div>

                        <div className="modal-body pt-3">
                            <div className="row g-3">
                                <div className="col-12">
                                    <label htmlFor="svc-name" className="form-label">Service name</label>
                                    <input id="svc-name" name="name" className="form-control" required autoFocus
                                           placeholder="e.g. Knotless braids, medium" value={formData.name} onChange={handleChange} />
                                </div>
                                <div className="col-6">
                                    <label htmlFor="svc-duration" className="form-label">Duration (min)</label>
                                    <input id="svc-duration" name="duration_min" type="number" min="5" step="5" className="form-control"
                                           required value={formData.duration_min} onChange={handleChange} />
                                </div>
                                <div className="col-6">
                                    <label htmlFor="svc-buffer" className="form-label">Clean-up (min)</label>
                                    <input id="svc-buffer" name="buffer_min" type="number" min="0" step="5" className="form-control"
                                           value={formData.buffer_min} onChange={handleChange} />
                                </div>
                                <div className="col-6">
                                    <label htmlFor="svc-price" className="form-label">Price (KES)</label>
                                    <input id="svc-price" name="price" type="number" min="1" className="form-control"
                                           required value={formData.price} onChange={handleChange} />
                                </div>
                                <div className="col-6">
                                    <label htmlFor="svc-deposit" className="form-label">Deposit (KES)</label>
                                    <input id="svc-deposit" name="deposit_override" type="number" min="1" className="form-control"
                                           placeholder="Default" value={formData.deposit_override} onChange={handleChange} />
                                </div>
                                <div className="col-12">
                                    <small className="text-muted">
                                        Leave deposit empty to use your usual rule. Clean-up time is blocked after each
                                        appointment so the next customer doesn't start late.
                                    </small>
                                </div>
                            </div>
                        </div>

                        <div className="modal-footer border-top-0 pt-0">
                            <button type="button" className="btn btn-light" onClick={onCancel}>Cancel</button>
                            <button type="submit" className="btn btn-brand" disabled={saving}>
                                {saving ? 'Saving...' : (service ? 'Save changes' : 'Add service')}
                            </button>
                        </div>
                    </form>
                </div>
            </div>
        </>
    );
}

export default ServiceForm;
