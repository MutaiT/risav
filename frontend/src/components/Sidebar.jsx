import { useState } from 'react';

import BrandLogo from './BrandLogo';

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

            <div className="sidebar-brand">
                <BrandLogo light />
                <small title={business.name}>{business.name}</small>
            </div>

            <div className="sidebar-section-label">Manage</div>
            <a href="/dashboard" className={page === 'bookings' ? 'active' : ''}>
                <i className="bi bi-calendar-day"></i>
                Bookings
            </a>

            <a href="/dashboard/setup" className={page === 'setup' ? 'active' : ''}>
                <i className="bi bi-sliders"></i>
                Services &amp; hours
            </a>

            <div className="sidebar-section-label">Booking link</div>
            <a href={business.booking_link} target="_blank" rel="noreferrer">
                <i className="bi bi-box-arrow-up-right"></i>
                My booking page
            </a>

            <button type="button" className="sidebar-link" onClick={copyLink}>
                <i className={`bi ${copied ? 'bi-check2' : 'bi-link-45deg'}`}></i>
                {copied ? 'Link copied' : 'Copy booking link'}
            </button>

            <div className="sidebar-footer">
                <button type="button" className="sidebar-link" onClick={onLogout}>
                    <i className="bi bi-box-arrow-right"></i>
                    Logout
                </button>
            </div>

        </div>
    );
}

export default Sidebar;
