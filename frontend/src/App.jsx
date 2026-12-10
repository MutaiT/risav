import BookingPage from './components/BookingPage';
import Dashboard from './components/Dashboard';
import Home from './components/Home';

const ROOT_DOMAIN = 'risav.co.ke';

function subdomainSlug(hostname) {
    const host = hostname.toLowerCase();
    const suffix = `.${ROOT_DOMAIN}`;
    if (!host.endsWith(suffix)) return null;
    const sub = host.slice(0, -suffix.length);
    if (!sub || sub === 'www' || sub.includes('.')) return null;
    return sub;
}

function App() {
    const subSlug = subdomainSlug(window.location.hostname);
    if (subSlug) {
        return <BookingPage slug={subSlug} />;
    }

    const path = window.location.pathname;
    const bookingMatch = path.match(/^\/b\/([\w-]+)\/?$/);

    if (bookingMatch) {
        return <BookingPage slug={bookingMatch[1]} />;
    }

    if (/^\/dashboard\/setup\/?$/.test(path)) {
        return <Dashboard page="setup" />;
    }

    if (/^\/dashboard\/?$/.test(path)) {
        return <Dashboard page="bookings" />;
    }

    return <Home />;
}

export default App;
