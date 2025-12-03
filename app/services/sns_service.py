"""
AWS SNS Notification Service
Handles sending notifications via AWS Simple Notification Service (SNS)
"""
import logging
import os
from typing import Optional, Dict, List
from flask import current_app

try:
    import boto3
    from botocore.exceptions import ClientError, BotoCoreError
    BOTO3_AVAILABLE = True
except ImportError:
    BOTO3_AVAILABLE = False
    boto3 = None

logger = logging.getLogger(__name__)


class SNSService:
    """Service for sending notifications via AWS SNS"""

    def __init__(self):
        self.sns_client = None
        self.topic_arn = os.getenv("AWS_SNS_TOPIC_ARN")
        self.region = os.getenv("AWS_REGION", "us-east-1")
        self.enabled = os.getenv("AWS_SNS_ENABLED", "false").lower() == "true"
        
        if not self.enabled:
            logger.info("AWS SNS is disabled. Set AWS_SNS_ENABLED=true to enable.")
            return
        
        if not BOTO3_AVAILABLE:
            logger.warning("boto3 is not installed. SNS notifications will be disabled.")
            self.enabled = False
            return
        
        if not self.topic_arn:
            logger.warning("AWS_SNS_TOPIC_ARN is not set. SNS notifications will be disabled.")
            self.enabled = False
            return
        
        try:
            # Initialize SNS client
            self.sns_client = boto3.client(
                'sns',
                region_name=self.region,
                aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
                aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY")
            )
            logger.info(f"SNS service initialized for topic: {self.topic_arn}")
        except Exception as e:
            logger.error(f"Failed to initialize SNS client: {str(e)}")
            self.enabled = False

    def _send_message(self, subject: str, message: str, attributes: Optional[Dict] = None) -> bool:
        """
        Send a message to SNS topic
        
        Args:
            subject: Message subject
            message: Message body
            attributes: Optional message attributes
            
        Returns:
            bool: True if message was sent successfully, False otherwise
        """
        if not self.enabled or not self.sns_client:
            logger.debug(f"SNS disabled, skipping notification: {subject}")
            return False
        
        try:
            message_attributes = {}
            if attributes:
                for key, value in attributes.items():
                    if isinstance(value, str):
                        message_attributes[key] = {
                            'DataType': 'String',
                            'StringValue': value
                        }
                    elif isinstance(value, (int, float)):
                        message_attributes[key] = {
                            'DataType': 'Number',
                            'StringValue': str(value)
                        }
            
            response = self.sns_client.publish(
                TopicArn=self.topic_arn,
                Subject=subject,
                Message=message,
                MessageAttributes=message_attributes if message_attributes else None
            )
            
            logger.info(f"SNS notification sent successfully. MessageId: {response.get('MessageId')}")
            return True
            
        except ClientError as e:
            logger.error(f"AWS SNS ClientError: {str(e)}")
            return False
        except BotoCoreError as e:
            logger.error(f"AWS SNS BotoCoreError: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error sending SNS notification: {str(e)}")
            return False

    def notify_request_submitted(self, staff_name: str, staff_email: str, item_name: str, request_id: int) -> bool:
        """Notify admin when a staff member submits a request"""
        subject = f"New Item Request: {item_name}"
        message = f"""
A new item request has been submitted:

Request ID: {request_id}
Staff Member: {staff_name} ({staff_email})
Item Requested: {item_name}

Please review and approve or reject this request in the admin dashboard.
        """.strip()
        
        attributes = {
            'event_type': 'request_submitted',
            'request_id': str(request_id),
            'staff_email': staff_email
        }
        
        return self._send_message(subject, message, attributes)

    def notify_request_approved(self, staff_name: str, staff_email: str, item_name: str, request_id: int) -> bool:
        """Notify staff when their request is approved"""
        subject = f"Request Approved: {item_name}"
        message = f"""
Your item request has been approved!

Request ID: {request_id}
Item: {item_name}

The item has been assigned to you. You can view it in your dashboard.
        """.strip()
        
        attributes = {
            'event_type': 'request_approved',
            'request_id': str(request_id),
            'staff_email': staff_email
        }
        
        return self._send_message(subject, message, attributes)

    def notify_request_rejected(self, staff_name: str, staff_email: str, item_name: str, request_id: int) -> bool:
        """Notify staff when their request is rejected"""
        subject = f"Request Rejected: {item_name}"
        message = f"""
Your item request has been rejected.

Request ID: {request_id}
Item: {item_name}

If you have questions, please contact the administrator.
        """.strip()
        
        attributes = {
            'event_type': 'request_rejected',
            'request_id': str(request_id),
            'staff_email': staff_email
        }
        
        return self._send_message(subject, message, attributes)

    def notify_item_assigned(self, staff_name: str, staff_email: str, item_name: str, assignment_id: int) -> bool:
        """Notify staff when an item is assigned to them"""
        subject = f"Item Assigned: {item_name}"
        message = f"""
An item has been assigned to you:

Assignment ID: {assignment_id}
Item: {item_name}

You can view and manage this item in your dashboard.
        """.strip()
        
        attributes = {
            'event_type': 'item_assigned',
            'assignment_id': str(assignment_id),
            'staff_email': staff_email
        }
        
        return self._send_message(subject, message, attributes)

    def notify_return_requested(self, staff_name: str, staff_email: str, item_name: str, assignment_id: int) -> bool:
        """Notify admin when staff requests to return an item"""
        subject = f"Return Request: {item_name}"
        message = f"""
A staff member has requested to return an item:

Assignment ID: {assignment_id}
Staff Member: {staff_name} ({staff_email})
Item: {item_name}

Please review and complete the return in the admin dashboard.
        """.strip()
        
        attributes = {
            'event_type': 'return_requested',
            'assignment_id': str(assignment_id),
            'staff_email': staff_email
        }
        
        return self._send_message(subject, message, attributes)

    def notify_return_completed(self, staff_name: str, staff_email: str, item_name: str, assignment_id: int) -> bool:
        """Notify staff when their return is completed"""
        subject = f"Return Completed: {item_name}"
        message = f"""
Your item return has been completed:

Assignment ID: {assignment_id}
Item: {item_name}

The item has been returned to inventory. Thank you!
        """.strip()
        
        attributes = {
            'event_type': 'return_completed',
            'assignment_id': str(assignment_id),
            'staff_email': staff_email
        }
        
        return self._send_message(subject, message, attributes)

    def notify_low_stock(self, item_name: str, category: str, quantity: int, threshold: int = 3) -> bool:
        """Notify admin when inventory is low"""
        subject = f"Low Stock Alert: {item_name}"
        message = f"""
Low stock alert for inventory item:

Item: {item_name}
Category: {category}
Current Quantity: {quantity}
Threshold: {threshold}

Please consider restocking this item.
        """.strip()
        
        attributes = {
            'event_type': 'low_stock',
            'item_name': item_name,
            'quantity': str(quantity)
        }
        
        return self._send_message(subject, message, attributes)

    def notify_new_staff_registered(self, staff_name: str, staff_email: str, department: str = None) -> bool:
        """Notify admin when a new staff member registers"""
        subject = f"New Staff Registration: {staff_name}"
        message = f"""
A new staff member has registered:

Name: {staff_name}
Email: {staff_email}
Department: {department or 'Not specified'}

You can manage staff members in the admin dashboard.
        """.strip()
        
        attributes = {
            'event_type': 'new_staff_registered',
            'staff_email': staff_email
        }
        
        return self._send_message(subject, message, attributes)

    def send_custom_notification(self, subject: str, message: str, event_type: str = "custom", 
                                 additional_attributes: Optional[Dict] = None) -> bool:
        """
        Send a custom notification
        
        Args:
            subject: Notification subject
            message: Notification message
            event_type: Type of event
            additional_attributes: Additional message attributes
            
        Returns:
            bool: True if sent successfully
        """
        attributes = {'event_type': event_type}
        if additional_attributes:
            attributes.update(additional_attributes)
        
        return self._send_message(subject, message, attributes)


# Singleton instance
_sns_service = None


def get_sns_service() -> SNSService:
    """Get or create the SNS service singleton"""
    global _sns_service
    if _sns_service is None:
        _sns_service = SNSService()
    return _sns_service

