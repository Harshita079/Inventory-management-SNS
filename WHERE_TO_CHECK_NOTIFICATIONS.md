# Where to Check Your SNS Notifications

## ✅ Current Status

Your SNS integration is **WORKING CORRECTLY**!

- ✅ Notifications are being sent to AWS SNS
- ✅ Email subscription confirmed: `harshu.shreyash64@gmail.com`
- ✅ All test notifications passed

## 📧 Check Your Email

**Primary Location:** `harshu.shreyash64@gmail.com`

1. **Check Inbox** - Look for emails with subjects like:
   - "New Item Request: [Item Name]"
   - "Request Approved: [Item Name]"
   - "Item Assigned: [Item Name]"
   - "Low Stock Alert: [Item Name]"
   - etc.

2. **Check Spam/Junk Folder** - AWS SNS emails sometimes go to spam
   - Gmail: Check "Spam" folder
   - Other providers: Check "Junk" or "Bulk" folder

3. **Search for AWS** - Search your email for:
   - "AWS" or "Amazon SNS" or "Simple Notification Service"
   - Subject: "New Item Request" or "Request Approved"

4. **Check Email Filters** - Make sure emails from AWS aren't being filtered

## 🌐 Check AWS SNS Console

**Direct Link:**
```
https://console.aws.amazon.com/sns/v3/home?region=us-east-1#/topic/arn:aws:sns:us-east-1:035786426323:inventory-notifications
```

**What to Check:**

1. **Subscriptions Tab:**
   - Should show: `harshu.shreyash64@gmail.com` with status "Confirmed"
   - If status is "PendingConfirmation", check your email for confirmation link

2. **Monitoring Tab:**
   - Look at "Message published" graph
   - Should show activity when you trigger events
   - Check "NumberOfMessagesPublished" metric

3. **Message Delivery:**
   - Go to CloudWatch → Logs
   - Filter by your topic name
   - See delivery status for each message

## 📊 Check Application Logs

In your Flask application terminal, look for:

```
[INFO] SNS notification sent successfully. MessageId: a3cf5a8b-3684-5afd-b557-3b22e60bb749
```

This confirms the message was sent to AWS SNS.

## 🧪 Test Right Now

To trigger a notification and see it immediately:

1. **As Staff User:**
   - Submit a new item request
   - You should see in logs: "SNS notification sent successfully"
   - Check email within 1-2 minutes

2. **As Admin:**
   - Approve a request
   - Staff should receive notification
   - Check email: `harshu.shreyash64@gmail.com`

3. **Create Low Stock Item:**
   - As admin, create/edit item with quantity ≤ 3
   - Admin should receive low stock alert
   - Check email

## 🔍 Troubleshooting

### If you're NOT receiving emails:

1. **Check Spam Folder** (most common issue)
   - Gmail: Settings → Filters and Blocked Addresses
   - Look for any filters blocking AWS emails

2. **Verify Subscription Status:**
   ```powershell
   python check_sns_status.py
   ```
   - Should show subscription as "Confirmed"
   - If "PendingConfirmation", check email for confirmation link

3. **Check AWS SNS Console:**
   - Go to Subscriptions tab
   - Verify email address is correct
   - Check delivery status

4. **Resubscribe if needed:**
   - In AWS SNS Console
   - Delete old subscription
   - Create new email subscription
   - Confirm via email link

5. **Check Email Provider:**
   - Some providers block AWS emails
   - Try adding `no-reply@sns.amazonaws.com` to contacts
   - Check if emails are being forwarded/filtered

### If logs show errors:

Look for these in your Flask logs:
- `Failed to send SNS notification` - Check AWS credentials
- `AccessDenied` - IAM user needs SNS publish permission
- `InvalidClientTokenId` - Wrong AWS access key

## 📱 Alternative: Subscribe via SMS

If email isn't working, try SMS:

1. Go to AWS SNS Console
2. Click on your topic
3. Click "Create subscription"
4. Choose "SMS" protocol
5. Enter phone number: `+1XXXXXXXXXX` (with country code)
6. Confirm via SMS code

## ✅ Verification Checklist

- [ ] Checked email inbox
- [ ] Checked spam/junk folder
- [ ] Searched email for "AWS" or "SNS"
- [ ] Verified subscription in AWS Console is "Confirmed"
- [ ] Checked AWS SNS Monitoring tab for message activity
- [ ] Application logs show "SNS notification sent successfully"
- [ ] Triggered a test event (submit request, approve, etc.)

## 🎯 Quick Test Command

Run this to send a test notification right now:

```powershell
python test_sns_integration.py
```

Then immediately check your email: `harshu.shreyash64@gmail.com`

---

**Remember:** AWS SNS emails can take 1-2 minutes to arrive. If you just sent a notification, wait a moment and check again!

