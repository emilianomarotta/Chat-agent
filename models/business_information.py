from pydantic import BaseModel, Field
from typing import Optional

class BusinessInformation(BaseModel):
    business_id: str = Field(..., description="Unique business ID")
    company_name: str = Field(..., description="Company name")
    company_description: Optional[str] = Field(None, description="Company description")
    agent_name: Optional[str] = Field(None, description="Associated agent name")
    send_user_contact: Optional[str] = Field(None, description="Preferred contact method")
    contact_info: Optional[dict] = Field(None, description="Company contact information")
    input_guardrail: Optional[dict] = Field(None, description="Input guardrail configuration")
    output_guardrail: Optional[dict] = Field(None, description="Output guardrail configuration")
    whatsapp_config: Optional[dict] = Field(None, description="WhatsApp configuration (phone_number_id, token)")
