from services.business_information_service import get_business_by_id

def load_send_user_contact_mode(business_id: str):
    """Load the 'send_user_contact' mode from MongoDB for a specific business."""
    try:
        business = get_business_by_id(business_id)
        if business:
            return business.get('send_user_contact', "")
        return ""
    except Exception:
        return ""
        