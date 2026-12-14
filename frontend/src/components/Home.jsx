import BrandLogo from './BrandLogo';

const STEPS = [
    {
        no: '01',
        title: 'Add your services and hours',
        text: 'Prices, how long each takes, who does it and when they work. Choose a fixed or percentage deposit.',
    },
    {
        no: '02',
        title: 'Share your booking link',
        text: 'Put it in your Instagram bio or WhatsApp status. Clients only ever see times that are really free.',
    },
    {
        no: '03',
        title: 'Clients pay, the slot is theirs',
        text: 'An M-Pesa prompt pops up on their phone. Once they pay, the booking lands on your dashboard.',
    },
];

const FEATURES = [
    {
        icon: 'bi-phone-vibrate',
        title: 'M-Pesa prompt, no typing',
        text: 'Clients just enter their PIN. Airtel and Telkom numbers get Paybill instructions instead.',
    },
    {
        icon: 'bi-calendar2-x',
        title: 'No double-booking',
        text: 'Two clients can never get the same time, even if they tap at the same second.',
    },
    {
        icon: 'bi-arrow-repeat',
        title: 'Cancel early, keep credit',
        text: 'You set the cancellation window. Early cancellations become credit for their next visit.',
    },
    {
        icon: 'bi-person-x',
        title: 'No-shows on record',
        text: 'Mark a no-show and keep the deposit. Repeat no-shows are flagged the next time they book.',
    },
    {
        icon: 'bi-people',
        title: 'Solo or a whole team',
        text: 'Each person has their own services and hours. Clients pick someone or take anyone free.',
    },
];

const AUDIENCE = ['Braiders', 'Salons', 'Barbers', 'Lash artists', 'Nail techs', 'Makeup artists', 'Photographers'];

