import { useCallback, useEffect, useState } from 'react';

import { apiDelete, apiGet, apiPatch, apiPost } from '../api';
import PolicyCard from './PolicyCard';
import ServiceForm from './ServiceForm';
import ServiceTable from './ServiceTable';
import StaffCard from './StaffCard';

// Everything a new business needs before customers can book:
// services, the people who do them, and when those people work.
function SetupView({ me }) {

    const [services, setServices] = useState(null);
    const [staff, setStaff] = useState(null);
    const [policy, setPolicy] = useState(null);
    const [tab, setTab] = useState('services');         // 'services' | 'staff' | 'policy'
    const [message, setMessage] = useState(null);       // { type, text }
    const [editing, setEditing] = useState(null);       // the service being edited, or null
    const [showServiceForm, setShowServiceForm] = useState(false);
    const [newStaffName, setNewStaffName] = useState('');

    // Staff accounts can look but not change anything (the API enforces this too)
    const canEdit = me.role === 'owner';

    const load = useCallback(() => {
        return Promise.all([apiGet('/api/services/'), apiGet('/api/staff/'), apiGet('/api/policy/')])
            .then(([serviceList, staffList, policyData]) => {
                setServices(serviceList);
                setStaff(staffList);
                setPolicy(policyData);
            })
            .catch((error) => setMessage({ type: 'danger', text: error.message }));
    }, []);

    useEffect(() => {
        load();
    }, [load]);

    // Every change goes through here: call the API, show the result, reload the lists
    const save = async (promise, successText) => {
        try {
            await promise;
            await load();   // reload first, so the message appears with the new numbers
            setMessage({ type: 'success', text: successText });
            return true;
        } catch (error) {
            setMessage({ type: 'danger', text: error.message });
            return false;
        }
    };

    const saveService = async (data) => {
        const ok = editing
            ? await save(apiPatch(`/api/services/${editing.id}/`, data), `${data.name} updated.`)
            : await save(apiPost('/api/services/', data), `${data.name} added.`);
        if (ok) {
            setEditing(null);
            setShowServiceForm(false);
        }
    };

    const addStaff = async (e) => {
        e.preventDefault();
        const ok = await save(apiPost('/api/staff/', { name: newStaffName }), `${newStaffName} added.`);
        if (ok) setNewStaffName('');
    };

    if (!services || !staff || !policy) {
        return (
            <div className="py-5 text-center">
                {message
                    ? <div className="alert alert-danger d-inline-block">{message.text}</div>
                    : <div className="spinner-border text-brand" role="status"></div>}
            </div>
        );
    }

    // Warn about the things that stop customers from booking
    const activeServices = services.filter((s) => s.is_active);
    const nobodyWorks = staff.every((member) => member.hours.length === 0);
    const unassigned = activeServices.filter((s) => !staff.some((m) => m.is_active && m.services.includes(s.id)));

    return (
        <>
            <div className="d-flex flex-wrap justify-content-between align-items-end gap-3 mb-4">
                <div>
                    <h3 className="fw-bold mb-1">Services &amp; hours</h3>
                    <p className="text-muted mb-0">Manage what customers can book, who does it, and your deposit rules.</p>
                </div>

                <div className="setup-tabs" role="tablist" aria-label="Setup sections">
                    <button
                        type="button"
                        role="tab"
                        aria-selected={tab === 'services'}
                        className={`setup-tab ${tab === 'services' ? 'active' : ''}`}
                        onClick={() => setTab('services')}
                    >
                        Services
                        <span className="setup-tab-count">{services.length}</span>
                    </button>
                    <button
                        type="button"
                        role="tab"
                        aria-selected={tab === 'staff'}
                        className={`setup-tab ${tab === 'staff' ? 'active' : ''}`}
                        onClick={() => setTab('staff')}
                    >
                        Staff &amp; hours
                        <span className="setup-tab-count">{staff.length}</span>
                    </button>
                    <button
                        type="button"
                        role="tab"
                        aria-selected={tab === 'policy'}
                        className={`setup-tab ${tab === 'policy' ? 'active' : ''}`}
                        onClick={() => setTab('policy')}
                    >
                        Deposit rules
                    </button>
                </div>
            </div>

            {message && (
                <div className={`alert alert-${message.type} alert-dismissible`} role="status">
                    {message.text}
                    <button type="button" className="btn-close" aria-label="Close" onClick={() => setMessage(null)}></button>
                </div>
            )}

            {(activeServices.length === 0 || nobodyWorks || unassigned.length > 0) && (
                <div className="alert alert-warning mb-4">
                    <strong>Customers can't book everything yet:</strong>
                    <ul className="mb-0 mt-1">
                        {activeServices.length === 0 && <li>Add at least one service.</li>}
                        {nobodyWorks && (
                            <li>
                                Add working hours for at least one person in{' '}
                                <button type="button" className="btn btn-link btn-sm p-0 align-baseline" onClick={() => setTab('staff')}>
                                    Staff &amp; hours
                                </button>.
                            </li>
                        )}
                        {unassigned.map((s) => (
                            <li key={s.id}>
                                Nobody does <strong>{s.name}</strong> yet. Assign it in{' '}
                                <button type="button" className="btn btn-link btn-sm p-0 align-baseline" onClick={() => setTab('staff')}>
                                    Staff &amp; hours
                                </button>.
                            </li>
                        ))}
                    </ul>
                </div>
            )}

            {/* TAB 1: SERVICES */}
            {tab === 'services' && (
                <div className="card table-card">
                    <div className="card-body p-4">
                        <div className="d-flex flex-wrap justify-content-between align-items-center gap-2 mb-3">
                            <div>
                                <h5 className="fw-bold mb-0">Services</h5>
                                <small className="text-muted">Prices and deposits in KES</small>
                            </div>
                            {canEdit && (
                                <button type="button" className="btn btn-brand"
                                        onClick={() => { setEditing(null); setShowServiceForm(true); }}>
                                    <i className="bi bi-plus-lg me-1"></i>
                                    Add service
                                </button>
                            )}
                        </div>

                        <ServiceTable
                            services={services}
                            canEdit={canEdit}
                            onEdit={(service) => { setEditing(service); setShowServiceForm(true); }}
                            onToggleActive={(service) => save(
                                apiPatch(`/api/services/${service.id}/`, { is_active: !service.is_active }),
                                `${service.name} is now ${service.is_active ? 'hidden from' : 'shown on'} your booking page.`,
                            )}
                        />
                    </div>
                </div>
            )}

            {/* TAB 2: STAFF & HOURS */}
            {tab === 'staff' && (
                <>
                    <div className="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-3">
                        <div>
                            <h5 className="fw-bold mb-0">Staff and working hours</h5>
                            <small className="text-muted">Choose which services each person does and when they work</small>
                        </div>
                        {canEdit && (
                            <form className="d-flex gap-2" onSubmit={addStaff}>
                                <label htmlFor="new-staff" className="visually-hidden">New staff member's name</label>
                                <input id="new-staff" className="form-control" placeholder="Staff member name" required
                                       value={newStaffName} onChange={(e) => setNewStaffName(e.target.value)} />
                                <button type="submit" className="btn btn-brand text-nowrap">
                                    <i className="bi bi-person-plus me-1"></i>Add person
                                </button>
                            </form>
                        )}
                    </div>

                    <div className="row g-4">
                        {staff.map((member) => (
                            <div key={member.id} className="col-xl-6">
                                <StaffCard
                                    member={member}
                                    services={services}
                                    canEdit={canEdit}
                                    onRename={(name) => save(
                                        apiPatch(`/api/staff/${member.id}/`, { name }),
                                        `Renamed to ${name}.`,
                                    )}
                                    onSetServices={(ids) => save(
                                        apiPatch(`/api/staff/${member.id}/`, { services: ids }),
                                        `${member.name}'s services saved.`,
                                    )}
                                    onAddHours={(block) => save(
                                        apiPost(`/api/staff/${member.id}/hours/`, block),
                                        `Hours added for ${member.name}.`,
                                    )}
                                    onAddWeek={(blocks) => save(
                                        Promise.all(blocks.map((block) => apiPost(`/api/staff/${member.id}/hours/`, block))),
                                        `Monday to Saturday added for ${member.name}.`,
                                    )}
                                    onDeleteHours={(block) => save(
                                        apiDelete(`/api/hours/${block.id}/`),
                                        `Hours removed for ${member.name}.`,
                                    )}
                                />
                            </div>
                        ))}
                    </div>
                </>
            )}

            {/* TAB 3: DEPOSIT & CANCELLATION RULES */}
            {tab === 'policy' && (
                <PolicyCard
                    policy={policy}
                    canEdit={canEdit}
                    onSave={(data) => save(apiPatch('/api/policy/', data), 'Deposit and cancellation rules saved.')}
                />
            )}

            {showServiceForm && (
                <ServiceForm
                    key={editing ? editing.id : 'new'}
                    service={editing}
                    onSave={saveService}
                    onCancel={() => { setEditing(null); setShowServiceForm(false); }}
                />
            )}
        </>
    );
}

export default SetupView;
