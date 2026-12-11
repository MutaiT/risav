import { useEffect, useState } from 'react';

import { apiGet } from '../api';
import BrandLogo from './BrandLogo';
import BusinessHeader from './BusinessHeader';
import ServiceList from './ServiceList';
import StaffList from './StaffList';
import SlotPicker from './SlotPicker';
import DetailsForm from './DetailsForm';
import PaymentStatus from './PaymentStatus';
import StepSummary from './StepSummary';

const BOOKING_STEPS = [
    { key: 'service', label: 'Service' },
    { key: 'time', label: 'Time' },
    { key: 'details', label: 'Details' },
    { key: 'pay', label: 'Pay' },
];

function stepIndex(step) {
    if (step === 'service') return 0;
    if (step === 'staff' || step === 'time') return 1;
    if (step === 'details') return 2;
    return 3;
}


function BookingPage({ slug }) {

    const [business, setBusiness] = useState(null);
    const [loadError, setLoadError] = useState('');

    const [step, setStep] = useState('service');
    const [service, setService] = useState(null);
    const [staffChoice, setStaffChoice] = useState('any');
    const [slot, setSlot] = useState(null);
    const [booking, setBooking] = useState(null);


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
                <div className="spinner-border text-brand" role="status"></div>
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

    const currentIdx = stepIndex(step);

    return (
        <div className="booking-shell py-4 py-md-5">

            <div className="card booking-card">
                <div className="card-body p-4 p-md-5">

                    <BusinessHeader business={business} />

                    <div className="booking-progress mb-4" aria-label="Booking progress">
                        {BOOKING_STEPS.map((item, idx) => (
                            <div
                                key={item.key}
                                className={`booking-progress-step ${idx === currentIdx ? 'active' : ''} ${idx < currentIdx ? 'done' : ''}`}
                            >
                                <span className="booking-progress-dot">
                                    {idx < currentIdx ? <i className="bi bi-check2"></i> : idx + 1}
                                </span>
                                <span className="booking-progress-label">{item.label}</span>
                            </div>
                        ))}
                    </div>

                    {step !== 'pay' && (
                        <StepSummary
                            service={service}
                            staffLabel={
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
            </div>

            <div className="text-center mt-4 booking-powered">
                <span className="small text-muted me-2">Powered by</span>
                <a href="https://risav.co.ke" className="text-decoration-none align-middle">
                    <BrandLogo />
                </a>
            </div>

        </div>
    );
}

export default BookingPage;
