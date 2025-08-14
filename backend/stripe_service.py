
import stripe
import os
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from models import User, Payment, SubscriptionHistory, CreditPurchase

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("python-dotenv not installed, using system environment variables")

logger = logging.getLogger(__name__)

# Stripe configuration
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")
STRIPE_PUBLISHABLE_KEY = os.getenv("STRIPE_PUBLISHABLE_KEY")

# Subscription plans configuration
SUBSCRIPTION_PLANS = {
    "pro": {
        "name": "Pro Plan",
        "price_id": os.getenv("STRIPE_PRO_PRICE_ID", "price_pro_monthly"),
        "amount": 2999,  # $29.99 in cents
        "currency": "usd",
        "interval": "month",
        "features": [
            "Copy trading unlocked",
            "500 monthly credits",
            "Standard AI reports",
            "Email support"
        ]
    },
    "elite": {
        "name": "Elite Plan", 
        "price_id": os.getenv("STRIPE_ELITE_PRICE_ID", "price_elite_monthly"),
        "amount": 4999,  # $49.99 in cents
        "currency": "usd",
        "interval": "month",
        "features": [
            "Premium copy trading features",
            "1500 monthly credits",
            "Advanced AI reports",
            "Priority support",
            "Advanced analytics"
        ]
    }
}

# Credit packages - €1 = 1 credit
CREDIT_PACKAGES = {
    "pack_30": {
        "name": "30 Credits Pack",
        "credits": 30,
        "price": 3000,  # €30.00 in cents
        "currency": "eur",
        "bonus_credits": 0
    },
    "pack_60": {
        "name": "60 Credits Pack", 
        "credits": 60,
        "price": 6000,  # €60.00 in cents
        "currency": "eur",
        "bonus_credits": 0
    },
    "pack_100": {
        "name": "100 Credits Pack",
        "credits": 100,
        "price": 10000,  # €100.00 in cents
        "currency": "eur",
        "bonus_credits": 0
    },
    "pack_500": {
        "name": "500 Credits Pack",
        "credits": 500,
        "price": 50000,  # €500.00 in cents
        "currency": "eur",
        "bonus_credits": 0
    },
    "pack_1000": {
        "name": "1000 Credits Pack",
        "credits": 1000,
        "price": 100000,  # €1000.00 in cents
        "currency": "eur",
        "bonus_credits": 0
    }
}

