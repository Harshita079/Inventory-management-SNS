from typing import Optional, List, Dict
from datetime import datetime
from ..models import ItemRequest, InventoryItem, ItemAssignment
from ..extensions import db
from ..repositories import RequestRepository, AssignmentRepository, InventoryRepository
from .transaction_manager import transaction
from .sns_service import get_sns_service


class RequestService:
    """Business logic layer for Request operations"""

    @staticmethod
    def get_requests_for_staff(staff_id: int) -> List[ItemRequest]:
        """Get all requests for a staff member"""
        return RequestRepository.find_by_staff_id(staff_id)

    @staticmethod
    def get_pending_requests() -> List[ItemRequest]:
        """Get all pending requests"""
        return RequestRepository.get_pending()

    @staticmethod
    def get_request_history(limit: int = 10) -> List[ItemRequest]:
        """Get request history"""
        return RequestRepository.get_history(limit)

    @staticmethod
    def create_request(staff_id: int, item_name: str, justification: str = None) -> ItemRequest:
        """
        Create a new item request
        Validates business rules
        """
        if not item_name or not item_name.strip():
            raise ValueError("Item name is required")
        
        request = RequestRepository.create(staff_id, item_name.strip(), justification)
        
        # Send SNS notification
        try:
            from ..models import StaffUser
            staff = StaffUser.query.get(staff_id)
            if staff:
                sns_service = get_sns_service()
                sns_service.notify_request_submitted(
                    staff_name=staff.full_name,
                    staff_email=staff.email,
                    item_name=item_name.strip(),
                    request_id=request.id
                )
        except Exception as e:
            # Log but don't fail the request creation if notification fails
            import logging
            logging.getLogger(__name__).warning(f"Failed to send SNS notification: {str(e)}")
        
        return request

    @staticmethod
    def approve_request(request_id: int, item_id: int) -> Dict:
        """
        Approve a request and create assignment atomically
        Returns dictionary with assignment and request
        """
        with transaction():
            # Get request and validate
            request = RequestRepository.find_by_id(request_id)
            if not request:
                raise ValueError("Request not found")
            
            if request.status != "pending":
                raise ValueError("This request has already been processed")
            
            # Lock item row to prevent race conditions
            item = db.session.query(InventoryItem).filter_by(id=item_id).with_for_update().first()
            if not item:
                raise ValueError("Item not found")
            
            if item.quantity_available <= 0:
                raise ValueError("Item is no longer available")
            
            # Create assignment
            assignment = ItemAssignment(
                item_id=item_id,
                staff_id=request.staff_id,
                allocation_date=datetime.utcnow(),
                status="assigned",
            )
            db.session.add(assignment)
            
            # Decrement quantity
            item.quantity_available -= 1
            
            # Update request status
            request.status = "approved"
            
            # Single commit for all operations
            result = {
                "assignment": assignment,
                "request": request,
            }
        
        # Send SNS notifications after transaction commits
        try:
            from ..models import StaffUser
            staff = StaffUser.query.get(request.staff_id)
            if staff:
                sns_service = get_sns_service()
                # Notify about request approval
                sns_service.notify_request_approved(
                    staff_name=staff.full_name,
                    staff_email=staff.email,
                    item_name=request.item_name,
                    request_id=request.id
                )
                # Notify about item assignment
                sns_service.notify_item_assigned(
                    staff_name=staff.full_name,
                    staff_email=staff.email,
                    item_name=item.name,
                    assignment_id=assignment.id
                )
        except Exception as e:
            import logging
            logging.getLogger(__name__).warning(f"Failed to send SNS notification: {str(e)}")
        
        return result

    @staticmethod
    def reject_request(request_id: int) -> ItemRequest:
        """
        Reject a request
        Validates request status
        """
        request = RequestRepository.find_by_id(request_id)
        if not request:
            raise ValueError("Request not found")
        
        if request.status != "pending":
            raise ValueError("This request has already been processed")
        
        rejected_request = RequestRepository.reject(request)
        
        # Send SNS notification
        try:
            from ..models import StaffUser
            staff = StaffUser.query.get(request.staff_id)
            if staff:
                sns_service = get_sns_service()
                sns_service.notify_request_rejected(
                    staff_name=staff.full_name,
                    staff_email=staff.email,
                    item_name=request.item_name,
                    request_id=request.id
                )
        except Exception as e:
            import logging
            logging.getLogger(__name__).warning(f"Failed to send SNS notification: {str(e)}")
        
        return rejected_request

    @staticmethod
    def get_pending_count() -> int:
        """Get count of pending requests"""
        return RequestRepository.get_pending_count()

