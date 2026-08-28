import hashlib
import hmac
import json
import os

from dotenv import load_dotenv
from fastapi.testclient import TestClient

from api.main import app


load_dotenv()

client = TestClient(app)

webhook_secret = os.getenv(
    "RAZORPAY_WEBHOOK_SECRET",
    "",
)

if not webhook_secret:
    raise RuntimeError(
        "RAZORPAY_WEBHOOK_SECRET is missing "
        "from the .env file."
    )


payload = {
    "id": "event_razorrevive_demo_001",
    "event": "payment_link.paid",
    "payload": {
        "payment": {
            "entity": {
                "id": "pay_razorrevive_demo",
                "amount": 1590337,
                "currency": "INR",
                "status": "captured",
            }
        },
        "payment_link": {
            "entity": {
                "id": "plink_razorrevive_demo",
                "status": "paid",
            }
        },
    },
}


raw_body = json.dumps(
    payload,
    separators=(",", ":"),
).encode("utf-8")


valid_signature = hmac.new(
    webhook_secret.encode("utf-8"),
    raw_body,
    hashlib.sha256,
).hexdigest()


print("\n1. Invalid signature test")
print("-" * 50)

invalid_response = client.post(
    "/webhooks/razorpay",
    content=raw_body,
    headers={
        "Content-Type": "application/json",
        "X-Razorpay-Signature":
            "invalid_signature",
    },
)

print(
    "HTTP status:",
    invalid_response.status_code,
)

print(
    "Response:",
    invalid_response.json(),
)


print("\n2. Valid payment webhook test")
print("-" * 50)

valid_response = client.post(
    "/webhooks/razorpay",
    content=raw_body,
    headers={
        "Content-Type": "application/json",
        "X-Razorpay-Signature":
            valid_signature,
    },
)

print(
    "HTTP status:",
    valid_response.status_code,
)

print(
    "Response:",
    valid_response.json(),
)


print("\n3. Duplicate webhook test")
print("-" * 50)

duplicate_response = client.post(
    "/webhooks/razorpay",
    content=raw_body,
    headers={
        "Content-Type": "application/json",
        "X-Razorpay-Signature":
            valid_signature,
    },
)

print(
    "HTTP status:",
    duplicate_response.status_code,
)

print(
    "Response:",
    duplicate_response.json(),
)


print("\n4. Security summary")
print("-" * 50)

invalid_blocked = (
    invalid_response.status_code == 401
)

valid_accepted = (
    valid_response.status_code == 200
)

duplicate_ignored = (
    duplicate_response.status_code == 200
    and duplicate_response.json().get("status")
    == "DUPLICATE_IGNORED"
)

print(
    "Invalid signature blocked:",
    invalid_blocked,
)

print(
    "Valid webhook accepted:",
    valid_accepted,
)

print(
    "Duplicate safely ignored:",
    duplicate_ignored,
)

if (
    invalid_blocked
    and valid_accepted
    and duplicate_ignored
):
    print(
        "\nAll webhook security tests passed."
    )

else:
    print(
        "\nOne or more webhook tests failed."
    )