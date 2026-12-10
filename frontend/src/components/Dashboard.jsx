import { useEffect, useState } from 'react';

import { apiGet, apiPost } from '../api';
import Sidebar from './Sidebar';
import BookingsView from './BookingsView';
import SetupView from './SetupView';

// The owner's area. Checks who is logged in, then shows the sidebar and one page:
//   page="bookings"  /dashboard        the day's bookings
//   page="setup"     /dashboard/setup  services, staff and working hours
function Dashboard({ page }) {

    const [me, setMe] = useState(null);
    const [error, setError] = useState('');

    // A 403 means not logged in: go to Django's login page.
    useEffect(() => {
        apiGet('/api/me/')
            .then(setMe)
            .catch((err) => {
                if (err.status === 403) window.location.href = '/login/';
                else setError(err.message);
            });
    }, []);

    const logout = async () => {
        // Django's logout needs a POST with the CSRF token
        await apiPost('/logout/').catch(() => {});
        window.location.href = '/login/';
    };

    if (!me) {
        return (
            <div className="py-5 text-center">
                {error
                    ? <div className="alert alert-danger d-inline-block">{error}</div>
                    : <div className="spinner-border text-brand" role="status"></div>}
            </div>
        );
    }

    if (!me.business) {
        return (
            <div className="py-5 text-center">
                <p>This account is a platform admin and has no business.</p>
                <a href="/admin/" className="btn btn-brand">Go to the admin</a>
            </div>
        );
    }

    return (
        <div className="container-fluid">
            <div className="row">

                {/* SIDEBAR */}
                <div className="col-md-3 col-lg-2 p-0">
                    <Sidebar business={me.business} page={page} onLogout={logout} />
                </div>

                {/* MAIN CONTENT */}
                <div className="col-md-9 col-lg-10 main-content">
                    <div className="dashboard-shell">
                        {page === 'setup' ? <SetupView me={me} /> : <BookingsView me={me} />}
                    </div>
                </div>

            </div>
        </div>
    );
}

export default Dashboard;
