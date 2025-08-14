#!/usr/bin/env python3
"""
Setup script for Stripe environment variables
"""
import os

def setup_stripe_environment():
    """Setup Stripe environment variables"""
    print("🔧 Setting up Stripe environment variables...")
    print("="*50)
    
    # Get current values
    current_secret = os.getenv("STRIPE_SECRET_KEY", "")
    current_publishable = os.getenv("STRIPE_PUBLISHABLE_KEY", "")
    
    print(f"Current STRIPE_SECRET_KEY: {'Set' if current_secret else 'Not set'}")
    print(f"Current STRIPE_PUBLISHABLE_KEY: {'Set' if current_publishable else 'Not set'}")
    print()
    
    # Instructions for setting environment variables
    print("📋 To set up Stripe, you need to:")
    print("1. Get your Stripe keys from: https://dashboard.stripe.com/apikeys")
    print("2. Set the environment variables using one of these methods:")
    print()
    
    print("🐚 Method 1: Shell commands (temporary - for current session)")
    print("export STRIPE_SECRET_KEY='sk_test_your_secret_key_here'")
    print("export STRIPE_PUBLISHABLE_KEY='pk_test_your_publishable_key_here'")
    print()
    
    print("🔧 Method 2: In your hosting environment")
    print("Set these in your Replit Secrets or hosting platform:")
    print("- STRIPE_SECRET_KEY = sk_test_your_secret_key_here")
    print("- STRIPE_PUBLISHABLE_KEY = pk_test_your_publishable_key_here")
    print()
    
    print("🧪 Method 3: For testing (using this script)")
    secret_key = input("Enter your Stripe Secret Key (sk_test_...): ").strip()
    publishable_key = input("Enter your Stripe Publishable Key (pk_test_...): ").strip()
    
    if secret_key and publishable_key:
        # Set environment variables for current session
        os.environ["STRIPE_SECRET_KEY"] = secret_key
        os.environ["STRIPE_PUBLISHABLE_KEY"] = publishable_key
        
        print("✅ Environment variables set for current session!")
        print("Note: These will be lost when you restart the application.")
        print("For permanent setup, use Method 1 or 2 above.")
        
        return True
    else:
        print("❌ No keys provided. Stripe will run in development mode.")
        return False

if __name__ == "__main__":
    setup_stripe_environment()
