import { duration, kes } from '../format';

function ServiceList({ services, onSelect }) {

    if (services.length === 0) {
        return <p className="text-muted">This business has no services to book yet.</p>;
    }

    return (
        <div>
            <h2 className="h6 step-title">Choose a service</h2>

            <div className="d-flex flex-column gap-2">
                {services.map((service) => (
                    <button
                        key={service.id}
                        type="button"
                        className="booking-service-item text-start"
                        onClick={() => onSelect(service)}
                    >
                        <div className="d-flex justify-content-between align-items-center gap-3">
                            <div>
                                <div className="fw-semibold text-dark">{service.name}</div>
                                <small className="text-muted">
                                    <i className="bi bi-clock me-1"></i>
                                    {duration(service.duration_min)}
                                </small>
                                {service.description && (
                                    <div className="small text-muted mt-1">{service.description}</div>
                                )}
                            </div>
                            <div className="d-flex align-items-center gap-3">
                                <div className="text-end text-nowrap">
                                    <div className="fw-semibold text-dark">{kes(service.price)}</div>
                                    <small className="text-brand fw-medium">{kes(service.deposit)} deposit</small>
                                </div>
                                <i className="bi bi-chevron-right text-muted"></i>
                            </div>
                        </div>
                    </button>
                ))}
            </div>
        </div>
    );
}

export default ServiceList;
