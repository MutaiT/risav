// Signature risav logo: R-calendar-clock-swoosh mark + bold lowercase wordmark with red i-dot.
function BrandLogo({ light = false, showTagline = false }) {
    const fg = light ? '#ffffff' : '#111111';
    const cutout = light ? '#111111' : '#ffffff';
    const red = '#ef232a';

    return (
        <span className={`risav-wordmark ${light ? 'risav-wordmark-light' : ''}`}>
            <svg className="risav-mark" width="34" height="34" viewBox="0 0 64 64" fill="none" aria-hidden="true">
                {/* Outer R-calendar silhouette */}
                <path
                    d="M14 14C14 9.58 17.58 6 22 6H42C51.94 6 58 12.6 58 22.5C58 30.8 53.2 36.8 45.2 38.7L55.5 56H42.2L33.5 40.5H25V56H14V14Z"
                    fill={fg}
                />
                {/* Top calendar binding rings */}
                <rect x="20" y="1" width="6" height="12" rx="3" fill={fg} stroke={cutout} strokeWidth="2.2" />
                <rect x="37" y="1" width="6" height="12" rx="3" fill={fg} stroke={cutout} strokeWidth="2.2" />

                {/* Inner calendar window cutout */}
                <rect x="19" y="15" width="30" height="19" rx="5" fill={cutout} />

                {/* Calendar day grid (3x2) */}
                <rect x="22" y="19" width="3.5" height="3.5" rx="0.8" fill={fg} />
                <rect x="27" y="19" width="3.5" height="3.5" rx="0.8" fill={fg} />
                <rect x="32" y="19" width="3.5" height="3.5" rx="0.8" fill={fg} />
                <rect x="22" y="24.5" width="3.5" height="3.5" rx="0.8" fill={fg} />
                <rect x="27" y="24.5" width="3.5" height="3.5" rx="0.8" fill={fg} />
                <rect x="32" y="24.5" width="3.5" height="3.5" rx="0.8" fill={fg} />

                {/* Red clock inside the calendar */}
                <circle cx="42.5" cy="24.5" r="5.5" stroke={red} strokeWidth="2.2" />
                <path d="M42.5 21.5V24.5L44.6 25.8" stroke={red} strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />

                {/* Dynamic red swoosh across the lower-left */}
                <path
                    d="M7 57C12 43 22 36 39 35.5C27 40 20 46 15.5 57H7Z"
                    fill={red}
                />
            </svg>

            <span className="risav-wordmark-text">
                <span className="risav-name">
                    r<span className="risav-i">ı</span>sav
                </span>
                {showTagline && (
                    <span className="risav-tagline">
                        Reserve. <span className="risav-tagline-accent">Book.</span> Grow.
                    </span>
                )}
            </span>
        </span>
    );
}

export default BrandLogo;
