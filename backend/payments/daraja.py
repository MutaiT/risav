"""A small client for Safaricom's Daraja API: access token, STK Push and STK Query.

Docs: https://developer.safaricom.co.ke (Lipa Na M-Pesa Online / M-Pesa Express).
"""

import base64

import requests
from django.conf import settings
from django.core.cache import cache
from django.utils import timezone

BASE_URLS = {
    'sandbox': 'https://sandbox.safaricom.co.ke',
    'live': 'https://api.safaricom.co.ke',
}
TIMEOUT = 15  # seconds; never let a slow Safaricom hang our page forever


class DarajaError(Exception):
    """Daraja said no, or could not be reached. The message is safe to show the owner."""


class DarajaClient:
    def __init__(self, consumer_key, consumer_secret, shortcode, passkey,
                 environment='sandbox', shortcode_type='paybill'):
        self.consumer_key = consumer_key
        self.consumer_secret = consumer_secret
        self.shortcode = shortcode
        self.passkey = passkey
        self.base_url = BASE_URLS[environment]
        # Paybill and Till numbers use different transaction types.
        self.transaction_type = 'CustomerBuyGoodsOnline' if shortcode_type == 'till' else 'CustomerPayBillOnline'

    @classmethod
    def from_settings(cls):
        """The sandbox app from .env. After the demo, build one per business from DarajaCredential."""
        if not (settings.DARAJA_CONSUMER_KEY and settings.DARAJA_CONSUMER_SECRET and settings.DARAJA_PASSKEY):
            raise DarajaError('M-Pesa is not set up yet (Daraja keys missing in .env).')
        return cls(settings.DARAJA_CONSUMER_KEY, settings.DARAJA_CONSUMER_SECRET,
                   settings.DARAJA_SHORTCODE, settings.DARAJA_PASSKEY, settings.DARAJA_ENV)

    # --- Access token ---

    def get_token(self):
        """Tokens last an hour. Cache for 55 minutes so we don't fetch one per payment."""
        cache_key = f'daraja-token-{self.base_url}-{self.consumer_key}'
        token = cache.get(cache_key)
        if token:
            return token
        try:
            resp = requests.get(
                f'{self.base_url}/oauth/v1/generate',
                params={'grant_type': 'client_credentials'},
                auth=(self.consumer_key, self.consumer_secret),
                timeout=TIMEOUT,
            )
        except requests.RequestException as exc:
            raise DarajaError('Could not reach M-Pesa. Try again.') from exc
        if resp.status_code != 200:
            raise DarajaError('M-Pesa rejected the app keys. Check the consumer key and secret.')
        token = resp.json()['access_token']
        cache.set(cache_key, token, 55 * 60)
        return token

    # --- Helpers ---

    def _password(self, timestamp):
        # Daraja's "password" is base64(shortcode + passkey + timestamp).
        raw = f'{self.shortcode}{self.passkey}{timestamp}'
        return base64.b64encode(raw.encode()).decode()

    def _post(self, path, payload):
        try:
            resp = requests.post(
                f'{self.base_url}{path}', json=payload, timeout=TIMEOUT,
                headers={'Authorization': f'Bearer {self.get_token()}'},
            )
        except requests.RequestException as exc:
            raise DarajaError('Could not reach M-Pesa. Try again.') from exc
        try:
            data = resp.json()
        except ValueError:
            data = {}
        return resp.status_code, data

    def _signed_payload(self):
        timestamp = timezone.localtime().strftime('%Y%m%d%H%M%S')
        return {
            'BusinessShortCode': self.shortcode,
            'Password': self._password(timestamp),
            'Timestamp': timestamp,
        }

    # --- STK Push and Query ---

    def stk_push(self, phone, amount, account_ref, callback_url, description='Deposit'):
        """Send the M-Pesa prompt to the customer's phone. Returns the CheckoutRequestID."""
        payload = {
            **self._signed_payload(),
            'TransactionType': self.transaction_type,
            'Amount': int(amount),
            'PartyA': phone,
            'PartyB': self.shortcode,
            'PhoneNumber': phone,
            'CallBackURL': callback_url,
            'AccountReference': account_ref[:12],  # Daraja limit
            'TransactionDesc': description[:13],   # Daraja limit
        }
        status, data = self._post('/mpesa/stkpush/v1/processrequest', payload)
        if status != 200 or data.get('ResponseCode') != '0':
            raise DarajaError(data.get('errorMessage') or data.get('ResponseDescription')
                              or 'M-Pesa did not send the prompt. Try again.')
        return data['CheckoutRequestID']

    def stk_query(self, checkout_request_id):
        """Ask whether a prompt was paid.

        Returns (result_code, result_desc), e.g. (0, 'success') or (1032, 'cancelled by user'),
        or None while the customer still hasn't answered the prompt.
        """
        payload = {**self._signed_payload(), 'CheckoutRequestID': checkout_request_id}
        status, data = self._post('/mpesa/stkpushquery/v1/query', payload)
        # Safaricom says "not finished yet" in two ways: an error code, or result code 4999.
        if data.get('errorCode') == '500.001.1001' or str(data.get('ResultCode')) == '4999':
            return None
        if 'ResultCode' in data:
            return int(data['ResultCode']), data.get('ResultDesc', '')
        raise DarajaError(data.get('errorMessage') or 'Could not check the payment with M-Pesa.')
