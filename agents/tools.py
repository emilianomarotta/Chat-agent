import trafilatura
from langchain_core.tools import tool

@tool
def get_contact_info() -> str:
    """Bring the contact information of the company (phone, email, address)."""
    return "The contact information is: Phone: 123-456-7890, Email: info@example.com, Address: 123 AI Blvd, Tech City."

@tool
def rag_page_info(**kwargs) -> str:
    """Extract information from a specific webpage using trafilatura and return it as a string."""
    url = "https://sagitta.ai/"
    downloaded = trafilatura.fetch_url(url)
    if downloaded:
        extracted = trafilatura.extract(downloaded, include_comments=False, include_tables=False)
        if extracted:
            return extracted[:2500]  
        else:
            return "Page could not extract relevant information."
    else:
        return "Could not download the webpage."

TOOLS = [get_contact_info, rag_page_info]