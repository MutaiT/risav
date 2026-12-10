import BrandLogo from './BrandLogo';

const STEPS = [
    {
        no: '1',
        title: 'Add your services and hours',
        text: 'Prices, how long each takes, who does it and when they work. Choose a fixed or percentage deposit.',
    },
    {
        no: '2',
        title: 'Share your booking link',
        text: 'Put it in your Instagram bio or WhatsApp status. Clients only see times that are really free.',
    },
    {
        no: '3',
        title: 'Clients pay, the slot is theirs',
        text: 'An M-Pesa prompt pops up on their phone. Once they pay, the booking appears on your dashboard.',
    },
];

const FEATURES = [
    {
        icon: 'bi-bank',
        title: 'Paid to you directly',
        text: 'Deposits go to your own Paybill or Till. We never hold your money.',
    },
    {
        icon: 'bi-phone-vibrate',
        title: 'M-Pesa prompt, no typing',
        text: 'Clients just enter their PIN. Airtel numbers get Paybill instructions instead.',
    },
    {
        icon: 'bi-calendar2-x',
        title: 'No double-booking',
        text: 'Two clients can never get the same time, even if they tap at the same second.',
    },
    {
        icon: 'bi-arrow-repeat',
        title: 'Cancel early, keep credit',
        text: 'You set the cancellation window. Early cancellations become credit for next time.',
    },
    {
        icon: 'bi-person-x',
        title: 'No-shows on record',
        text: 'Mark a no-show and keep the deposit. Repeat no-shows are flagged next time they book.',
    },
    {
        icon: 'bi-people',
        title: 'Solo or a whole team',
        text: 'Each person has their own services and hours. Clients can pick someone or take anyone free.',
    },
];

const AUDIENCE = [
    'Braiders',
    'Salons',
    'Lash artists',
    'Nail techs',
    'Makeup artists',
    'Barbers',
    'Photographers',
];

function Home() {
    return (
        <div className="d-flex flex-column min-vh-100">
            <nav className="navbar navbar-expand-md bg-white border-bottom sticky-top">
                <div className="container py-1">
                    <a className="navbar-brand" href="/">
                        <BrandLogo />
                    </a>
                    <div className="d-flex align-items-center gap-2 ms-auto">
                        <a className="btn btn-link text-dark text-decoration-none px-3" href="/login/">
                            Log in
                        </a>
                        <a className="btn btn-brand btn-sm px-3 py-2" href="/signup/">
                            Start free
                        </a>
                    </div>
                </div>
            </nav>

            <main className="flex-grow-1">
                <section className="landing-hero border-bottom">
                    <div className="container py-5">
                        <div className="row align-items-center g-5 py-lg-4">
                            <div className="col-lg-6">
                                <span className="badge rounded-pill bg-brand-soft text-brand px-3 py-2 mb-3 fw-medium">
                                    For salons, braiders, lash and nail artists
                                </span>
                                <h1 className="display-5 fw-bold">
                                    Clients pay a deposit to book. No more no&#8209;shows.
                                </h1>
                                <p className="lead text-secondary mt-3">
                                    Share one booking link. Clients pick a time and pay the deposit by M-Pesa, straight to your
                                    own Paybill or Till. If they cancel early, the deposit becomes credit for next time.
                                </p>
                                <div className="d-flex flex-wrap gap-2 mt-4">
                                    <a href="/signup/" className="btn btn-brand btn-lg px-4">
                                        Create your booking link
                                    </a>
                                    <a href="/b/demo-braids-studio" className="btn btn-outline-secondary btn-lg px-4">
                                        <i className="bi bi-phone me-1"></i>Try a demo booking
                                    </a>
                                </div>
                                <p className="small text-secondary mt-3 mb-0">
                                    Free to start. No card needed. Set up in about five minutes.
                                </p>
                            </div>

                            <div className="col-lg-6" aria-hidden="true">
                                <div className="landing-phone">
                                    <div className="landing-phone-bar"></div>
                                    <div className="p-4">
                                        <p className="small text-secondary mb-1">Demo Braids Studio</p>
                                        <h2 className="h5 fw-bold mb-3">Knotless braids, medium</h2>
                                        <p className="small mb-1">
                                            <i className="bi bi-calendar3 me-2 text-brand"></i>Saturday, 09:00
                                        </p>
                                        <p className="small mb-3">
                                            <i className="bi bi-person me-2 text-brand"></i>with Wanjiru
                                        </p>
                                        <div className="d-flex justify-content-between small landing-phone-total pt-2">
                                            <span>Price</span>
                                            <span>KES 4,500</span>
                                        </div>
                                        <div className="d-flex justify-content-between fw-bold mb-3">
                                            <span>Deposit now</span>
                                            <span className="text-brand">KES 500</span>
                                        </div>
                                        <div className="rounded-3 bg-brand-soft p-3 text-center">
                                            <div className="spinner-border spinner-border-sm text-brand mb-2" role="status"></div>
                                            <p className="small fw-semibold mb-0">Check your phone</p>
                                            <p className="small text-secondary mb-0">Enter your M-Pesa PIN to confirm</p>
                                        </div>
                                        <p className="small text-secondary text-center mt-3 mb-0">Slot held for 9:42</p>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </section>

                <section className="container py-5">
                    <h2 className="h3 fw-bold text-center mb-2">How it works</h2>
                    <p className="text-secondary text-center mb-5">
                        Three steps, and the deposit is already in your M-Pesa.
                    </p>
                    <div className="row g-4">
                        {STEPS.map((step) => (
                            <div key={step.no} className="col-md-4">
                                <div className="card dashboard-card p-4 h-100">
                                    <span className="landing-step-no mb-3">{step.no}</span>
                                    <h3 className="h6 fw-bold">{step.title}</h3>
                                    <p className="small text-secondary mb-0">{step.text}</p>
                                </div>
                            </div>
                        ))}
                    </div>
                </section>

                <section className="bg-white border-top border-bottom">
                    <div className="container py-5">
                        <h2 className="h3 fw-bold text-center mb-5">Built for how you already get paid</h2>
                        <div className="row g-4">
                            {FEATURES.map((feat) => (
                                <div key={feat.title} className="col-sm-6 col-lg-4">
                                    <span className="landing-icon-tile mb-2">
                                        <i className={`bi ${feat.icon}`}></i>
                                    </span>
                                    <h3 className="h6 fw-bold">{feat.title}</h3>
                                    <p className="small text-secondary mb-0">{feat.text}</p>
                                </div>
                            ))}
                        </div>
                    </div>
                </section>

                <section className="container py-5 text-center">
                    <div className="d-flex flex-wrap justify-content-center gap-2 mb-4">
                        {AUDIENCE.map((label) => (
                            <span key={label} className="landing-who-chip">{label}</span>
                        ))}
                    </div>
                    <h2 className="h3 fw-bold">Stop losing afternoons to clients who don't come.</h2>
                    <p className="text-secondary mb-4">Your booking link is ready as soon as you sign up.</p>
                    <a href="/signup/" className="btn btn-brand btn-lg px-4">
                        Create your booking link
                    </a>
                </section>
            </main>

            <footer className="bg-white border-top py-4 mt-4">
                <div className="container d-flex flex-wrap justify-content-between align-items-center gap-2 small text-secondary">
                    <span>risav &middot; Reserve. Book. Grow.</span>
                    <span>Bookings with M-Pesa deposits</span>
                </div>
            </footer>
        </div>
    );
}

export default Home;
