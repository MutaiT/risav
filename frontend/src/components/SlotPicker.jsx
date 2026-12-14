import { useEffect, useState } from 'react';

import { apiGet } from '../api';
import { isoDay } from '../format';

const DAYS_AHEAD = 14;

function SlotPicker({ slug, service, staffChoice, onSelect }) {


    const days = Array.from({ length: DAYS_AHEAD }, (_, i) => {
        const day = new Date();
        day.setDate(day.getDate() + i);
        return day;
    });

    const [selectedDay, setSelectedDay] = useState(isoDay(days[0]));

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
            <h2 className="step-title">Pick a day and time</h2>
            <p className="step-sub">Only times that are really free are shown.</p>

            <div className="day-strip mb-4">
                {days.map((day) => {
                    const value = isoDay(day);
                    return (
                        <button
                            key={value}
                            type="button"
                            className={`day-chip ${value === selectedDay ? 'active' : ''}`}
                            onClick={() => setSelectedDay(value)}
                        >
                            <span className="day-chip-weekday">{day.toLocaleDateString('en-KE', { weekday: 'short' })}</span>
                            <span className="day-chip-date">{day.getDate()}</span>
                            <span className="day-chip-month">{day.toLocaleDateString('en-KE', { month: 'short' })}</span>
                        </button>
                    );
                })}
            </div>

            {!current && (
                <div className="text-center py-4">
                    <div className="spinner-border spinner-border-sm text-brand" role="status"></div>
                </div>
            )}

            {current?.error && <div className="alert alert-danger">{current.error}</div>}

            {current?.slots && current.slots.length === 0 && (
                <div className="text-center text-muted py-4 border rounded-4">
                    <i className="bi bi-calendar-x fs-3 d-block mb-2"></i>
                    No free times on this day. Try another day.
                </div>
            )}

            {current?.slots && current.slots.length > 0 && (
                <div className="slot-grid">
                    {current.slots.map((slot) => (
                        <button
                            key={slot.start}
                            type="button"
                            className="slot-btn"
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
