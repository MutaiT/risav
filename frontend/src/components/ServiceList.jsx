import { duration, kes } from '../format';

function ServiceList({ services, onSelect }) {

    if (services.length === 0) {
        return <p className="text-muted mb-0">This business has no services to book yet.</p>;
    }

    return (
        <div>
            <h2 className="step-title">Choose a service</h2>
            <p className="step-sub">Prices include the deposit you pay now to hold your slot.</p>

            <div className="d-grid gap-2">
                {services.map((service) => (
                    <button
                        key={service.id}
                        type="button"
                        className="booking-option"
                        onClick={() => onSelect(service)}
                    >
                        <div className="flex-grow-1">
                            <div className="fw-bold">{service.name}</div>
                            <small className="text-muted">
                                <i className="bi bi-clock me-1"></i>
                                {duration(service.duration_min)}
                            </small>
                            {service.description && (
                                <div className="small text-muted mt-1">{service.description}</div>
                            )}
                        </div>
                        <div className="text-end text-nowrap">
                            <div className="booking-price">{kes(service.price)}</div>
                            <span className="booking-deposit-tag">{kes(service.deposit)} deposit</span>
                        </div>
                        <span className="booking-option-arrow"><i className="bi bi-arrow-right"></i></span>
                    </button>
                ))}
            </div>
        </div>
    );
}

export default ServiceList;
