function TopBar({ me, day, onChangeDay, onToday }) {

    const isToday = day.toDateString() === new Date().toDateString();
    const dayLabel = day.toLocaleDateString('en-KE', { weekday: 'long', day: 'numeric', month: 'long' });

    return (
        <div className="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-4">

            <div>
                <h3 className="fw-bold mb-1">{me.business.name}</h3>
                <p className="text-muted mb-0">Welcome back, {me.name}!</p>
            </div>

            {/* Move between days */}
            <div className="d-flex align-items-center gap-2">
                <button type="button" className="btn btn-light" aria-label="Previous day" onClick={() => onChangeDay(-1)}>
                    <i className="bi bi-chevron-left"></i>
                </button>
                <div className="text-center day-label">
                    <strong>{isToday ? 'Today' : dayLabel}</strong>
                    {isToday && <small className="d-block text-muted">{dayLabel}</small>}
                </div>
                <button type="button" className="btn btn-light" aria-label="Next day" onClick={() => onChangeDay(1)}>
                    <i className="bi bi-chevron-right"></i>
                </button>
                {!isToday && (
                    <button type="button" className="btn btn-outline-secondary btn-sm" onClick={onToday}>Today</button>
                )}
            </div>

        </div>
    );
}

export default TopBar;
