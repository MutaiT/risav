import { useEffect, useState } from 'react';

import { apiGet, apiPost } from '../api';
import Sidebar from './Sidebar';
import BookingsView from './BookingsView';
import SetupView from './SetupView';


function Dashboard({ page }) {

    const [me, setMe] = useState(null);
    const [error, setError] = useState('');


    useEffect(() => {
        apiGet('/api/me/')
            .then(setMe)
            .catch((err) => {
                if (err.status === 403) window.location.href = '/login/';
                else setError(err.message);
            });
    }, []);

    const logout = async () => {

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


                <div className="col-md-3 col-lg-2 p-0">
                    <Sidebar business={me.business} role={me.role} page={page} onLogout={logout} />
                </div>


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
