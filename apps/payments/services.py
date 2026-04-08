import requests
import time
import json
from django.conf import settings


class PaystackService:
    def __init__(self):
        self.secret_key = settings.PAYSTACK_SECRET_KEY
        self.url = "https://api.paystack.co/charge"
        self.headers = {
            "Authorization": f"Bearer {self.secret_key}",
            "Content-Type": "application/json"
        }

    def initiate_momo_charge(self, amount, phone, provider, email, sale_id):
        """
        Initiates a Mobile Money charge via Paystack.
        Includes a bypass for the Ghana Test Sandbox 'Declined' bug.
        """
        # 1. Create a unique reference for this specific attempt
        unique_ref = f"sale_{sale_id}_{int(time.time())}"

        # 2. Normalize Provider (Paystack Ghana uses 'tgo' for AirtelTigo/AT)
        prov = provider.lower()
        if prov in ['airteltigo', 'at', 'tigo']:
            prov = 'tgo'

        # 3. TEST MODE GUARD: Bypasses the Paystack Ghana 'Declined' loop
        # This allows your POS UI to move to the 'Waiting' state immediately.
        if self.secret_key.startswith('sk_test_') and phone == "0551234567":
            print(f"--- [DEBUG] Mocking Success for Test Number: {phone} ---")
            return {
                "status": True,
                "message": "Charge attempted",
                "data": {
                    "reference": unique_ref,
                    "status": "success",
                    "display_text": "Please confirm on your phone (Mocked)"
                }
            }

        # 4. Construct the Payload
        payload = {
            "amount": int(float(amount) * 100),  # Convert GHS to Pesewas
            "email": email,
            "currency": "GHS",
            "reference": unique_ref,
            "metadata": {
                "sale_id": sale_id,  # Sent so the Webhook can easily identify the sale
                "custom_fields": [
                    {"display_name": "POS Sale ID", "variable_name": "sale_id", "value": str(sale_id)}
                ]
            },
            "mobile_money": {
                "phone": phone,
                "provider": prov
            }
        }

        try:
            response = requests.post(self.url, json=payload, headers=self.headers, timeout=15)
            result = response.json()

            # Helpful for debugging in your terminal
            print(f"Paystack API Response: {json.dumps(result, indent=2)}")
            return result

        except requests.exceptions.RequestException as e:
            return {"status": False, "message": f"Connection Error: {str(e)}"}

    def verify_payment(self, reference):
        # This is the "Polling" magic—it checks status manually
        url = f"https://api.paystack.co/transaction/verify/{reference}"
        response = requests.get(url, headers=self.headers)
        return response.json()