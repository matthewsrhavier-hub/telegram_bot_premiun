import mercadopago
from config import MP_ACCESS_TOKEN

sdk = mercadopago.SDK(MP_ACCESS_TOKEN)

def create_pix(value, description):
    payment_data = {
        "transaction_amount": value,
        "description": description,
        "payment_method_id": "pix",
        "payer": {
            "email": "comprador@email.com"
        }
    }
    result = sdk.payment().create(payment_data)
    payment = result["response"]
    return payment["point_of_interaction"]["transaction_data"]["qr_code"]