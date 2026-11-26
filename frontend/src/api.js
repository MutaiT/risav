// Small helpers for talking to the Django API.
// Django needs the CSRF token on POST requests from a logged-in user.
// It lives in the "csrftoken" cookie; we send it back in the X-CSRFToken header.

function getCookie(name) {
    const match = document.cookie.match(new RegExp('(^|;\\s*)' + name + '=([^;]*)'));
    return match ? decodeURIComponent(match[2]) : '';
}

// Turn a DRF error response into one readable sentence.
function errorMessage(data, status) {
    if (data && data.detail) return data.detail;
    if (data && typeof data === 'object') {
        const firstField = Object.keys(data)[0];
        const value = data[firstField];
        if (firstField) return Array.isArray(value) ? value[0] : String(value);
    }
    return `Something went wrong (error ${status}). Please try again.`;
}

async function request(url, options = {}) {
    const response = await fetch(url, { credentials: 'same-origin', ...options });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
        const error = new Error(errorMessage(data, response.status));
        error.status = response.status;
        throw error;
    }
    return data;
}

export function apiGet(url) {
    return request(url);
}

// POST, PATCH and DELETE change data, so they carry the CSRF token
function send(method, url, body) {
    return request(url, {
        method,
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken'),
        },
        body: body === undefined ? undefined : JSON.stringify(body),
    });
}

export function apiPost(url, body = {}) {
    return send('POST', url, body);
}

export function apiPatch(url, body) {
    return send('PATCH', url, body);
}

export function apiDelete(url) {
    return send('DELETE', url);
}
