import { useState } from 'react';

const WEEKDAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];

// One staff member: which services they do, and their working hours.
function StaffCard({ member, services, canEdit, onRename, onSetServices, onAddHours, onAddWeek, onDeleteHours }) {

    const [block, setBlock] = useState({ weekday: 0, start_time: '08:00', end_time: '18:00' });
    const [newName, setNewName] = useState(null);   // null = not renaming

    const handleRename = async (e) => {
        e.preventDefault();
        const ok = await onRename(newName.trim());
        if (ok) setNewName(null);
    };

    const toggleService = (serviceId) => {
        const ids = member.services.includes(serviceId)
            ? member.services.filter((id) => id !== serviceId)
            : [...member.services, serviceId];
        onSetServices(ids);
    };

    const handleAdd = (e) => {
        e.preventDefault();
        onAddHours({ ...block, weekday: Number(block.weekday) });
    };

    // The quickest way to get a new person bookable: Monday to Saturday, 08:00 to 18:00
    const addUsualWeek = () => {
        onAddWeek([0, 1, 2, 3, 4, 5].map((weekday) => ({ weekday, start_time: '08:00', end_time: '18:00' })));
    };

    return (
        <div className="card dashboard-card h-100">
            <div className="card-body">

                {/* The owner starts as their username, so let them put their real name */}
                {newName === null ? (
                    <h6 className="fw-bold mb-3 d-flex align-items-center">
                        <i className="bi bi-person-circle me-2 text-brand"></i>
                        {member.name}
                        {canEdit && (
                            <button type="button" className="btn btn-sm btn-link text-muted p-0 ms-2"
                                    aria-label={`Rename ${member.name}`} onClick={() => setNewName(member.name)}>
                                <i className="bi bi-pencil"></i>
                            </button>
                        )}
                    </h6>
                ) : (
                    <form className="d-flex gap-2 mb-3" onSubmit={handleRename}>
                        <label htmlFor={`rename-${member.id}`} className="visually-hidden">Name</label>
                        <input id={`rename-${member.id}`} className="form-control form-control-sm" required autoFocus
                               value={newName} onChange={(e) => setNewName(e.target.value)} />
                        <button type="submit" className="btn btn-sm btn-brand">Save</button>
                        <button type="button" className="btn btn-sm btn-outline-secondary" onClick={() => setNewName(null)}>
                            Cancel
                        </button>
                    </form>
                )}

                {/* Services this person does */}
                <p className="small text-muted mb-1">Does these services</p>
                <div className="d-flex flex-wrap gap-2 mb-3">
                    {services.filter((s) => s.is_active).map((service) => (
                        <div key={service.id} className="form-check form-check-inline me-0">
                            <input className="form-check-input" type="checkbox" id={`svc-${member.id}-${service.id}`}
                                   disabled={!canEdit}
                                   checked={member.services.includes(service.id)}
                                   onChange={() => toggleService(service.id)} />
                            <label className="form-check-label small" htmlFor={`svc-${member.id}-${service.id}`}>
                                {service.name}
                            </label>
                        </div>
                    ))}
                </div>

                {/* Working hours */}
                <p className="small text-muted mb-1">Working hours</p>
                {member.hours.length === 0 && (
                    <p className="small mb-2">
                        No hours yet, so customers can't book {member.name}.
                        {canEdit && (
                            <button type="button" className="btn btn-link btn-sm p-0 ms-1 align-baseline" onClick={addUsualWeek}>
                                Add Monday to Saturday, 08:00 to 18:00
                            </button>
                        )}
                    </p>
                )}
                <ul className="list-unstyled small mb-2">
                    {member.hours.map((hours) => (
                        <li key={hours.id} className="d-flex justify-content-between align-items-center py-1 border-bottom">
                            <span>
                                <strong className="d-inline-block hours-day">{WEEKDAYS[hours.weekday]}</strong>
                                {hours.start_time.slice(0, 5)} to {hours.end_time.slice(0, 5)}
                            </span>
                            {canEdit && (
                                <button type="button" className="btn btn-sm btn-link text-danger p-0"
                                        aria-label={`Remove ${WEEKDAYS[hours.weekday]} hours`}
                                        onClick={() => onDeleteHours(hours)}>
                                    <i className="bi bi-x-lg"></i>
                                </button>
                            )}
                        </li>
                    ))}
                </ul>

                {canEdit && (
                    <form className="d-flex flex-wrap gap-2 align-items-center" onSubmit={handleAdd}>
                        <select className="form-select form-select-sm w-auto" aria-label="Day"
                                value={block.weekday} onChange={(e) => setBlock({ ...block, weekday: e.target.value })}>
                            {WEEKDAYS.map((day, i) => <option key={day} value={i}>{day}</option>)}
                        </select>
                        <input type="time" className="form-control form-control-sm w-auto" aria-label="Start"
                               value={block.start_time} onChange={(e) => setBlock({ ...block, start_time: e.target.value })} />
                        <span className="small">to</span>
                        <input type="time" className="form-control form-control-sm w-auto" aria-label="End"
                               value={block.end_time} onChange={(e) => setBlock({ ...block, end_time: e.target.value })} />
                        <button type="submit" className="btn btn-sm btn-outline-secondary">Add hours</button>
                    </form>
                )}

            </div>
        </div>
    );
}

export default StaffCard;
