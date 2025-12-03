# AWS SNS Integration Guide

This guide explains how to set up and configure AWS Simple Notification Service (SNS) for the Electronics Inventory Management system.

## Overview

The application uses AWS SNS to send notifications for various events:
- **Request Submitted**: Admin notified when staff submits item request
- **Request Approved**: Staff notified when their request is approved
- **Request Rejected**: Staff notified when their request is rejected
- **Item Assigned**: Staff notified when item is assigned to them
- **Return Requested**: Admin notified when staff requests to return item
- **Return Completed**: Staff notified when their return is completed
- **Low Stock Alert**: Admin notified when inventory quantity drops below threshold
- **New Staff Registration**: Admin notified when new staff member registers

## Prerequisites

1. AWS Account with SNS access
2. AWS IAM user with SNS publish permissions
3. Python `boto3` library (already added to requirements.txt)

## Step-by-Step Setup

### Step 1: Install Dependencies

```bash
# Activate virtual environment
.\venv\Scripts\Activate.ps1  # Windows PowerShell
# or
source venv/bin/activate     # Linux/Mac

# Install boto3
pip install -r requirements.txt
```

### Step 2: Create SNS Topic in AWS

1. **Log in to AWS Console**
   - Go to https://console.aws.amazon.com
   - Navigate to **Simple Notification Service (SNS)**

2. **Create a Topic**
   - Click **"Create topic"**
   - Choose **"Standard"** topic type
   - Enter topic name: `inventory-notifications` (or your preferred name)
   - Click **"Create topic"**

3. **Copy Topic ARN**
   - After creation, copy the **Topic ARN**
   - Format: `arn:aws:sns:us-east-1:123456789012:inventory-notifications`
   - You'll need this for the `.env` file

### Step 3: Create IAM User and Access Keys

1. **Create IAM User**
   - Go to **IAM** → **Users** → **Create user**
   - Enter username: `inventory-sns-user` (or your preferred name)
   - Click **"Next"**

2. **Attach Policy**
   - Select **"Attach policies directly"**
   - Search for and select: **`AmazonSNSFullAccess`** (or create custom policy with only `sns:Publish` permission)
   - Click **"Next"** → **"Create user"**

3. **Create Access Keys**
   - Click on the created user
   - Go to **"Security credentials"** tab
   - Click **"Create access key"**
   - Choose **"Application running outside AWS"**
   - Click **"Create access key"**
   - **IMPORTANT**: Copy both:
     - **Access key ID**
     - **Secret access key** (shown only once!)

### Step 4: Subscribe to Topic (Optional)

You can subscribe to the topic to receive notifications via:
- **Email**: Receive notifications via email
- **SMS**: Receive notifications via text message
- **HTTP/HTTPS**: Webhook endpoint
- **Lambda**: Trigger AWS Lambda function
- **SQS**: Send to SQS queue

**To subscribe via Email:**
1. In SNS console, click on your topic
2. Click **"Create subscription"**
3. Choose **"Email"** protocol
4. Enter your email address
5. Click **"Create subscription"**
6. Check your email and confirm subscription

### Step 5: Configure Environment Variables

1. **Copy `.env.example` to `.env`** (if not already done):
   ```powershell
   Copy-Item .env.example .env
   ```

2. **Edit `.env` file** and add your AWS credentials:
   ```env
   # AWS SNS Configuration
   AWS_SNS_ENABLED=true
   AWS_SNS_TOPIC_ARN=arn:aws:sns:us-east-1:123456789012:inventory-notifications
   AWS_REGION=us-east-1
   AWS_ACCESS_KEY_ID=your_actual_access_key_id
   AWS_SECRET_ACCESS_KEY=your_actual_secret_access_key
   ```

   **Replace:**
   - `arn:aws:sns:us-east-1:123456789012:inventory-notifications` with your actual Topic ARN
   - `us-east-1` with your AWS region (e.g., `us-west-2`, `eu-west-1`)
   - `your_actual_access_key_id` with your IAM user's Access Key ID
   - `your_actual_secret_access_key` with your IAM user's Secret Access Key

### Step 6: Test the Integration

1. **Start the Flask application:**
   ```powershell
   python run.py
   ```

2. **Trigger a notification event:**
   - Submit a request as staff
   - Approve/reject a request as admin
   - Create/update inventory item with low quantity
   - Register a new staff member

3. **Check notifications:**
   - If subscribed via email, check your inbox
   - Check AWS CloudWatch logs for SNS publish events
   - Check application logs for SNS service messages

## Configuration Options

### Enable/Disable SNS

Set `AWS_SNS_ENABLED=false` in `.env` to disable SNS notifications without removing configuration.

### Custom Region

Change `AWS_REGION` in `.env` to match your AWS region:
- `us-east-1` (N. Virginia)
- `us-west-2` (Oregon)
- `eu-west-1` (Ireland)
- `ap-southeast-1` (Singapore)
- etc.

### Low Stock Threshold

The default low stock threshold is **3**. To change it, modify the threshold value in:
- `app/services/inventory_service.py` (in `create_item` and `update_item` methods)

## Troubleshooting

### Notifications Not Sending

1. **Check SNS is enabled:**
   ```env
   AWS_SNS_ENABLED=true
   ```

2. **Verify credentials:**
   - Ensure `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` are correct
   - Verify IAM user has `sns:Publish` permission

3. **Check Topic ARN:**
   - Ensure `AWS_SNS_TOPIC_ARN` matches your actual topic ARN
   - Verify region matches (`AWS_REGION`)

4. **Check application logs:**
   - Look for SNS-related error messages
   - Common errors:
     - `InvalidClientTokenId`: Wrong access key
     - `AccessDenied`: Insufficient permissions
     - `NotFound`: Wrong topic ARN or region

### Testing Without AWS

If you want to test the application without AWS SNS:
1. Set `AWS_SNS_ENABLED=false` in `.env`
2. The application will log notification attempts but won't send them
3. All functionality will work normally, just without notifications

### Using AWS Credentials from Environment

If you prefer to use AWS credentials from environment variables or AWS CLI configuration instead of `.env`:
1. Remove `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` from `.env`
2. Configure AWS CLI: `aws configure`
3. Or set environment variables:
   ```powershell
   $env:AWS_ACCESS_KEY_ID="your_key"
   $env:AWS_SECRET_ACCESS_KEY="your_secret"
   ```

## Security Best Practices

1. **Never commit `.env` file** to version control
2. **Use IAM roles** in production (EC2, ECS, Lambda) instead of access keys
3. **Rotate access keys** regularly
4. **Use least privilege** - grant only `sns:Publish` permission, not full SNS access
5. **Use AWS Secrets Manager** or Parameter Store for production credentials

## Custom Notification Templates

To customize notification messages, edit:
- `app/services/sns_service.py` - Modify notification methods
- Each method has `subject` and `message` parameters you can customize

## Monitoring

Monitor SNS notifications via:
- **AWS CloudWatch**: View SNS metrics and logs
- **SNS Console**: Check message delivery status
- **Application Logs**: Check Flask application logs for SNS service messages

## Cost Considerations

- **SNS Pricing**: First 1 million requests/month are free, then $0.50 per million
- **Data Transfer**: Free within same region, charges apply for cross-region
- **SMS**: Additional charges if using SMS subscriptions

For typical usage, SNS costs are minimal (< $1/month for most applications).

## Support

For issues or questions:
1. Check application logs
2. Check AWS CloudWatch logs
3. Verify AWS credentials and permissions
4. Review this documentation

---

**Last Updated**: Integration completed with full SNS support for all inventory management events.