function Home() {
    return (
        <div className="d-flex flex-column min-vh-100">

            <nav className="lp-nav">
                <div className="container d-flex align-items-center">
                    <a href="/" className="text-decoration-none">
                        <BrandLogo light />
                    </a>
                    <div className="d-flex align-items-center gap-1 ms-auto">
                        <a className="lp-nav-link d-none d-sm-inline" href="#how">How it works</a>
                        <a className="lp-nav-link" href="/login/">Log in</a>
                        <a className="btn btn-brand ms-2" href="/signup/">Start free</a>
                    </div>
                </div>
            </nav>

            <main className="flex-grow-1">

                <section className="lp-hero">
                    <div className="container">
                        <div className="row align-items-center g-5">
                            <div className="col-lg-7">
                                <span className="lp-pill mb-4">
                                    <span className="lp-pill-tag">NEW</span>
                                    Kenya's appointment platform with M-Pesa deposits
                                </span>
                                <h1 className="lp-title mt-4">
                                    Clients pay to book.
                                    <br />
                                    <span className="lp-title-accent">No more no&#8209;shows.</span>
                                </h1>
                                <p className="lp-lead mt-4">
                                    One booking link for your salon, barbershop or studio. Clients pick a time and pay
                                    the deposit by M-Pesa, straight to your own Paybill or Till.
                                </p>
                                <div className="d-flex flex-wrap gap-3 mt-4 pt-2">
                                    <a href="/signup/" className="btn btn-brand btn-lg">
                                        Create your booking link
                                        <i className="bi bi-arrow-right ms-2"></i>
                                    </a>
                                    <a href="/b/demo-braids-studio" className="btn btn-ghost-light btn-lg">
                                        <i className="bi bi-play-circle me-2"></i>Try the demo
                                    </a>
                                </div>
                                <div className="lp-checks mt-4 pt-2">
                                    <span><i className="bi bi-check-circle-fill"></i>Free to start</span>
                                    <span><i className="bi bi-check-circle-fill"></i>No card needed</span>
                                    <span><i className="bi bi-check-circle-fill"></i>Set up in five minutes</span>
                                </div>
                            </div>

                            <div className="col-lg-5" aria-hidden="true">
                                <div className="lp-visual">
                                    <div className="lp-float lp-float-1">
                                        <span className="lp-float-icon bg-success-subtle text-success">
                                            <i className="bi bi-check-lg"></i>
                                        </span>
                                        <span>
                                            <strong className="d-block">Deposit received</strong>
                                            <span className="text-muted">KES 500 · M-Pesa</span>
                                        </span>
                                    </div>

                                    <div className="lp-phone">
                                        <div className="lp-phone-notch"></div>
                                        <div className="p-4">
                                            <p className="small text-muted mb-1">Demo Braids Studio</p>
                                            <h2 className="h5 fw-bold mb-3">Knotless braids, medium</h2>
                                            <p className="small mb-1">
                                                <i className="bi bi-calendar3 me-2 text-brand"></i>Saturday, 09:00
                                            </p>
                                            <p className="small mb-3">
                                                <i className="bi bi-person me-2 text-brand"></i>with Wanjiru
                                            </p>
                                            <div className="d-flex justify-content-between small lp-phone-total pt-2">
                                                <span>Price</span>
                                                <span>KES 4,500</span>
                                            </div>
                                            <div className="d-flex justify-content-between fw-bold mb-3">
                                                <span>Deposit now</span>
                                                <span className="text-brand">KES 500</span>
                                            </div>
                                            <div className="rounded-4 bg-ink text-white p-3 text-center">
                                                <div className="spinner-border spinner-border-sm text-danger mb-2" role="status"></div>
                                                <p className="small fw-bold mb-0">Check your phone</p>
                                                <p className="small mb-0" style={{ color: '#a3a3a3' }}>Enter your M-Pesa PIN</p>
                                            </div>
                                            <p className="small text-muted text-center mt-3 mb-0">Slot held for 9:42</p>
                                        </div>
                                    </div>

                                    <div className="lp-float lp-float-2">
                                        <span className="lp-float-icon bg-brand-soft text-brand">
                                            <i className="bi bi-calendar-check"></i>
                                        </span>
                                        <span>
                                            <strong className="d-block">Slot confirmed</strong>
                                            <span className="text-muted">Sat 09:00 · Wanjiru</span>
                                        </span>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </section>

                <section className="lp-strip">
                    <div className="container">
                        <div className="lp-strip-items">
                            {AUDIENCE.map((label) => <span key={label}>{label}</span>)}
                        </div>
                    </div>
                </section>

                <section id="how" className="lp-section">
                    <div className="container">
                        <div className="row align-items-end g-4 mb-5">
                            <div className="col-lg-6">
                                <span className="eyebrow eyebrow-brand">How it works</span>
                                <h2 className="lp-section-title mt-2 mb-0">Three steps. The deposit is already in your M-Pesa.</h2>
                            </div>
                            <div className="col-lg-5 offset-lg-1">
                                <p className="text-muted mb-0">
                                    No app to download, for you or your clients. Your booking link works in any phone
                                    browser, and the money never passes through us.
                                </p>
                            </div>
                        </div>
                        <div className="row g-4">
                            {STEPS.map((step) => (
                                <div key={step.no} className="col-md-4">
                                    <div className="lp-step">
                                        <div className="lp-step-no">{step.no}</div>
                                        <h3 className="h5 fw-bold">{step.title}</h3>
                                        <p className="text-muted mb-0">{step.text}</p>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </div>
                </section>

                <section className="lp-section pt-0">
                    <div className="container">
                        <div className="row align-items-center g-5">
                            <div className="col-lg-5">
                                <span className="eyebrow eyebrow-brand">Your own link</span>
                                <h2 className="lp-section-title mt-2">A booking page with your name on it.</h2>
                                <p className="text-muted mt-3">
                                    Every business gets its own address the moment it signs up. Share it anywhere your
                                    clients already find you.
                                </p>
                                <ul className="list-unstyled mt-4 mb-0 d-grid gap-2">
                                    <li><i className="bi bi-check2 text-brand me-2"></i>Works on every phone, no app</li>
                                    <li><i className="bi bi-check2 text-brand me-2"></i>Shows only times that are really free</li>
                                    <li><i className="bi bi-check2 text-brand me-2"></i>Deposits go to your own Paybill or Till</li>
                                </ul>
                            </div>
                            <div className="col-lg-7" aria-hidden="true">
                                <div className="lp-browser">
                                    <div className="lp-browser-bar">
                                        <div className="lp-browser-dots"><span></span><span></span><span></span></div>
                                        <div className="lp-browser-url">
                                            <i className="bi bi-lock-fill me-2"></i>
                                            <strong>yourshop</strong>.risav.co.ke
                                        </div>
                                    </div>
                                    <div className="p-4">
                                        <div className="d-flex align-items-center gap-3 mb-4">
                                            <div className="bk-avatar" style={{ width: 48, height: 48, fontSize: '1.3rem', borderRadius: 14 }}>Y</div>
                                            <div>
                                                <div className="fw-bold">Your Shop</div>
                                                <small className="text-muted"><i className="bi bi-geo-alt me-1"></i>Nairobi</small>
                                            </div>
                                        </div>
                                        <div className="d-grid gap-2">
                                            <div className="lp-mini-service">
                                                <span><strong>Haircut &amp; beard</strong><br /><small className="text-muted">45 min</small></span>
                                                <span className="text-end"><strong>KES 800</strong><br /><small className="text-brand fw-bold">KES 200 deposit</small></span>
                                            </div>
                                            <div className="lp-mini-service">
                                                <span><strong>Knotless braids</strong><br /><small className="text-muted">5 h</small></span>
                                                <span className="text-end"><strong>KES 4,500</strong><br /><small className="text-brand fw-bold">KES 500 deposit</small></span>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </section>

                <section className="lp-section lp-dark">
                    <div className="container">
                        <div className="text-center mb-5">
                            <span className="eyebrow eyebrow-brand">Features</span>
                            <h2 className="lp-section-title mt-2">Built for how you already get paid.</h2>
                            <p className="lp-sub mx-auto mt-3" style={{ maxWidth: 560 }}>
                                Everything a busy chair or studio needs to stop losing afternoons to clients who don't show up.
                            </p>
                        </div>
                        <div className="row g-4">
                            <div className="col-lg-8">
                                <div className="lp-feature lp-feature-wide">
                                    <span className="lp-feature-icon"><i className="bi bi-bank"></i></span>
                                    <h3 className="h4 fw-bold">Paid to you directly</h3>
                                    <p className="mb-0" style={{ maxWidth: 460 }}>
                                        Deposits go straight to your own Paybill or Till. risav never holds your money,
                                        so there are no payouts to wait for.
                                    </p>
                                </div>
                            </div>
                            {FEATURES.map((feat) => (
                                <div key={feat.title} className="col-md-6 col-lg-4">
                                    <div className="lp-feature">
                                        <span className="lp-feature-icon"><i className={`bi ${feat.icon}`}></i></span>
                                        <h3 className="h5 fw-bold">{feat.title}</h3>
                                        <p className="mb-0">{feat.text}</p>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </div>
                </section>

                <section className="lp-section">
                    <div className="container">
                        <div className="lp-cta text-center">
                            <h2 className="lp-section-title mx-auto" style={{ maxWidth: 680 }}>
                                Stop losing afternoons to clients who don't come.
                            </h2>
                            <p className="mt-3 mb-4" style={{ color: '#a3a3a3' }}>
                                Your booking link is ready as soon as you sign up.
                            </p>
                            <div className="d-flex flex-wrap justify-content-center gap-3">
                                <a href="/signup/" className="btn btn-brand btn-lg">
                                    Create your booking link
                                    <i className="bi bi-arrow-right ms-2"></i>
                                </a>
                                <a href="/login/" className="btn btn-ghost-light btn-lg">Log in</a>
                            </div>
                        </div>
                    </div>
                </section>
            </main>

            <footer className="lp-footer">
                <div className="container d-flex flex-wrap justify-content-between align-items-center gap-3">
                    <BrandLogo light showTagline />
                    <div className="d-flex flex-wrap gap-4">
                        <a href="#how">How it works</a>
                        <a href="/b/demo-braids-studio">Demo</a>
                        <a href="/login/">Log in</a>
                        <a href="/signup/">Sign up</a>
                    </div>
                    <span>&copy; {new Date().getFullYear()} risav · Made in Kenya</span>
                </div>
            </footer>
        </div>
    );
}

export default Home;
