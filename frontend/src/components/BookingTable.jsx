import { kes } from '../format';

const STATUS_STYLES = {
    pending_payment: 'bg-warning-subtle text-warning-emphasis',
    confirmed: 'bg-success-subtle text-success',
    completed: 'bg-secondary-subtle text-secondary',
    cancelled: 'bg-light text-muted border',
    no_show: 'bg-danger-subtle text-danger',
    expired: 'bg-light text-muted border',
};

function BookingTable({ bookings, showExpired, onToggleExpired, onComplete, onNoShow, onCancel, onMarkPaid }) {

    return (
        <div className="card table-card">
            <div className="card-body p-4">

                <div className="d-flex flex-wrap justify-content-between align-items-start gap-2 mb-3">
                    <div>
                        <h5 className="fw-bold mb-0">Bookings</h5>
                        <small className="text-muted">Updates on its own as customers book</small>
                    </div>
                    {/* Unpaid holds that ran out, for customers who paid by Paybill late */}
                    <div className="form-check form-switch">
                        <input className="form-check-input" type="checkbox" role="switch" id="show-expired"
                               checked={showExpired} onChange={onToggleExpired} />
                        <label className="form-check-label small" htmlFor="show-expired">Show expired holds</label>
                    </div>
                </div>

                {bookings === null && (
                    <div className="text-center py-4">
                        <div className="spinner-border spinner-border-sm text-brand" role="status"></div>
                    </div>
                )}

                {bookings && bookings.length === 0 && (
                    <p className="text-muted py-4 text-center mb-0">
                        <i className="bi bi-calendar me-2"></i>
                        No bookings on this day.
                    </p>
                )}

                {bookings && bookings.length > 0 && (
                    <div className="table-responsive">
                        <table className="table table-hover align-middle">
                            <thead>
                                <tr>
                                    <th>Time</th>
                                    <th>Customer</th>
                                    <th>Service</th>
                                    <th>Status</th>
                                    <th className="text-end">Paid</th>
                                    <th className="text-end">To collect</th>
                                    <th className="text-end">Actions</th>
                                </tr>
                            </thead>
                            <tbody>
                                {bookings.map((booking) => (
                                    <BookingRow
                                        key={booking.id}
                                        booking={booking}
                                        onComplete={onComplete}
                                        onNoShow={onNoShow}
                                        onCancel={onCancel}
                                        onMarkPaid={onMarkPaid}
                                    />
                                ))}
                            </tbody>
                        </table>
                    </div>
                )}

            </div>
        </div>
    );
}

function BookingRow({ booking, onComplete, onNoShow, onCancel, onMarkPaid }) {

    const start = new Date(booking.start);
    const time = start.toLocaleTimeString('en-KE', { hour: '2-digit', minute: '2-digit', hour12: false });
    const started = start <= new Date();
    const badgeStyle = STATUS_STYLES[booking.status] || 'bg-light text-muted';

    return (
        <tr>
            <td className="fw-semibold">{time}</td>

            <td>
                {booking.customer}
                {booking.no_show_count > 0 && (
                    <span className="badge rounded-pill bg-danger-subtle text-danger fw-medium ms-2" title="Missed appointments before">
                        {booking.no_show_count} no-show{booking.no_show_count > 1 ? 's' : ''}
                    </span>
                )}
                <small className="d-block text-muted">{booking.customer_phone} · {booking.code}</small>
            </td>

            <td>
                {booking.service}
                <small className="d-block text-muted">with {booking.staff}</small>
            </td>

            <td>
                <span className={`badge rounded-pill fw-medium px-2 py-1 ${badgeStyle}`}>{booking.status_label}</span>
            </td>

            <td className="text-end text-nowrap">
                {kes(booking.paid)}
                {booking.credit_applied > 0 && (
                    <small className="d-block text-success">+ {kes(booking.credit_applied)} credit</small>
                )}
            </td>
            <td className="text-end text-nowrap">
                {booking.status === 'confirmed' ? kes(booking.balance_due) : '–'}
            </td>

            <td className="text-end text-nowrap">

                {booking.status === 'confirmed' && (
                    <>
                        <button type="button" className="btn btn-sm btn-success me-1" onClick={() => onComplete(booking)}>
                            <i className="bi bi-check2 me-1"></i>Done
                        </button>
                        <button type="button" className="btn btn-sm btn-outline-danger me-1"
                                disabled={!started}
                                title={started ? 'Customer did not come' : 'Available once the appointment has started'}
                                onClick={() => onNoShow(booking)}>
                            No-show
                        </button>
                    </>
                )}

                {(booking.status === 'pending_payment' || booking.status === 'expired') && (
                    <button type="button" className="btn btn-sm btn-outline-success me-1" onClick={() => onMarkPaid(booking)}>
                        <i className="bi bi-cash me-1"></i>Mark paid
                    </button>
                )}

                {(booking.status === 'confirmed' || booking.status === 'pending_payment') && (
                    <button type="button" className="btn btn-sm btn-outline-secondary" onClick={() => onCancel(booking)}>
                        Cancel
                    </button>
                )}

            </td>
        </tr>
    );
}

export default BookingTable;
