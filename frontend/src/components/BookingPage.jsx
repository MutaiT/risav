import { useEffect, useState } from 'react';

import { apiGet } from '../api';
import BusinessHeader from './BusinessHeader';
import ServiceList from './ServiceList';
import StaffList from './StaffList';
import SlotPicker from './SlotPicker';
import DetailsForm from './DetailsForm';
import PaymentStatus from './PaymentStatus';
import StepSummary from './StepSummary';

// The customer goes through these steps in order.
// "pay" shows the M-Pesa prompt status until the booking is confirmed.
function BookingPage({ slug }) {

    const [business, setBusiness] = useState(null);
    const [loadError, setLoadError] = useState('');

    const [step, setStep] = useState('service');
    const [service, setService] = useState(null);
    const [staffChoice, setStaffChoice] = useState('any');   // 'any' or a staff id
    const [slot, setSlot] = useState(null);                  // { start, time, staff }
    const [booking, setBooking] = useState(null);            // what the API returns after booking

    // Load the business, its services and staff once
    useEffect(() => {
        apiGet(`/api/public/${slug}/`)
            .then(setBusiness)
            .catch((error) => setLoadError(
                error.status === 404 ? 'This booking link does not exist.' : error.message
            ));
    }, [slug]);

    if (loadError) {
        return (
            <div className="booking-shell py-5 text-center">
                <i className="bi bi-link-45deg display-5 text-muted"></i>
                <p className="mt-3">{loadError}</p>
            </div>
        );
    }

    if (!business) {
        return (
            <div className="booking-shell py-5 text-center">
                <div className="spinner-border text-success" role="status"></div>
            </div>
        );
    }

    // Staff who do the chosen service
    const staffForService = service
        ? business.staff.filter((member) => member.services.includes(service.id))
        : [];

    const staffName = (id) => business.staff.find((member) => member.id === id)?.name;

    const handleServiceSelect = (chosen) => {
        setService(chosen);
        setSlot(null);
        const eligible = business.staff.filter((member) => member.services.includes(chosen.id));
        // One person does this service: no need to ask who
        if (eligible.length === 1) {
            setStaffChoice(eligible[0].id);
            setStep('time');
        } else {
            setStaffChoice('any');
            setStep('staff');
        }
    };

    const handleStaffSelect = (choice) => {
        setStaffChoice(choice);
        setSlot(null);
        setStep('time');
    };

    const handleSlotSelect = (chosen) => {
        setSlot(chosen);
        setStep('details');
    };

    const handleBooked = (bookingData) => {
        setBooking(bookingData);
        setStep('pay');
    };

    const startOver = () => {
        setService(null);
        setSlot(null);
        setBooking(null);
        setStep('service');
    };

    return (
        <div className="booking-shell py-4">

            <BusinessHeader business={business} />

            {/* What the customer has picked so far, with "Change" links */}
            {step !== 'pay' && (
                <StepSummary
                    service={service}
                    staffLabel={
                        // Once a time is picked we know who it's with, even for "anyone"
                        slot ? staffName(slot.staff)
                            : staffChoice === 'any' ? 'Anyone available' : staffName(staffChoice)
                    }
                    showStaff={staffForService.length > 1 && step !== 'staff'}
                    slot={slot}
                    onChange={setStep}
                />
            )}

            {step === 'service' && (
                <ServiceList services={business.services} onSelect={handleServiceSelect} />
            )}

            {step === 'staff' && (
                <StaffList staff={staffForService} onSelect={handleStaffSelect} />
            )}

            {step === 'time' && (
                <SlotPicker
                    slug={slug}
                    service={service}
                    staffChoice={staffChoice}
                    onSelect={handleSlotSelect}
                />
            )}

            {step === 'details' && (
                <DetailsForm
                    slug={slug}
                    business={business}
                    service={service}
                    slot={slot}
                    staffName={staffName(slot.staff)}
                    onBooked={handleBooked}
                    onSlotTaken={() => setStep('time')}
                />
            )}

            {step === 'pay' && (
                <PaymentStatus initialBooking={booking} onStartOver={startOver} />
            )}

        </div>
    );
}

export default BookingPage;