class StripeService:
    def __init__(self):
        self.enabled = bool(stripe.api_key)
        if not self.enabled:
            logger.warning("Stripe API key not configured - Stripe features disabled for development")
        else:
            logger.info("Stripe service initialized successfully")

    async def create_customer(self, user: User) -> str:
        """Create a Stripe customer for the user"""
        if not self.enabled:
            logger.warning("Stripe not enabled - returning mock customer ID")
            return f"cus_mock_{user.id}"
        try:
            customer = stripe.Customer.create(
                email=user.email,
                name=user.username,
                metadata={
                    "user_id": str(user.id),
                    "username": user.username
                }
            )
            logger.info(f"Created Stripe customer {customer.id} for user {user.id}")
            return customer.id
        except Exception as e:
            logger.error(f"Failed to create Stripe customer: {e}")
            raise

    async def create_subscription_checkout(self, user: User, plan: str, db: Session) -> Dict[str, Any]:
        """Create a Stripe checkout session for subscription"""
        if not self.enabled:
            logger.warning("Stripe not enabled - returning mock checkout session")
            return {
                "checkout_url": "https://checkout.stripe.com/mock-session",
                "session_id": "cs_mock_session_id",
                "message": "Stripe not configured - this is a mock checkout session"
            }
        try:
            if plan not in SUBSCRIPTION_PLANS:
                raise ValueError(f"Invalid subscription plan: {plan}")

            # Ensure user has a valid Stripe customer ID
            if not user.stripe_customer_id or user.stripe_customer_id.startswith('cus_mock_'):
                customer_id = await self.create_customer(user)
                user.stripe_customer_id = customer_id
                db.commit()

            plan_config = SUBSCRIPTION_PLANS[plan]
            
            checkout_session = stripe.checkout.Session.create(
                customer=user.stripe_customer_id,
                payment_method_types=['card'],
                line_items=[{
                    'price': plan_config["price_id"],
                    'quantity': 1,
                }],
                mode='subscription',
                success_url=f"{os.getenv('FRONTEND_URL', 'https://copyarena.replit.app')}/profile?session_id={{CHECKOUT_SESSION_ID}}",
                cancel_url=f"{os.getenv('FRONTEND_URL', 'https://copyarena.replit.app')}/profile",
                metadata={
                    "user_id": str(user.id),
                    "plan": plan
                }
            )
            
            logger.info(f"Created subscription checkout session {checkout_session.id} for user {user.id}")
            return {
                "checkout_url": checkout_session.url,
                "session_id": checkout_session.id
            }
        except Exception as e:
            logger.error(f"Failed to create subscription checkout: {e}")
            raise

    async def create_credits_checkout(self, user: User, package: str, db: Session) -> Dict[str, Any]:
        """Create a Stripe checkout session for credit purchase"""
        if not self.enabled:
            logger.warning("Stripe not enabled - returning mock checkout session")
            return {
                "checkout_url": "https://checkout.stripe.com/mock-session",
                "session_id": "cs_mock_credits_session_id",
                "message": "Stripe not configured - this is a mock checkout session"
            }
        try:
            if package not in CREDIT_PACKAGES:
                raise ValueError(f"Invalid credit package: {package}")

            # Ensure user has a valid Stripe customer ID
            if not user.stripe_customer_id or user.stripe_customer_id.startswith('cus_mock_'):
                customer_id = await self.create_customer(user)
                user.stripe_customer_id = customer_id
                db.commit()

            package_config = CREDIT_PACKAGES[package]
            
            checkout_session = stripe.checkout.Session.create(
                customer=user.stripe_customer_id,
                payment_method_types=['card'],
                line_items=[{
                    'price_data': {
                        'currency': package_config.get("currency", "eur"),
                        'product_data': {
                            'name': package_config["name"],
                            'description': f"{package_config['credits']} trading credits",
                        },
                        'unit_amount': package_config["price"],
                    },
                    'quantity': 1,
                }],
                mode='payment',
                success_url=f"{os.getenv('FRONTEND_URL', 'https://copyarena.replit.app')}/profile?session_id={{CHECKOUT_SESSION_ID}}",
                cancel_url=f"{os.getenv('FRONTEND_URL', 'https://copyarena.replit.app')}/profile",
                metadata={
                    "user_id": str(user.id),
                    "package": package,
                    "credits": str(package_config["credits"]),
                    "bonus_credits": str(package_config["bonus_credits"])
                }
            )
            
            logger.info(f"Created credits checkout session {checkout_session.id} for user {user.id}")
            return {
                "checkout_url": checkout_session.url,
                "session_id": checkout_session.id
            }
        except Exception as e:
            logger.error(f"Failed to create credits checkout: {e}")
            raise

    async def handle_subscription_created(self, subscription: Dict[str, Any], db: Session):
        """Handle successful subscription creation"""
        try:
            customer_id = subscription["customer"]
            user = db.query(User).filter(User.stripe_customer_id == customer_id).first()
            
            if not user:
                logger.error(f"User not found for Stripe customer {customer_id}")
                return

            # Extract plan from metadata or price ID
            plan = "pro"  # Default
            if subscription.get("items", {}).get("data"):
                price_id = subscription["items"]["data"][0]["price"]["id"]
                for plan_key, config in SUBSCRIPTION_PLANS.items():
                    if config["price_id"] == price_id:
                        plan = plan_key
                        break

            # Update user subscription
            user.subscription_plan = plan
            user.stripe_subscription_id = subscription["id"]
            user.subscription_status = subscription["status"]
            user.subscription_current_period_end = datetime.fromtimestamp(subscription["current_period_end"])
            user.subscription_cancel_at_period_end = subscription.get("cancel_at_period_end", False)

            # Add monthly credits based on plan
            if plan == "pro":
                user.credits += 500
            elif plan == "elite":
                user.credits += 1500

            # Create subscription history record
            sub_history = SubscriptionHistory(
                user_id=user.id,
                stripe_subscription_id=subscription["id"],
                plan_name=plan,
                status=subscription["status"],
                started_at=datetime.fromtimestamp(subscription["start_date"]),
                amount=subscription["items"]["data"][0]["price"]["unit_amount"] / 100,
                currency=subscription["items"]["data"][0]["price"]["currency"]
            )
            db.add(sub_history)
            db.commit()

            logger.info(f"Updated user {user.id} subscription to {plan}")
        except Exception as e:
            logger.error(f"Failed to handle subscription created: {e}")

    async def handle_payment_succeeded(self, payment_intent: Dict[str, Any], db: Session):
        """Handle successful payment"""
        try:
            # Create payment record
            customer_id = payment_intent.get("customer")
            user = db.query(User).filter(User.stripe_customer_id == customer_id).first()
            
            if not user:
                logger.error(f"User not found for payment {payment_intent['id']}")
                return

            payment = Payment(
                user_id=user.id,
                stripe_payment_intent_id=payment_intent["id"],
                amount=payment_intent["amount"] / 100,  # Convert from cents
                currency=payment_intent["currency"],
                status=payment_intent["status"],
                payment_type="credits",  # Assume credits for one-time payments
                description=payment_intent.get("description", "Credit purchase"),
                metadata=str(payment_intent.get("metadata", {}))
            )
            db.add(payment)
            db.flush()

            # Handle credit purchase if it's a credit payment
            metadata = payment_intent.get("metadata", {})
            if "credits" in metadata:
                credits = int(metadata.get("credits", 0))
                bonus_credits = int(metadata.get("bonus_credits", 0))
                total_credits = credits + bonus_credits
                
                # Add credits to user
                user.credits += total_credits
                
                # Create credit purchase record
                credit_purchase = CreditPurchase(
                    user_id=user.id,
                    payment_id=payment.id,
                    credits_purchased=credits,
                    credits_bonus=bonus_credits,
                    price_per_credit=(payment_intent["amount"] / 100) / credits if credits > 0 else 0,
                    total_amount=payment_intent["amount"] / 100
                )
                db.add(credit_purchase)

            db.commit()
            logger.info(f"Processed payment {payment_intent['id']} for user {user.id}")
        except Exception as e:
            logger.error(f"Failed to handle payment succeeded: {e}")

    async def cancel_subscription(self, user: User, db: Session) -> bool:
        """Cancel user's subscription"""
        try:
            if not user.stripe_subscription_id:
                raise ValueError("User has no active subscription")

            subscription = stripe.Subscription.modify(
                user.stripe_subscription_id,
                cancel_at_period_end=True
            )

            user.subscription_cancel_at_period_end = True
            db.commit()

            logger.info(f"Canceled subscription {user.stripe_subscription_id} for user {user.id}")
            return True
        except Exception as e:
            logger.error(f"Failed to cancel subscription: {e}")
            return False

    async def get_subscription_plans(self) -> Dict[str, Any]:
        """Get available subscription plans"""
        return SUBSCRIPTION_PLANS

    async def get_credit_packages(self) -> Dict[str, Any]:
        """Get available credit packages"""
        return CREDIT_PACKAGES
    
    def get_publishable_key(self) -> str:
        """Get Stripe publishable key for frontend"""
        if not self.enabled:
            return "pk_test_disabled_for_development"
        return STRIPE_PUBLISHABLE_KEY or "pk_test_not_configured"
