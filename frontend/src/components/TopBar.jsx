function TopBar({ me, day, onChangeDay, onToday }) {

    const isToday = day.toDateString() === new Date().toDateString();
    const dayLabel = day.toLocaleDateString('en-KE', { weekday: 'long', day: 'numeric', month: 'long' });

    return (
        <div className="d-flex flex-wrap justify-content-between align-items-end gap-3 mb-4">

            <div>
                <span className="eyebrow eyebrow-brand">Dashboard</span>
                <h1 className="page-title mt-1 mb-1">{me.business.name}</h1>
                <p className="text-muted mb-0">Welcome back, {me.name}</p>
            </div>

            <div className="d-flex align-items-center gap-2">
                <div className="day-switcher">
                    <button type="button" className="day-switcher-btn" aria-label="Previous day" onClick={() => onChangeDay(-1)}>
                        <i className="bi bi-chevron-left"></i>
                    </button>
                    <div className="text-center day-label px-1">
                        <strong className="small">{isToday ? 'Today' : dayLabel}</strong>
                        {isToday && <small className="d-block text-muted" style={{ fontSize: '11px' }}>{dayLabel}</small>}
                    </div>
                    <button type="button" className="day-switcher-btn" aria-label="Next day" onClick={() => onChangeDay(1)}>
                        <i className="bi bi-chevron-right"></i>
                    </button>
                </div>
                {!isToday && (
                    <button type="button" className="btn btn-soft btn-sm px-3" onClick={onToday}>Today</button>
                )}
            </div>

        </div>
    );
}

export default TopBar;
