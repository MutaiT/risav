import BookingPage from './components/BookingPage';
import Dashboard from './components/Dashboard';
import Home from './components/Home';

function App() {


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
