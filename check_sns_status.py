"""
Quick script to check SNS status and show where to find notifications
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment
project_root = Path(__file__).parent
env_path = project_root / ".env"
if env_path.exists():
    load_dotenv(env_path)

try:
    import boto3
    from botocore.exceptions import ClientError
    
    # Get configuration
    topic_arn = os.getenv("AWS_SNS_TOPIC_ARN")
    region = os.getenv("AWS_REGION", "us-east-1")
    
    print("=" * 70)
    print("AWS SNS Status Check")
    print("=" * 70)
    print(f"\nTopic ARN: {topic_arn}")
    print(f"Region: {region}\n")
    
    # Initialize SNS client
    sns_client = boto3.client(
        'sns',
        region_name=region,
        aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY")
    )
    
    # Get topic attributes
    print("1. Checking Topic Status...")
    try:
        topic_attrs = sns_client.get_topic_attributes(TopicArn=topic_arn)
        print(f"   ✓ Topic exists and is accessible")
        print(f"   ✓ Topic Name: {topic_attrs['Attributes']['DisplayName'] or 'N/A'}")
    except ClientError as e:
        print(f"   ✗ Error accessing topic: {e}")
        sys.exit(1)
    
    # Get subscriptions
    print("\n2. Checking Subscriptions...")
    try:
        subscriptions = sns_client.list_subscriptions_by_topic(TopicArn=topic_arn)
        subs = subscriptions.get('Subscriptions', [])
        
        if not subs:
            print("   ⚠️  NO SUBSCRIPTIONS FOUND!")
            print("\n   This is why you're not receiving notifications!")
            print("   You need to subscribe to the topic to receive messages.")
        else:
            print(f"   ✓ Found {len(subs)} subscription(s):\n")
            for i, sub in enumerate(subs, 1):
                status = sub['SubscriptionArn']
                if status == 'PendingConfirmation':
                    print(f"   {i}. {sub['Protocol']}: {sub['Endpoint']}")
                    print(f"      Status: ⚠️  PENDING CONFIRMATION")
                    print(f"      → Check your {sub['Protocol']} and confirm subscription!")
                else:
                    print(f"   {i}. {sub['Protocol']}: {sub['Endpoint']}")
                    print(f"      Status: ✓ {sub['SubscriptionArn'].split(':')[-1]}")
    except ClientError as e:
        print(f"   ✗ Error checking subscriptions: {e}")
    
    # Check CloudWatch metrics (recent message count)
    print("\n3. Recent Message Activity...")
    try:
        from datetime import datetime, timedelta
        import boto3 as b3
        
        cloudwatch = b3.client('cloudwatch', region_name=region,
                              aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
                              aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"))
        
        # Get topic name for metric
        topic_name = topic_arn.split(':')[-1]
        
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=24)
        
        response = cloudwatch.get_metric_statistics(
            Namespace='AWS/SNS',
            MetricName='NumberOfMessagesPublished',
            Dimensions=[
                {'Name': 'TopicName', 'Value': topic_name}
            ],
            StartTime=start_time,
            EndTime=end_time,
            Period=3600,
            Statistics=['Sum']
        )
        
        datapoints = response.get('Datapoints', [])
        if datapoints:
            total = sum(dp['Sum'] for dp in datapoints)
            print(f"   ✓ Messages published in last 24 hours: {int(total)}")
            if total > 0:
                print(f"   ✓ Your application IS sending notifications!")
        else:
            print("   ℹ️  No messages in last 24 hours (or metrics not available yet)")
    except Exception as e:
        print(f"   ℹ️  Could not check CloudWatch metrics: {e}")
    
    print("\n" + "=" * 70)
    print("WHERE TO CHECK FOR NOTIFICATIONS:")
    print("=" * 70)
    print("\n1. AWS SNS Console:")
    print(f"   https://console.aws.amazon.com/sns/v3/home?region={region}#/topic/{topic_arn}")
    print("   → Go to 'Subscriptions' tab to see all subscribers")
    print("   → Go to 'Monitoring' tab to see message publishing graphs")
    
    print("\n2. AWS CloudWatch:")
    print(f"   https://console.aws.amazon.com/cloudwatch/home?region={region}#metricsV2:graph=~();namespace=~'AWS~2FSNS'")
    print("   → Filter by your topic name to see message metrics")
    
    print("\n3. Your Email/SMS:")
    print("   → If you subscribed via email, check your inbox (and spam folder)")
    print("   → If you subscribed via SMS, check your phone")
    print("   → Make sure you confirmed the subscription!")
    
    print("\n4. Application Logs:")
    print("   → Look for lines like: 'SNS notification sent successfully. MessageId: ...'")
    print("   → This confirms messages are being sent to AWS")
    
    if not subs:
        print("\n" + "=" * 70)
        print("⚠️  ACTION REQUIRED: Subscribe to Topic")
        print("=" * 70)
        print("\nTo receive notifications, you need to subscribe:")
        print("\nOption 1: Subscribe via Email (Easiest)")
        print("   1. Go to AWS SNS Console (link above)")
        print("   2. Click on your topic")
        print("   3. Click 'Create subscription'")
        print("   4. Choose 'Email' protocol")
        print("   5. Enter your email address")
        print("   6. Click 'Create subscription'")
        print("   7. Check your email and click confirmation link")
        
        print("\nOption 2: Subscribe via SMS")
        print("   1. Same steps as above, but choose 'SMS' protocol")
        print("   2. Enter your phone number (with country code, e.g., +1234567890)")
        print("   3. Confirm via SMS code")
        
        print("\nOption 3: Subscribe via Webhook/HTTP")
        print("   1. Choose 'HTTPS' protocol")
        print("   2. Enter your webhook URL")
        print("   3. Your endpoint must confirm subscription")
    
    print("\n" + "=" * 70)
    
except ImportError:
    print("Error: boto3 not installed. Run: pip install boto3")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

