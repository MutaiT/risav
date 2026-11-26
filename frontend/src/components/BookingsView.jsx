import { useCallback, useEffect, useState } from 'react';

import { apiGet, apiPost } from '../api';
import { isoDay, kes } from '../format';
import TopBar from './TopBar';
import StatCard from './StatCard';
import BookingTable from './BookingTable';
import ActionModal from './ActionModal';

const REFRESH_EVERY_MS = 15000;   // new online bookings show up without reloading

function BookingsView({ me }) {

    const [day, setDay] = useState(() => new Date());
    const [bookings, setBookings] = useState(null);
    const [message, setMessage] = useState(null);   // { type: 'success' | 'danger', text }
    const [action, setAction] = useState(null);     // { kind: 'cancel' | 'mark-paid', booking }
    const [showExpired, setShowExpired] = useState(false);

    const dayString = isoDay(day);

    const loadBookings = useCallback(() => {
        const expired = showExpired ? '&include_expired=1' : '';
        return apiGet(`/api/bookings/?date=${dayString}${expired}`)
            .then((data) => setBookings(data.bookings))
            .catch((error) => setMessage({ type: 'danger', text: error.message }));
    }, [dayString, showExpired]);

    // Load the day's bookings, and refresh them every 15 seconds
    useEffect(() => {
        loadBookings();
        const timer = setInterval(loadBookings, REFRESH_EVERY_MS);
        return () => clearInterval(timer);
    }, [loadBookings]);

    // Run a booking action (complete, no-show, cancel, mark-paid) and show the server's message
    const runAction = async (booking, kind, body = {}) => {
        try {
            const result = await apiPost(`/api/bookings/${booking.id}/${kind}/`, body);
            setMessage({ type: 'success', text: `${booking.code}: ${result.message}` });
            setAction(null);
            loadBookings();
        } catch (error) {
            setMessage({ type: 'danger', text: `${booking.code}: ${error.message}` });
        }
    };

    const goToDay = (newDay) => {
        setDay(newDay);
        setBookings(null);
    };

    const changeDay = (days) => {
        const next = new Date(day);
        next.setDate(next.getDate() + days);
        goToDay(next);
    };

    // Numbers for the stat cards, from the day's bookings
    const list = bookings || [];
    const active = list.filter((b) => b.status !== 'cancelled' && b.status !== 'expired');
    const depositsPaid = list.reduce((sum, b) => sum + b.paid, 0);
    const toCollect = list
        .filter((b) => b.status === 'confirmed')
        .reduce((sum, b) => sum + b.balance_due, 0);
    const noShows = list.filter((b) => b.status === 'no_show').length;

    return (
        <>
            <TopBar me={me} day={day} onChangeDay={changeDay} onToday={() => goToDay(new Date())} />

            {message && (
                <div className={`alert alert-${message.type} alert-dismissible`} role="status">
                    {message.text}
                    <button type="button" className="btn-close" aria-label="Close" onClick={() => setMessage(null)}></button>
                </div>
            )}

            {/* STATISTICS */}
            <div className="row g-3 mb-4">
                <StatCard title="Bookings" count={active.length} icon="bi-calendar-check" color="primary" />
                <StatCard title="Deposits paid" count={kes(depositsPaid)} icon="bi-phone" color="success" />
                <StatCard title="Still to collect" count={kes(toCollect)} icon="bi-cash-coin" color="warning" />
                <StatCard title="No-shows" count={noShows} icon="bi-person-x" color="danger" />
            </div>

            {/* BOOKINGS */}
            <BookingTable
                bookings={bookings}
                showExpired={showExpired}
                onToggleExpired={() => setShowExpired(!showExpired)}
                onComplete={(booking) => runAction(booking, 'complete')}
                onNoShow={(booking) => runAction(booking, 'no-show')}
                onCancel={(booking) => setAction({ kind: 'cancel', booking })}
                onMarkPaid={(booking) => setAction({ kind: 'mark-paid', booking })}
            />

            {action && (
                <ActionModal
                    action={action}
                    onConfirm={(body) => runAction(action.booking, action.kind, body)}
                    onClose={() => setAction(null)}
                />
            )}
        </>
    );
}

export default BookingsView;
