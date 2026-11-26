import { kes } from '../format';

// Manual payment: M-Pesa menu > Lipa na M-Pesa > Paybill.
// The booking code is the account number, so the owner can match the payment.
function PaybillBox({ paybill, amount }) {

    return (
        <details className="card summary-card mb-3">
            <summary className="card-body py-2">
                Or pay by Paybill
            </summary>
            <div className="card-body pt-0">
                <ol className="small mb-0 ps-3">
                    <li>M-Pesa → Lipa na M-Pesa → Pay Bill</li>
                    <li>Business number: <strong>{paybill.business_number}</strong></li>
                    <li>Account number: <strong>{paybill.account}</strong></li>
                    <li>Amount: <strong>{kes(amount)}</strong></li>
                </ol>
                <p className="small text-muted mt-2 mb-0">
                    The business confirms Paybill payments by hand, so this page may not update straight away.
                </p>
            </div>
        </details>
    );
}

export default PaybillBox;
