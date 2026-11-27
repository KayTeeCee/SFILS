import os
from pymongo import MongoClient

db_host = os.getenv("DB_HOST", "localhost")
db_port = int(os.getenv("DB_PORT", "27017"))
db_name = os.getenv("DB_NAME", "SF_library")

client = MongoClient(host = db_host, port = db_port)
db = client[db_name]

print("Stats by age range")
print(f"{'Age Range':<20}{'Records':>10}{'Checkouts':>14}{'Renewals':>12}")

pipeline = [
    {"$match": {"age_range": {"$ne": ""}}},
    {"$group": {
        "_id": "$age_range",
        "records": {"$sum": 1},
        "checkouts": {"$sum": "$checkout_total"},
        "renewals": {"$sum": "$renewal_total"}
    }},
    {"$sort": {"_id": 1}}
]

for r in db.patron_activity.aggregate(pipeline):
    print(f"{r['_id']:<20}{r['records']:>10}{r['checkouts']:>14}{r['renewals']:>12}")

print("\nTotal checkouts by patron type")
print(f"{'Patron Type':<30}{'Checkouts':>14}")

pipeline = [
    {"$group": {"_id": "$patron_id", "checkouts": {"$sum": "$checkout_total"}}},
    {"$lookup": {"from": "patrons", "localField": "_id", "foreignField": "patron_id", "as": "patron"}},
    {"$unwind": "$patron"},
    {"$group": {"_id": "$patron.patron_type_code", "checkouts": {"$sum": "$checkouts"}}},
    {"$lookup": {"from": "patron_types", "localField": "_id", "foreignField": "_id", "as": "type"}},
    {"$project": {"checkouts": 1, "name": {"$first": "$type.patron_type_definition"}}},
    {"$sort": {"checkouts": -1}}
]

for r in db.patron_activity.aggregate(pipeline):
    print(f"{str(r['name']):<30}{r['checkouts']:>14}")

client.close()
