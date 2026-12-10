import { duration, kes } from '../format';

function ServiceTable({ services, canEdit, onEdit, onToggleActive }) {

    if (services.length === 0) {
        return <p className="text-muted mb-0">No services yet.</p>;
    }

    return (
        <div className="table-responsive">
            <table className="table align-middle mb-0">
                <thead>
                    <tr>
                        <th>Service</th>
                        <th>Time</th>
                        <th className="text-end">Price</th>
                        <th className="text-end">Deposit</th>
                        <th>On booking page</th>
                        {canEdit && <th className="text-end">Actions</th>}
                    </tr>
                </thead>
                <tbody>
                    {services.map((service) => (
                        <tr key={service.id} className={service.is_active ? '' : 'text-muted'}>
                            <td className="fw-semibold">{service.name}</td>
                            <td className="text-nowrap">
                                {duration(service.duration_min)}
                                {service.buffer_min > 0 && (
                                    <small className="d-block text-muted">+{service.buffer_min} min clean-up</small>
                                )}
                            </td>
                            <td className="text-end text-nowrap">{kes(service.price)}</td>
                            <td className="text-end text-nowrap">
                                {kes(service.deposit)}
                                {service.deposit_override === null && <small className="d-block text-muted">usual deposit</small>}
                            </td>
                            <td>
                                {service.is_active
                                    ? <span className="badge rounded-pill bg-success-subtle text-success fw-medium px-2 py-1">Shown</span>
                                    : <span className="badge rounded-pill bg-secondary-subtle text-secondary fw-medium px-2 py-1">Hidden</span>}
                            </td>
                            {canEdit && (
                                <td className="text-end text-nowrap">
                                    <button type="button" className="btn btn-sm btn-outline-secondary me-1" onClick={() => onEdit(service)}>
                                        Edit
                                    </button>
                                    <button type="button" className="btn btn-sm btn-light" onClick={() => onToggleActive(service)}>
                                        {service.is_active ? 'Hide' : 'Show'}
                                    </button>
                                </td>
                            )}
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
}

export default ServiceTable;
