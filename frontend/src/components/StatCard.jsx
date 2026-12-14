function StatCard({ title, count, icon, variant = '' }) {

    const variantClass = variant ? `stat-card-${variant}` : '';

    return (
        <div className="col-lg-3 col-6">
            <div className={`stat-card ${variantClass}`}>
                <div className="d-flex justify-content-between align-items-start gap-2">
                    <div className="min-w-0">
                        <div className="stat-card-label">{title}</div>
                        <div className="stat-card-value">{count}</div>
                    </div>
                    <span className="stat-card-icon">
                        <i className={`bi ${icon}`}></i>
                    </span>
                </div>
            </div>
        </div>
    );
}

export default StatCard;
