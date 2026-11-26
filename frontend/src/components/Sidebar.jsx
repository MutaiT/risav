import { useState } from 'react';

function Sidebar({ business, page, onLogout }) {

    const [copied, setCopied] = useState(false);

    const copyLink = async () => {
        try {
            await navigator.clipboard.writeText(business.booking_link);
            setCopied(true);
            setTimeout(() => setCopied(false), 2000);
        } catch {
            window.prompt('Copy your booking link:', business.booking_link);
        }
    };

    return (
        <div className="sidebar">

            <h4>
                <i className="bi bi-calendar2-check me-2 text-success"></i>
                BookPesa
            </h4>

            <a href="/dashboard" className={page === 'bookings' ? 'active' : ''}>
                <i className="bi bi-calendar-day me-2"></i>
                Bookings
            </a>

            <a href="/dashboard/setup" className={page === 'setup' ? 'active' : ''}>
                <i className="bi bi-sliders me-2"></i>
                Services &amp; hours
            </a>

            <a href={`/b/${business.slug}`} target="_blank" rel="noreferrer">
                <i className="bi bi-box-arrow-up-right me-2"></i>
                My booking page
            </a>

            <button type="button" className="sidebar-link" onClick={copyLink}>
                <i className={`bi ${copied ? 'bi-check2' : 'bi-link-45deg'} me-2`}></i>
                {copied ? 'Link copied' : 'Copy booking link'}
            </button>

            <button type="button" className="sidebar-link" onClick={onLogout}>
                <i className="bi bi-box-arrow-right me-2"></i>
                Logout
            </button>

        </div>
    );
}

export default Sidebar;
