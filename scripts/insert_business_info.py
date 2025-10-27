import yaml
from services.business_information_service import insert_business_information

# Read Yaml
with open("constants/data_config.yaml", "r") as f:
    data = yaml.safe_load(f)

# Insert in mongoDB
insert_business_information(data)
print("Company loaded into MongoDB with business_id:", data["business_id"])
