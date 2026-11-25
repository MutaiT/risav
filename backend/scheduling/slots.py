"""Which start times are free for a service on a given day.

A start is free when:
- the appointment (duration) fits inside one of the staff member's working blocks, and
- start .. start + duration + buffer does not touch any active booking.
The buffer may run past closing time; it is clean-up, not customer time.
"""

from datetime import datetime, time, timedelta

from django.utils import timezone

from bookings.models import Booking

SLOT_STEP_MIN = 30  # customers pick from a half-hour grid


def free_starts(staff, service, day, now=None):
    now = now or timezone.now()
    tz = timezone.get_current_timezone()
    length = timedelta(minutes=service.duration_min)
    blocked = length + timedelta(minutes=service.buffer_min)
    step = timedelta(minutes=SLOT_STEP_MIN)

    day_start = datetime.combine(day, time.min, tzinfo=tz)
    day_end = day_start + timedelta(days=1)
    # One query for the day; a long booking from yesterday can still block this morning.
    busy = list(
        Booking.objects.active(now)
        .filter(staff=staff, start__lt=day_end + blocked, blocked_until__gt=day_start)
        .values_list('start', 'blocked_until')
    )

    starts = set()  # a set, in case two working blocks overlap
    for block in staff.hours.filter(weekday=day.weekday()):
        start = datetime.combine(day, block.start_time, tzinfo=tz)
        block_end = datetime.combine(day, block.end_time, tzinfo=tz)
        while start + length <= block_end:
            clash = any(start < b_until and start + blocked > b_start for b_start, b_until in busy)
            if start > now and not clash:
                starts.add(start)
            start += step
    return sorted(starts)
