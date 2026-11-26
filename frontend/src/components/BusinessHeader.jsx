function BusinessHeader({ business }) {

    return (
        <div className="d-flex align-items-center gap-3 mb-4">

            <div className="brand-mark">
                {business.name.charAt(0)}
            </div>

            <div>
                <h1 className="h4 fw-bold mb-0">{business.name}</h1>
                {business.location && (
                    <small className="text-muted">
                        <i className="bi bi-geo-alt me-1"></i>
                        {business.location}
                    </small>
                )}
            </div>

        </div>
    );
}

export default BusinessHeader;
