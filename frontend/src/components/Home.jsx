function Home() {

    return (
        <div className="booking-shell py-5 text-center">

            <div className="brand-mark mx-auto mb-3">
                <i className="bi bi-calendar2-check"></i>
            </div>

            <h1 className="h3 fw-bold">BookPesa</h1>

            <p className="text-muted">
                Booking links with M-Pesa deposits for salons, braiders, lash and nail artists and photographers.
            </p>

            <div className="d-grid gap-2 col-sm-8 mx-auto mt-4">
                <a className="btn btn-brand" href="/b/demo-braids-studio">
                    Try the demo booking page
                </a>
                <a className="btn btn-outline-secondary" href="/login/">
                    Business login
                </a>
            </div>

        </div>
    );
}

export default Home;
