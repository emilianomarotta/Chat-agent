from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class WhatsAppProfile(BaseModel):
    """WhatsApp user profile"""
    name: str


class WhatsAppContact(BaseModel):
    """WhatsApp contact information"""
    profile: WhatsAppProfile
    wa_id: str


class WhatsAppTextMessage(BaseModel):
    """WhatsApp text message"""
    body: str


class WhatsAppAudioMessage(BaseModel):
    """WhatsApp audio message"""
    mime_type: str
    sha256: str
    id: str
    voice: Optional[bool] = None


class WhatsAppMessage(BaseModel):
    """WhatsApp message structure"""
    from_: str = Field(..., alias="from")
    id: str
    timestamp: str
    text: Optional[WhatsAppTextMessage] = None
    audio: Optional[WhatsAppAudioMessage] = None
    type: str


class WhatsAppMessageValue(BaseModel):
    """WhatsApp webhook value structure"""
    messaging_product: str
    metadata: Dict[str, Any]
    contacts: Optional[List[WhatsAppContact]] = None
    messages: Optional[List[WhatsAppMessage]] = None


class WhatsAppChange(BaseModel):
    """WhatsApp change structure"""
    value: WhatsAppMessageValue
    field: str


class WhatsAppEntry(BaseModel):
    """WhatsApp entry structure"""
    id: str
    changes: List[WhatsAppChange]


class WhatsAppWebhook(BaseModel):
    """WhatsApp webhook payload"""
    object: str
    entry: List[WhatsAppEntry]


class WhatsAppMessageRequest(BaseModel):
    """Request to send a WhatsApp message"""
    to: str
    message: str
    business_id: Optional[str] = None


class WhatsAppMessageResponse(BaseModel):
    """Response after sending a WhatsApp message"""
    success: bool
    message_id: Optional[str] = None
    error: Optional[str] = None
