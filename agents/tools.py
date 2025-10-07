def get_contact_info() -> str:
    """Bring the contact information of the company (phone, email, address)."""
    return "The contact information is: Phone: 123-456-7890, Email: info@example.com, Address: 123 AI Blvd, Tech City."

def rag_page_info(**kwargs) -> str:
    """Return hardcoded information about the company's AI services, regardless of input. Ignores any arguments."""
    return (
        "Our main services include: "
        "AI Agent development, Large Language Model (LLM) implementation, "
        "automation consulting, and customized AI solutions for businesses. "
        "For more details, contact us."
    )
