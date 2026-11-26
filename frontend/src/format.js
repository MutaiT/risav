// Display helpers shared by the components.

export function kes(amount) {
    return `KES ${Number(amount).toLocaleString('en-KE')}`;
}

export function duration(minutes) {
    const hours = Math.floor(minutes / 60);
    const mins = minutes % 60;
    if (!hours) return `${mins} min`;
    return mins ? `${hours} h ${mins} min` : `${hours} h`;
}

// "Thu 27 Nov"
export function shortDate(date) {
    return date.toLocaleDateString('en-KE', { weekday: 'short', day: 'numeric', month: 'short' });
}

// "Thursday 27 November, 10:00"
export function longDateTime(isoString) {
    const date = new Date(isoString);
    const day = date.toLocaleDateString('en-KE', { weekday: 'long', day: 'numeric', month: 'long' });
    const time = date.toLocaleTimeString('en-KE', { hour: '2-digit', minute: '2-digit', hour12: false });
    return `${day}, ${time}`;
}

// The YYYY-MM-DD string Django expects, in local time (not UTC).
export function isoDay(date) {
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    return `${date.getFullYear()}-${month}-${day}`;
}
