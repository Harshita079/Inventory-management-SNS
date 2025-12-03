# Testing AWS SNS Integration

This guide provides step-by-step instructions to test your AWS SNS integration.

## Quick Test Script

The easiest way to test your SNS setup is using the provided test script:

```powershell
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Run the test script
python test_sns_integration.py
```

This script will:
1. ✅ Check all environment variables are set
2. ✅ Verify SNS service initialization
3. ✅ Send a test notification
4. ✅ Test all notification methods

## Manual Testing Steps

### Step 1: Verify Configuration

Check your `.env` file has all required variables:

```env
AWS_SNS_ENABLED=true
AWS_SNS_TOPIC_ARN=arn:aws:sns:us-east-1:123456789012:inventory-notifications
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
```

### Step 2: Start the Flask Application

```powershell
.\venv\Scripts\Activate.ps1
python run.py
```

You should see the Flask server start. Check the logs for any SNS-related errors.

### Step 3: Test Each Notification Type

#### Test 1: New Staff Registration Notification

1. **Open browser**: Go to `http://127.0.0.1:5000`
2. **Select Staff**: Click "Staff" role
3. **Register**: Create a new staff account
4. **Check**: Admin should receive notification about new staff registration

**Expected Notification:**
- **Subject**: "New Staff Registration: [Staff Name]"
- **Recipient**: Admin (via SNS topic subscription)

#### Test 2: Item Request Submitted Notification

1. **Login as Staff**: Use the staff account you just created
2. **Submit Request**: Go to dashboard and submit an item request
3. **Check**: Admin should receive notification about new request

**Expected Notification:**
- **Subject**: "New Item Request: [Item Name]"
- **Recipient**: Admin

#### Test 3: Request Approved Notification

1. **Login as Admin**: Go to admin login
2. **View Requests**: Navigate to Requests page
3. **Approve Request**: Approve the request you just created
4. **Check**: Staff should receive TWO notifications:
   - Request approved
   - Item assigned

**Expected Notifications:**
- **Subject 1**: "Request Approved: [Item Name]"
- **Subject 2**: "Item Assigned: [Item Name]"
- **Recipient**: Staff member

#### Test 4: Request Rejected Notification

1. **As Admin**: Submit another request as staff (or create a new one)
2. **Reject Request**: Reject the request from admin dashboard
3. **Check**: Staff should receive rejection notification

**Expected Notification:**
- **Subject**: "Request Rejected: [Item Name]"
- **Recipient**: Staff member

#### Test 5: Return Requested Notification

1. **As Staff**: Go to your assigned items
2. **Request Return**: Click return on an assigned item
3. **Check**: Admin should receive notification about return request

**Expected Notification:**
- **Subject**: "Return Request: [Item Name]"
- **Recipient**: Admin

#### Test 6: Return Completed Notification

1. **As Admin**: Go to Requests page
2. **Complete Return**: Complete the return request
3. **Check**: Staff should receive notification about completed return

**Expected Notification:**
- **Subject**: "Return Completed: [Item Name]"
- **Recipient**: Staff member

#### Test 7: Low Stock Alert Notification

1. **As Admin**: Go to Inventory
2. **Create/Edit Item**: 
   - Create new item with quantity ≤ 3, OR
   - Edit existing item and set quantity to ≤ 3
3. **Check**: Admin should receive low stock alert

**Expected Notification:**
- **Subject**: "Low Stock Alert: [Item Name]"
- **Recipient**: Admin

## Verifying Notifications

### Method 1: Check Email (if subscribed via email)

1. Go to AWS SNS Console
2. Click on your topic
3. Check "Subscriptions" tab
4. If you subscribed via email, check your inbox
5. Confirm subscription if you haven't already

### Method 2: Check AWS CloudWatch

1. Go to AWS CloudWatch Console
2. Navigate to **Metrics** → **SNS**
3. Select your topic
4. Check **NumberOfMessagesPublished** metric
5. You should see metrics increasing when notifications are sent

### Method 3: Check Application Logs

Look for SNS-related log messages in your Flask application output:

```
INFO: SNS notification sent successfully. MessageId: abc-123-def
```

### Method 4: Check AWS SNS Console

