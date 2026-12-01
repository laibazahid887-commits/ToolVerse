import os
import hmac
import hashlib
import time
import json
from typing import Dict, Any, Tuple, Optional
import httpx

from backend.services.database_service import database_service
from backend.services.email_service import email_service
from backend.services.security_service import security_service


class PaymentGatewayService:
    """
    Automated Payment Gateway Service (Stripe & Standard HMAC-SHA256 Webhook Architecture).
    - Enforces server-side canonical plan pricing (Plus: $9/mo, $79/yr; Pro: $19/mo, $169/yr).
    - Ignores any client-supplied price or currency.
    - Cryptographic webhook signature verification with 300-second timestamp drift defense.
    - Strict event-ID idempotency to prevent duplicate charges or repeated activations.
    - Seamlessly integrates with database_service and email_service.
    - Safely reports unconfigured status when credentials are missing.
    """

    def __init__(self):
        self.stripe_secret_key = os.getenv("STRIPE_SECRET_KEY", "").strip()
        self.stripe_publishable_key = os.getenv("STRIPE_PUBLISHABLE_KEY", "").strip()
        self.stripe_webhook_secret = os.getenv("STRIPE_WEBHOOK_SECRET", "").strip()
        self.app_url = os.getenv("APP_URL", "http://127.0.0.1:5000").rstrip("/")
        self.api_base = "https://api.stripe.com/v1"

    @property
    def is_configured(self) -> bool:
        """Returns True if live Stripe API secret keys are present in environment."""
        return bool(self.stripe_secret_key and not self.stripe_secret_key.startswith("sk_test_placeholder"))

    def get_canonical_price(self, plan_name: str, billing_cycle: str) -> Tuple[float, str, str]:
        """
        Server-side Canonical Pricing Resolver.
        Guarantees that prices and currencies cannot be tampered with by clients.
        Returns: (amount, currency, canonical_plan_name)
        """
        p_clean = (plan_name or "").strip().lower()
        cycle = (billing_cycle or "monthly").strip().lower()
        if cycle not in ("monthly", "yearly"):
            cycle = "monthly"

        # Query database subscription_plans
        plans = database_service.get_all_plans(only_active=True)
        matched = next((p for p in plans if p.get("id", "").lower() == p_clean or p.get("name", "").lower() == p_clean), None)

        if matched:
            canonical_name = matched.get("name", plan_name.capitalize())
            if cycle == "yearly":
                amount = float(matched.get("price_yearly", 169.0))
            else:
                amount = float(matched.get("price_monthly", 19.0))
        else:
            # Fallback canonical values if DB plans table empty
            if p_clean in ("plus", "starter"):
                canonical_name = "Plus Tier"
                amount = 79.0 if cycle == "yearly" else 9.0
            else:
                canonical_name = "Pro Unlimited"
                amount = 169.0 if cycle == "yearly" else 19.0

        return amount, "usd", canonical_name

    def create_checkout_session(
        self,
        user_id: int,
        user_email: str,
        user_name: str,
        plan: str,
        billing_cycle: str = "monthly",
        client_ip: str = "127.0.0.1"
    ) -> Dict[str, Any]:
        """
        Creates a Stripe Checkout Session or returns an unconfigured status.
        Always validates canonical pricing and records a pending order in subscription_orders.
        """
        # 1. Enforce Server-Side Canonical Price
        amount, currency, canonical_plan = self.get_canonical_price(plan, billing_cycle)
        unit_amount_cents = int(round(amount * 100))

        # 2. Generate Internal Order Code
        import uuid, datetime
        now_str = datetime.datetime.now().strftime("%Y%m")
        order_code = f"ORD-{now_str}-{uuid.uuid4().hex[:6].upper()}"

        # 3. Check if Gateway is configured
        if self.is_configured:
            try:
                success_url = f"{self.app_url}/subscription/success?session_id={{CHECKOUT_SESSION_ID}}&order_code={order_code}"
                cancel_url = f"{self.app_url}/subscription/cancel?order_code={order_code}"

                form_data = {
                    "payment_method_types[0]": "card",
                    "mode": "payment",
                    "success_url": success_url,
                    "cancel_url": cancel_url,
                    "customer_email": user_email,
                    "client_reference_id": order_code,
                    "line_items[0][price_data][currency]": currency,
                    "line_items[0][price_data][unit_amount]": str(unit_amount_cents),
                    "line_items[0][price_data][product_data][name]": f"ToolVerse {canonical_plan} ({billing_cycle.capitalize()})",
                    "line_items[0][price_data][product_data][description]": "Full unrestricted access to all 64+ on-device tools and utilities",
                    "line_items[0][quantity]": "1",
                    "metadata[order_code]": order_code,
                    "metadata[user_id]": str(user_id),
                    "metadata[plan]": canonical_plan,
                    "metadata[billing_cycle]": billing_cycle,
                    "metadata[amount]": str(amount),
                    "metadata[currency]": currency
                }

                headers = {
                    "Authorization": f"Bearer {self.stripe_secret_key}",
                    "Content-Type": "application/x-www-form-urlencoded"
                }

                with httpx.Client(timeout=15.0) as client:
                    resp = client.post(f"{self.api_base}/checkout/sessions", data=form_data, headers=headers)

                if resp.status_code != 200:
                    err_json = resp.json() if resp.headers.get("content-type", "").startswith("application/json") else {}
                    err_msg = err_json.get("error", {}).get("message", f"Stripe API error {resp.status_code}")
                    security_service.log_security_event("STRIPE_SESSION_CREATE_ERROR", client_ip, user_email, err_msg)
                    return {"success": False, "error": f"Failed to initialize checkout session: {err_msg}"}

                session_data = resp.json()
                session_id = session_data.get("id")
                checkout_url = session_data.get("url")

                # Record pending order in database
                order = database_service.create_subscription_order(
                    user_id=user_id,
                    user_name=user_name,
                    user_email=user_email,
                    plan=canonical_plan,
                    billing_cycle=billing_cycle,
                    amount=amount,
                    payment_method="Stripe Automated Checkout",
                    transaction_id=session_id,
                    payment_type="automated",
                    provider="stripe",
                    provider_session_id=session_id,
                    status="Pending"
                )

                security_service.log_security_event("CHECKOUT_SESSION_CREATED", client_ip, user_email, f"Order: {order_code}, Session: {session_id}")
                return {
                    "success": True,
                    "order_id": order.get("id"),
                    "order_code": order_code,
                    "session_id": session_id,
                    "checkout_url": checkout_url,
                    "amount": amount,
                    "currency": currency,
                    "plan": canonical_plan,
                    "status": "ready"
                }

            except Exception as e:
                return {"success": False, "error": f"Gateway network error: {str(e)}"}
        else:
            # Unconfigured / Staging fallback: create pending order and return informative status
            sim_session_id = f"cs_test_{uuid.uuid4().hex}"
            order = database_service.create_subscription_order(
                user_id=user_id,
                user_name=user_name,
                user_email=user_email,
                plan=canonical_plan,
                billing_cycle=billing_cycle,
                amount=amount,
                payment_method="Stripe Automated Checkout",
                transaction_id=sim_session_id,
                payment_type="automated",
                provider="stripe",
                provider_session_id=sim_session_id,
                status="Pending"
            )

            return {
                "success": True,
                "order_id": order.get("id"),
                "gateway_status": "unconfigured",
                "order_code": order_code,
                "session_id": sim_session_id,
                "checkout_url": f"/subscription/checkout?plan={canonical_plan}&billing={billing_cycle}&unconfigured=1",
                "amount": amount,
                "currency": currency,
                "plan": canonical_plan,
                "message": "Automated payment gateway code is implemented; live checkout requires STRIPE_SECRET_KEY in .env."
            }

    def verify_webhook_signature(
        self,
        payload_bytes: bytes,
        sig_header: str,
        secret: Optional[str] = None,
        tolerance_seconds: int = 300
    ) -> Tuple[bool, str]:
        """
        Cryptographic HMAC-SHA256 Webhook Signature Verification.
        Supports standard Stripe signature header: t={timestamp},v1={hash}.
        Defends against replay attacks by checking timestamp drift <= tolerance_seconds.
        """
        webhook_secret = secret or self.stripe_webhook_secret
        if not webhook_secret:
            return False, "Webhook signing secret is not configured."

        if not sig_header:
            return False, "Missing Stripe-Signature header."

        # Parse signature header elements
        parts = sig_header.split(",")
        timestamp = None
        signatures = []

        for part in parts:
            kv = part.strip().split("=", 1)
            if len(kv) == 2:
                k, v = kv[0].strip(), kv[1].strip()
                if k == "t":
                    timestamp = v
                elif k == "v1":
                    signatures.append(v)

        if not timestamp or not signatures:
            return False, "Malformed Stripe-Signature header structure."

        # Timestamp drift replay protection (must be within tolerance_seconds)
        try:
            ts_int = int(timestamp)
            current_time = int(time.time())
            if abs(current_time - ts_int) > tolerance_seconds:
                return False, f"Webhook signature timestamp expired (drift: {abs(current_time - ts_int)}s > {tolerance_seconds}s limit)."
        except ValueError:
            return False, "Invalid timestamp integer format in signature header."

        # Compute HMAC-SHA256
        signed_payload = f"{timestamp}.".encode("utf-8") + payload_bytes
        expected_sig = hmac.new(
            webhook_secret.encode("utf-8"),
            signed_payload,
            hashlib.sha256
        ).hexdigest()

        # Constant-time comparison
        is_valid = any(hmac.compare_digest(expected_sig, s) for s in signatures)
        if not is_valid:
            return False, "Cryptographic signature verification failed (HMAC mismatch)."

        return True, "Signature verified."

    def process_webhook_event(
        self,
        payload_bytes: bytes,
        sig_header: str,
        client_ip: str = "127.0.0.1",
        custom_secret: Optional[str] = None
    ) -> Tuple[int, Dict[str, Any]]:
        """
        Parses, validates, and processes incoming automated payment webhook events.
        Guarantees idempotency and prevents duplicate payments/subscriptions.
        Returns: (HTTP_STATUS_CODE, RESPONSE_DICT)
        """
        # 1. Cryptographic Signature Verification
        is_valid, sig_err = self.verify_webhook_signature(payload_bytes, sig_header, secret=custom_secret)
        if not is_valid:
            security_service.log_security_event("INVALID_WEBHOOK_SIGNATURE", client_ip, "webhook", sig_err)
            return 400, {"success": False, "error": sig_err}

        # 2. Parse JSON Payload
        try:
            event = json.loads(payload_bytes.decode("utf-8"))
        except Exception as e:
            return 400, {"success": False, "error": f"Invalid JSON payload: {str(e)}"}

        event_id = event.get("id")
        event_type = event.get("type")
        data_obj = event.get("data", {}).get("object", {})

        if not event_id or not event_type:
            return 400, {"success": False, "error": "Malformed webhook: missing event id or type."}

        # 3. Idempotency Check: prevent duplicate event processing
        existing_order = database_service.get_subscription_order_by_event_id(event_id)
        if existing_order:
            # Event already processed! Return 200 OK without repeating activation or sending duplicate email
            return 200, {
                "success": True,
                "duplicate": True,
                "message": f"Webhook event {event_id} has already been processed (idempotent)."
            }

        # 4. Handle Event Types
        if event_type in ("checkout.session.completed", "payment_intent.succeeded"):
            session_id = data_obj.get("id")
            client_ref = data_obj.get("client_reference_id")
            metadata = data_obj.get("metadata", {})
            amount_total = data_obj.get("amount_total") or data_obj.get("amount") or 0
            currency = (data_obj.get("currency") or "usd").lower()

            # Find matching order
            order = None
            if session_id:
                order = database_service.get_subscription_order_by_session_id(session_id)
            if not order and client_ref:
                # Find by order_code
                with database_service.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("SELECT * FROM subscription_orders WHERE order_code = ?", (client_ref,))
                    r = cursor.fetchone()
                    order = dict(r) if r else None

            if not order:
                return 404, {"success": False, "error": f"No matching order found for session {session_id} / ref {client_ref}"}

            # Verify Amount and Currency integrity
            expected_cents = int(round(float(order["amount"]) * 100))
            if abs(int(amount_total) - expected_cents) > 10:  # Allow 10 cent rounding tolerance
                security_service.log_security_event(
                    "WEBHOOK_AMOUNT_MISMATCH",
                    client_ip,
                    order.get("user_email", ""),
                    f"Received {amount_total} cents, expected {expected_cents} cents for Order {order['order_code']}"
                )
                return 400, {"success": False, "error": "Payment amount mismatch detected."}

            if currency != "usd":
                return 400, {"success": False, "error": f"Unsupported currency '{currency}'. Expected 'usd'."}

            # Check if order is already Paid
            if order.get("status") == "Paid":
                return 200, {"success": True, "message": "Order already marked as Paid."}

            # Mark order as Paid and activate subscription in database
            updated_order = database_service.mark_order_paid(
                order_id=order["id"],
                provider_event_id=event_id
            )

            # Dispatch payment receipt email
            try:
                email_service.send_payment_receipt_email(
                    to_email=order["user_email"],
                    user_name=order.get("user_name", "Valued Customer"),
                    order_code=order["order_code"],
                    plan=order["plan"],
                    amount=float(order["amount"]),
                    currency="$"
                )
            except Exception as em_err:
                print(f"[Payment Webhook Notice] Email receipt dispatch error: {em_err}")

            security_service.log_security_event(
                "AUTOMATED_PAYMENT_SUCCESS",
                client_ip,
                order["user_email"],
                f"Activated {order['plan']} plan for user {order['user_id']}. Order: {order['order_code']}"
            )

            return 200, {
                "success": True,
                "order_code": order["order_code"],
                "plan": order["plan"],
                "status": "Paid"
            }

        elif event_type == "payment_intent.payment_failed":
            session_id = data_obj.get("id")
            metadata = data_obj.get("metadata", {})
            last_error = data_obj.get("last_payment_error", {}).get("message", "Payment declined")
            order = None
            if session_id:
                order = database_service.get_subscription_order_by_session_id(session_id)
            if not order and metadata.get("order_id"):
                order = database_service.get_subscription_order_by_id(metadata.get("order_id"))
            if not order and metadata.get("order_code"):
                with database_service.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("SELECT * FROM subscription_orders WHERE order_code = ?", (metadata.get("order_code"),))
                    r = cursor.fetchone()
                    order = dict(r) if r else None

            if order:
                database_service.mark_order_failed(order["id"], reason=last_error)
                try:
                    email_service.send_payment_failed_email(
                        to_email=order["user_email"],
                        user_name=order.get("user_name", "Valued Customer"),
                        order_code=order["order_code"],
                        plan=order["plan"],
                        reason=last_error
                    )
                except Exception:
                    pass

            return 200, {"success": True, "event": "payment_failed_recorded"}

        elif event_type == "charge.refunded":
            charge_id = data_obj.get("id")
            metadata = data_obj.get("metadata", {})
            order = None
            if charge_id:
                order = database_service.get_subscription_order_by_session_id(charge_id)
            if not order and metadata.get("order_id"):
                order = database_service.get_subscription_order_by_id(metadata.get("order_id"))
            if not order and metadata.get("order_code"):
                with database_service.get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("SELECT * FROM subscription_orders WHERE order_code = ?", (metadata.get("order_code"),))
                    r = cursor.fetchone()
                    order = dict(r) if r else None

            if order:
                database_service.mark_order_refunded(order["id"], reason="Customer refund issued via Stripe")

            return 200, {"success": True, "event": "refund_recorded"}

        # Unhandled event types acknowledged with 200 OK
        return 200, {"success": True, "unhandled_event": event_type}


payment_service = PaymentGatewayService()
