import { useEffect, useState } from 'react';

import { apiGet } from '../api';
import { isoDay, shortDate } from '../format';

const DAYS_AHEAD = 14;

function SlotPicker({ slug, service, staffChoice, onSelect }) {

    // The next 14 days, starting today
    const days = Array.from({ length: DAYS_AHEAD }, (_, i) => {
        const day = new Date();
        day.setDate(day.getDate() + i);
        return day;
    });

    const [selectedDay, setSelectedDay] = useState(isoDay(days[0]));
    // Slots we've already loaded, by day, so going back to a day is instant
    const [slotsByDay, setSlotsByDay] = useState({});

    useEffect(() => {
        if (slotsByDay[selectedDay]) return;

        const params = new URLSearchParams({ service: service.id, date: selectedDay });
        if (staffChoice !== 'any') params.set('staff', staffChoice);

        apiGet(`/api/public/${slug}/slots/?${params}`)
            .then((data) => setSlotsByDay((loaded) => ({ ...loaded, [selectedDay]: { slots: data.slots } })))
            .catch((error) => setSlotsByDay((loaded) => ({ ...loaded, [selectedDay]: { error: error.message } })));
    }, [slug, service.id, staffChoice, selectedDay, slotsByDay]);

    const current = slotsByDay[selectedDay];

    return (
        <div>
            <h2 className="h6 step-title">Pick a day and time</h2>

            {/* Day chips scroll sideways on a phone */}
            <div className="day-strip mb-3">
                {days.map((day) => {
                    const value = isoDay(day);
                    return (
                        <button
                            key={value}
                            type="button"
                            className={`btn day-chip ${value === selectedDay ? 'active' : ''}`}
                            onClick={() => setSelectedDay(value)}
                        >
                            {shortDate(day)}
                        </button>
                    );
                })}
            </div>

            {!current && (
                <div className="text-center py-4">
                    <div className="spinner-border spinner-border-sm text-success" role="status"></div>
                </div>
            )}

            {current?.error && <div className="alert alert-danger">{current.error}</div>}

            {current?.slots && current.slots.length === 0 && (
                <p className="text-muted py-3">
                    <i className="bi bi-calendar-x me-2"></i>
                    No free times on this day. Try another day.
                </p>
            )}

            {current?.slots && current.slots.length > 0 && (
                <div className="slot-grid">
                    {current.slots.map((slot) => (
                        <button
                            key={slot.start}
                            type="button"
                            className="btn btn-outline-brand"
                            onClick={() => onSelect(slot)}
                        >
                            {slot.time}
                        </button>
                    ))}
                </div>
            )}
        </div>
    );
}

export default SlotPicker;
