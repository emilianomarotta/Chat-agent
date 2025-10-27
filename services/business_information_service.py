from pymongo import MongoClient
from models.business_information import BusinessInformation
from core.config import settings

MONGO_URI = settings.mongo_uri
DB_NAME = settings.mongo_db_name
COLLECTION_NAME = settings.mongo_collection_name

def insert_business_information(data: dict):
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]
    business = BusinessInformation(**data)
    result = collection.insert_one(business.dict())
    client.close()
    return str(result.inserted_id)


def get_business_by_id(business_id: str):
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]
    business = collection.find_one({"business_id": business_id}, {"_id": 0})
    client.close()
    return business
