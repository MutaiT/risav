import { useState } from 'react';

import BrandLogo from './BrandLogo';

function Sidebar({ business, role, page, open = false, onClose, onLogout }) {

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
        <div className={`sidebar ${open ? 'sidebar-open' : ''}`}>

            <div className="sidebar-brand d-flex align-items-center justify-content-between">
                <a href="/dashboard" className="text-decoration-none">
                    <BrandLogo light />
                </a>
                {onClose && (
                    <button
                        type="button"
                        className="mobile-close-btn d-md-none"
                        aria-label="Close menu"
                        onClick={onClose}
                    >
                        <i className="bi bi-x-lg"></i>
                    </button>
                )}
            </div>

            <div className="sidebar-business">
                <span className="sidebar-business-avatar">{business.name.charAt(0)}</span>
                <div className="min-w-0">
                    <div className="sidebar-business-name" title={business.name}>{business.name}</div>
                    <div className="sidebar-business-role">{role}</div>
                </div>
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
