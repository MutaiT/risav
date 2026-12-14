function StaffList({ staff, onSelect }) {

    return (
        <div>
            <h2 className="step-title">Who would you like?</h2>
            <p className="step-sub">Pick a person, or let us find whoever is free.</p>

            <div className="d-grid gap-2">
                <button type="button" className="booking-option" onClick={() => onSelect('any')}>
                    <span className="booking-option-avatar booking-option-avatar-ink">
                        <i className="bi bi-stars"></i>
                    </span>
                    <span className="flex-grow-1">
                        <span className="fw-bold d-block">Anyone available</span>
                        <small className="text-muted">Shows the most free times</small>
                    </span>
                    <span className="booking-option-arrow"><i className="bi bi-arrow-right"></i></span>
                </button>

                {staff.map((member) => (
                    <button key={member.id} type="button" className="booking-option" onClick={() => onSelect(member.id)}>
                        <span className="booking-option-avatar">{member.name.charAt(0)}</span>
                        <span className="flex-grow-1 fw-bold">{member.name}</span>
                        <span className="booking-option-arrow"><i className="bi bi-arrow-right"></i></span>
                    </button>
                ))}
            </div>
        </div>
    );
}

export default StaffList;
