from pydantic import BaseModel

class ScrapeRequest(BaseModel):
    url: str
    commpany_name: str