1. Go to AWS SNS Console
2. Click on your topic
3. Go to **Monitoring** tab
4. Check **Message published** graph
5. You should see activity when notifications are sent

## Troubleshooting

### Notifications Not Appearing

1. **Check SNS is enabled:**
   ```powershell
   # In Python shell
   python
   >>> import os
   >>> from dotenv import load_dotenv
   >>> load_dotenv()
   >>> print(os.getenv("AWS_SNS_ENABLED"))
   # Should output: true
   ```

2. **Check AWS credentials:**
   ```powershell
   python
   >>> import os
   >>> from dotenv import load_dotenv
   >>> load_dotenv()
   >>> print(os.getenv("AWS_ACCESS_KEY_ID")[:4])  # First 4 chars
   >>> print(os.getenv("AWS_SECRET_ACCESS_KEY")[:4])  # First 4 chars
   ```

3. **Test SNS connection:**
   ```powershell
   python test_sns_integration.py
   ```

4. **Check application logs** for errors:
   - Look for "Failed to send SNS notification"
   - Check for AWS credential errors
   - Look for permission errors

### Common Errors

#### Error: "InvalidClientTokenId"
- **Cause**: Wrong AWS Access Key ID
- **Fix**: Verify `AWS_ACCESS_KEY_ID` in `.env`

#### Error: "SignatureDoesNotMatch"
- **Cause**: Wrong AWS Secret Access Key
- **Fix**: Verify `AWS_SECRET_ACCESS_KEY` in `.env`

#### Error: "AccessDenied"
- **Cause**: IAM user doesn't have SNS publish permission
- **Fix**: Add `AmazonSNSFullAccess` policy to IAM user

#### Error: "NotFound"
- **Cause**: Wrong Topic ARN or Region
- **Fix**: Verify `AWS_SNS_TOPIC_ARN` and `AWS_REGION` in `.env`

#### No Error but No Notifications
- **Cause**: Not subscribed to topic
- **Fix**: Subscribe to SNS topic (email/SMS/webhook) in AWS Console

## Testing Checklist

Use this checklist to verify all notification types:

- [ ] Test script runs successfully (`python test_sns_integration.py`)
- [ ] New staff registration sends notification
- [ ] Item request submission sends notification
- [ ] Request approval sends notification
- [ ] Request rejection sends notification
- [ ] Item assignment sends notification
- [ ] Return request sends notification
- [ ] Return completion sends notification
- [ ] Low stock alert sends notification
- [ ] All notifications appear in subscribed endpoint (email/SMS/webhook)
- [ ] CloudWatch shows message publishing metrics

## Advanced Testing

### Test with Python Shell

```powershell
python
```

```python
from app import create_app
from app.services.sns_service import get_sns_service

app = create_app()
with app.app_context():
    sns = get_sns_service()
    
    # Test a notification
    result = sns.notify_request_submitted(
        "Test User", 
        "test@example.com", 
        "Test Item", 
        123
    )
    
    print(f"Notification sent: {result}")
```

### Monitor Real-Time

1. **Terminal 1**: Run Flask app and watch logs
   ```powershell
   python run.py
   ```

2. **Terminal 2**: Monitor AWS CloudWatch
   - Go to CloudWatch → Metrics → SNS
   - Watch for new messages

3. **Browser**: Use the application to trigger events

## Success Indicators

You'll know SNS is working when:

1. ✅ Test script passes all tests
2. ✅ Application logs show "SNS notification sent successfully"
3. ✅ CloudWatch shows message publishing activity
4. ✅ You receive notifications at your subscribed endpoint
5. ✅ No errors in application logs

## Next Steps After Testing

Once testing is complete:

1. **Subscribe additional endpoints** (if needed):
   - Add more email addresses
   - Set up SMS subscriptions
   - Configure webhook endpoints
   - Set up Lambda functions

2. **Monitor in production**:
   - Set up CloudWatch alarms
   - Monitor notification delivery rates
   - Track failed notifications

3. **Optimize**:
   - Customize notification messages
   - Adjust low stock thresholds
   - Set up notification filtering

---

**Need Help?** Check the main `AWS_SNS_SETUP.md` guide for detailed setup instructions.

