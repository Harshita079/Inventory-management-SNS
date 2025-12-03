"""
Test script for AWS SNS Integration
Run this script to verify your SNS configuration is working correctly.
"""
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from dotenv import load_dotenv

# Load environment variables
env_path = project_root / ".env"
if env_path.exists():
    load_dotenv(env_path)
else:
    print("⚠️  Warning: .env file not found. Make sure it exists and contains your AWS credentials.")

from app import create_app
from app.services.sns_service import get_sns_service
from app.models import StaffUser, AdminUser, InventoryItem


def test_sns_configuration():
    """Test if SNS is properly configured"""
    print("=" * 60)
    print("Testing AWS SNS Configuration")
    print("=" * 60)
    
    # Check environment variables
    print("\n1. Checking Environment Variables...")
    required_vars = [
        "AWS_SNS_ENABLED",
        "AWS_SNS_TOPIC_ARN",
        "AWS_REGION",
        "AWS_ACCESS_KEY_ID",
        "AWS_SECRET_ACCESS_KEY"
    ]
    
    missing_vars = []
    for var in required_vars:
        value = os.getenv(var)
        if value:
            # Mask sensitive values
            if "SECRET" in var or "KEY" in var:
                display_value = value[:4] + "..." + value[-4:] if len(value) > 8 else "***"
            else:
                display_value = value
            print(f"   ✓ {var}: {display_value}")
        else:
            print(f"   ✗ {var}: NOT SET")
            missing_vars.append(var)
    
    if missing_vars:
        print(f"\n⚠️  Missing environment variables: {', '.join(missing_vars)}")
        return False
    
    # Check if SNS is enabled
    sns_enabled = os.getenv("AWS_SNS_ENABLED", "false").lower() == "true"
    if not sns_enabled:
        print("\n⚠️  AWS_SNS_ENABLED is not set to 'true'. SNS notifications are disabled.")
        print("   Set AWS_SNS_ENABLED=true in your .env file to enable.")
        return False
    
    print("\n✓ All environment variables are set")
    return True


def test_sns_service():
    """Test SNS service initialization"""
    print("\n2. Testing SNS Service Initialization...")
    
    try:
        sns_service = get_sns_service()
        
        if not sns_service.enabled:
            print("   ✗ SNS service is not enabled")
            return False
        
        if not sns_service.sns_client:
            print("   ✗ SNS client is not initialized")
            return False
        
        print("   ✓ SNS service initialized successfully")
        print(f"   ✓ Topic ARN: {sns_service.topic_arn}")
        print(f"   ✓ Region: {sns_service.region}")
        return True
        
    except Exception as e:
        print(f"   ✗ Error initializing SNS service: {str(e)}")
        return False


def test_sns_publish():
    """Test sending a notification via SNS"""
    print("\n3. Testing SNS Publish...")
    
    try:
        sns_service = get_sns_service()
        
        if not sns_service.enabled:
            print("   ⚠️  SNS is disabled, skipping publish test")
            return False
        
        # Send a test notification
        subject = "Test Notification - SNS Integration"
        message = """
This is a test notification from your Electronics Inventory Management system.

If you receive this message, your SNS integration is working correctly!

Timestamp: {timestamp}
        """.strip()
        
        print("   Sending test notification...")
        success = sns_service._send_message(subject, message, {'event_type': 'test'})
        
        if success:
            print("   ✓ Test notification sent successfully!")
            print("   ✓ Check your SNS topic subscriptions (email/SMS/webhook) to verify delivery")
            return True
        else:
            print("   ✗ Failed to send test notification")
            return False
            
    except Exception as e:
        print(f"   ✗ Error sending test notification: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_notification_methods():
    """Test all notification methods"""
    print("\n4. Testing Notification Methods...")
    
    try:
        sns_service = get_sns_service()
        
        if not sns_service.enabled:
            print("   ⚠️  SNS is disabled, skipping method tests")
            return False
        
        # Test each notification method
        test_cases = [
            ("notify_request_submitted", lambda: sns_service.notify_request_submitted(
                "Test Staff", "test@example.com", "Test Item", 999
            )),
            ("notify_request_approved", lambda: sns_service.notify_request_approved(
                "Test Staff", "test@example.com", "Test Item", 999
            )),
            ("notify_request_rejected", lambda: sns_service.notify_request_rejected(
                "Test Staff", "test@example.com", "Test Item", 999
            )),
            ("notify_item_assigned", lambda: sns_service.notify_item_assigned(
                "Test Staff", "test@example.com", "Test Item", 999
            )),
            ("notify_return_requested", lambda: sns_service.notify_return_requested(
                "Test Staff", "test@example.com", "Test Item", 999
            )),
            ("notify_return_completed", lambda: sns_service.notify_return_completed(
                "Test Staff", "test@example.com", "Test Item", 999
            )),
            ("notify_low_stock", lambda: sns_service.notify_low_stock(
                "Test Item", "Electronics", 2, 3
            )),
            ("notify_new_staff_registered", lambda: sns_service.notify_new_staff_registered(
                "Test Staff", "test@example.com", "IT"
            )),
        ]
        
        passed = 0
        failed = 0
        
        for method_name, test_func in test_cases:
            try:
                result = test_func()
                if result:
                    print(f"   ✓ {method_name}: OK")
                    passed += 1
                else:
                    print(f"   ✗ {method_name}: Failed")
                    failed += 1
            except Exception as e:
                print(f"   ✗ {method_name}: Error - {str(e)}")
                failed += 1
        
        print(f"\n   Results: {passed} passed, {failed} failed")
        return failed == 0
        
    except Exception as e:
        print(f"   ✗ Error testing notification methods: {str(e)}")
        return False


def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("AWS SNS Integration Test Suite")
    print("=" * 60)
    
    results = []
    
    # Test 1: Configuration
    results.append(("Configuration", test_sns_configuration()))
    
    # Test 2: Service initialization
    if results[0][1]:  # Only if config is OK
        results.append(("Service Initialization", test_sns_service()))
        
        # Test 3: Publish test
        if results[1][1]:  # Only if service is OK
            results.append(("Publish Test", test_sns_publish()))
            results.append(("Notification Methods", test_notification_methods()))
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    all_passed = all(result for _, result in results)
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✓ All tests passed! Your SNS integration is working correctly.")
        print("\nNext steps:")
        print("1. Start your Flask application: python run.py")
        print("2. Use the application to trigger real notifications:")
        print("   - Register a new staff member")
        print("   - Submit an item request")
        print("   - Approve/reject a request")
        print("   - Create inventory with low stock")
    else:
        print("✗ Some tests failed. Please check the errors above.")
        print("\nCommon issues:")
        print("- AWS credentials are incorrect")
        print("- IAM user doesn't have SNS publish permissions")
        print("- Topic ARN is incorrect")
        print("- Region doesn't match")
        print("- AWS_SNS_ENABLED is not set to 'true'")
    print("=" * 60)


if __name__ == "__main__":
    # Create Flask app context
    app = create_app()
    with app.app_context():
        main()

