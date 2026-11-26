import BookingPage from './components/BookingPage';
import Home from './components/Home';

function App() {

    // A very small "router": /b/<slug> is a business's public booking page.
    // (Tomorrow /dashboard gets added the same way.)
    const path = window.location.pathname;
    const bookingMatch = path.match(/^\/b\/([\w-]+)\/?$/);

    if (bookingMatch) {
        return <BookingPage slug={bookingMatch[1]} />;
    }

    return <Home />;
}

export default App;
