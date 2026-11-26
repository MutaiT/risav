import { duration, kes } from '../format';

function ServiceList({ services, onSelect }) {

    if (services.length === 0) {
        return <p className="text-muted">This business has no services to book yet.</p>;
    }

    return (
        <div>
            <h2 className="h6 step-title">Choose a service</h2>

            <div className="list-group">
                {services.map((service) => (
                    <button
                        key={service.id}
                        type="button"
                        className="list-group-item list-group-item-action py-3"
                        onClick={() => onSelect(service)}
                    >
                        <div className="d-flex justify-content-between align-items-start gap-3">
                            <div>
                                <div className="fw-semibold">{service.name}</div>
                                <small className="text-muted">
                                    <i className="bi bi-clock me-1"></i>
                                    {duration(service.duration_min)}
                                </small>
                                {service.description && (
                                    <div className="small text-muted mt-1">{service.description}</div>
                                )}
                            </div>
                            <div className="text-end text-nowrap">
                                <div className="fw-semibold">{kes(service.price)}</div>
                                <small className="text-brand">{kes(service.deposit)} deposit</small>
                            </div>
                        </div>
                    </button>
                ))}
            </div>
        </div>
    );
}

export default ServiceList;
