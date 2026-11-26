function StaffList({ staff, onSelect }) {

    return (
        <div>
            <h2 className="h6 step-title">Who would you like?</h2>

            <div className="list-group">

                <button
                    type="button"
                    className="list-group-item list-group-item-action py-3"
                    onClick={() => onSelect('any')}
                >
                    <i className="bi bi-people me-2 text-brand"></i>
                    Anyone available
                    <small className="d-block text-muted ms-4">Shows the most free times</small>
                </button>

                {staff.map((member) => (
                    <button
                        key={member.id}
                        type="button"
                        className="list-group-item list-group-item-action py-3"
                        onClick={() => onSelect(member.id)}
                    >
                        <i className="bi bi-person me-2 text-brand"></i>
                        {member.name}
                    </button>
                ))}

            </div>
        </div>
    );
}

export default StaffList;
