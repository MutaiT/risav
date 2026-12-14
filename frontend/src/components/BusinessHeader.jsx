function BusinessHeader({ business }) {

    return (
        <div className="d-flex align-items-center gap-3">
            <div className="bk-avatar">{business.name.charAt(0)}</div>
            <div className="min-w-0">
                <h1 className="bk-business-name mb-1">{business.name}</h1>
                {business.location && (
                    <div className="bk-meta">
                        <i className="bi bi-geo-alt me-1"></i>
                        {business.location}
                    </div>
                )}
            </div>
        </div>
    );
}

export default BusinessHeader;
