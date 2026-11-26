import { useState } from 'react';

import { kes } from '../format';

// A Bootstrap-styled modal controlled by React (no Bootstrap JavaScript needed).
// Used for the two actions that need a choice first: cancel and mark paid.
function ActionModal({ action, onConfirm, onClose }) {

    const { kind, booking } = action;
    const [by, setBy] = useState('customer');
    const [method, setMethod] = useState('paybill');
    const [receipt, setReceipt] = useState('');
    const [sending, setSending] = useState(false);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setSending(true);
        await onConfirm(kind === 'cancel' ? { by } : { method, mpesa_receipt: receipt });
        setSending(false);
    };

    return (
        <>
            <div className="modal d-block" tabIndex="-1" role="dialog" aria-modal="true">
                <div className="modal-dialog modal-dialog-centered">
                    <form className="modal-content" onSubmit={handleSubmit}>

                        <div className="modal-header">
                            <h5 className="modal-title">
                                {kind === 'cancel' ? 'Cancel' : 'Mark deposit paid'}: {booking.code}
                            </h5>
                            <button type="button" className="btn-close" aria-label="Close" onClick={onClose}></button>
                        </div>

                        <div className="modal-body">
                            <p className="mb-3">
                                {booking.customer}, {booking.service} with {booking.staff}
                            </p>

                            {kind === 'cancel' && (
                                <>
                                    <p className="small text-muted">Who is cancelling?</p>
                                    <div className="form-check">
                                        <input className="form-check-input" type="radio" id="by-customer" name="by"
                                               checked={by === 'customer'} onChange={() => setBy('customer')} />
                                        <label className="form-check-label" htmlFor="by-customer">
                                            The customer
                                            <small className="d-block text-muted">
                                                Their deposit becomes credit or is kept, depending on how early they cancel
                                            </small>
                                        </label>
                                    </div>
                                    <div className="form-check mt-2">
                                        <input className="form-check-input" type="radio" id="by-business" name="by"
                                               checked={by === 'business'} onChange={() => setBy('business')} />
                                        <label className="form-check-label" htmlFor="by-business">
                                            We are
                                            <small className="d-block text-muted">The customer always gets their deposit as credit</small>
                                        </label>
                                    </div>
                                </>
                            )}

                            {kind === 'mark-paid' && (
                                <>
                                    <p className="small text-muted">
                                        Use this when the customer paid the {kes(booking.deposit_amount)} deposit
                                        by Paybill (account {booking.code}) or in cash.
                                    </p>
                                    <div className="mb-3">
                                        <label htmlFor="method" className="form-label">How did they pay?</label>
                                        <select id="method" className="form-select" value={method}
                                                onChange={(e) => setMethod(e.target.value)}>
                                            <option value="paybill">M-Pesa Paybill</option>
                                            <option value="cash">Cash</option>
                                        </select>
                                    </div>
                                    {method === 'paybill' && (
                                        <div>
                                            <label htmlFor="receipt" className="form-label">M-Pesa receipt (from the SMS)</label>
                                            <input id="receipt" className="form-control text-uppercase" placeholder="e.g. UKQ9A3QJD8"
                                                   required value={receipt} onChange={(e) => setReceipt(e.target.value)} />
                                        </div>
                                    )}
                                </>
                            )}
                        </div>

                        <div className="modal-footer">
                            <button type="button" className="btn btn-light" onClick={onClose}>Back</button>
                            <button type="submit" className={`btn ${kind === 'cancel' ? 'btn-danger' : 'btn-brand'}`} disabled={sending}>
                                {kind === 'cancel' ? 'Cancel booking' : 'Confirm booking'}
                            </button>
                        </div>

                    </form>
                </div>
            </div>
            <div className="modal-backdrop show"></div>
        </>
    );
}

export default ActionModal;
