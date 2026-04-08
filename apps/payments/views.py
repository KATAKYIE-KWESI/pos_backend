import json, hmac, hashlib, logging

from django.contrib.sites import requests
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import Payment
from .serializers import PaymentSerializer
from .services import PaystackService
from apps.sales.models import Sale
from utils.permissions import IsManager

# Set up logging to track webhook hits in the terminal
logger = logging.getLogger(__name__)


# --- TRIGGER THE MOMO PROMPT ---
class InitiateMomoView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        sale_id = request.data.get('sale_id')
        phone = request.data.get('phone')
        network = request.data.get('network')  # 'mtn', 'vod', 'tigo'

        if not all([sale_id, phone, network]):
            return Response({"status": False, "message": "Missing required fields"}, status=400)

        try:
            sale = Sale.objects.get(id=sale_id)
            service = PaystackService()

            # The service handles the 'sk_test' mocking logic we added earlier
            result = service.initiate_momo_charge(
                amount=sale.total_amount,
                phone=phone,
                provider=network,
                email=request.user.email or "pos@shop.com",
                sale_id=sale.id
            )

            return Response(result)
        except Sale.DoesNotExist:
            return Response({"status": False, "message": "Sale not found"}, status=404)
        except Exception as e:
            logger.error(f"MoMo Initiation Error: {str(e)}")
            return Response({"status": False, "message": "Internal Server Error"}, status=500)


# --- WEBHOOK (AUTO-UPDATES THE SALE STATUS) ---
@csrf_exempt
def paystack_webhook(request):
    """
    Listens for Paystack's confirmation after the user enters their PIN.
    """
    if request.method != 'POST':
        return HttpResponse(status=405)

    payload = request.body
    signature = request.headers.get('x-paystack-signature')

    if not signature:
        return HttpResponse(status=401)

    # 1. Security Check: Verify the signature
    computed_hash = hmac.new(
        settings.PAYSTACK_SECRET_KEY.encode('utf-8'),
        payload,
        hashlib.sha256
    ).hexdigest()

    if computed_hash != signature:
        logger.warning("Invalid Webhook Signature detected!")
        return HttpResponse(status=401)

    # 2. Process the Data
    data = json.loads(payload)

    if data['event'] == 'charge.success':
        # Safely extract sale_id from metadata or reference
        metadata = data['data'].get('metadata', {})
        sale_id = metadata.get('sale_id')

        # Fallback to reference parsing if metadata is missing
        if not sale_id:
            ref = data['data'].get('reference', '')
            if '_' in ref:
                try:
                    sale_id = ref.split('_')[1]
                except (IndexError, ValueError):
                    sale_id = None

        if sale_id:
            # Atomic update of the sale
            updated_count = Sale.objects.filter(id=sale_id, is_paid=False).update(
                is_paid=True,
                status="completed"
            )

            if updated_count:
                logger.info(f"--- SUCCESS: Sale #{sale_id} marked as PAID via Webhook ---")
            else:
                logger.info(f"Webhook received for Sale #{sale_id}, but it was already marked paid.")

    # Always return a 200 OK to Paystack so they stop retrying
    return HttpResponse(status=200)


# --- DASHBOARD LIST VIEWS ---
class PaymentListView(generics.ListAPIView):
    queryset = Payment.objects.select_related("sale").all()
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated, IsManager]


class PaymentDetailView(generics.RetrieveAPIView):
    queryset = Payment.objects.select_related("sale").all()
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated, IsManager]


class VerifyPaymentView(APIView):
    def get(self, request, reference):
        service = PaystackService()
        result = service.verify_payment(reference)

        # Paystack returns 'success' only if the user entered their PIN
        if result.get("status") and result["data"]["status"] == "success":
            try:
                # Extract sale_id from 'sale_105_171212'
                sale_id = reference.split('_')[1]
                # Update your local DB
                Sale.objects.filter(id=sale_id).update(is_paid=True, status="completed")
                return Response({"paid": True, "message": "Success"})
            except Exception:
                pass

        return Response({"paid": False, "message": "Pending"})


import requests
from django.conf import settings
from rest_framework.response import Response
from rest_framework.decorators import api_view


@api_view(['POST'])
def submit_otp(request):
    otp = request.data.get('otp')
    reference = request.data.get('reference')

    url = "https://api.paystack.co/charge/submit_otp"
    headers = {
        "Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "otp": otp,
        "reference": reference
    }

    response = requests.post(url, json=payload, headers=headers)
    return Response(response.json())