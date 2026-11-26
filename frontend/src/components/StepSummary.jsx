import { duration, longDateTime } from '../format';

// Shows the choices made so far. Each row has a "Change" link back to its step.
function StepSummary({ service, staffLabel, showStaff, slot, onChange }) {

    if (!service) return null;

    return (
        <div className="card summary-card mb-4">
            <div className="card-body py-2">

                <SummaryRow
                    icon="bi-scissors"
                    text={`${service.name} · ${duration(service.duration_min)}`}
                    onChange={() => onChange('service')}
                />

                {showStaff && (
                    <SummaryRow icon="bi-person" text={staffLabel} onChange={() => onChange('staff')} />
                )}

                {slot && (
                    <SummaryRow icon="bi-clock" text={longDateTime(slot.start)} onChange={() => onChange('time')} />
                )}

            </div>
        </div>
    );
}

function SummaryRow({ icon, text, onChange }) {

    return (
        <div className="d-flex align-items-center justify-content-between py-1">
            <span>
                <i className={`bi ${icon} me-2 text-brand`}></i>
                {text}
            </span>
            <button type="button" className="btn btn-link btn-sm p-0" onClick={onChange}>
                Change
            </button>
        </div>
    );
}

export default StepSummary;
