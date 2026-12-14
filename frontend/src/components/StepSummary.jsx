import { duration, longDateTime } from '../format';

function StepSummary({ service, staffLabel, showStaff, slot, onChange }) {

    if (!service) return null;

    return (
        <div className="summary-card px-3 mb-4">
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
    );
}

function SummaryRow({ icon, text, onChange }) {

    return (
        <div className="summary-row d-flex align-items-center justify-content-between gap-3 py-2">
            <span className="small fw-semibold">
                <i className={`bi ${icon} me-2 text-brand`}></i>
                {text}
            </span>
            <button type="button" className="summary-change" onClick={onChange}>Change</button>
        </div>
    );
}

export default StepSummary;
