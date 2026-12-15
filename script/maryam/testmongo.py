import pymongo
client = pymongo.MongoClient("mongodb://localhost:27017/")


db = client["Ericsson_20261122"]

for collection_name in db.list_collection_names():

    collection = db[collection_name]

    result = collection.find(
        {"NUMREQEGPRSBPC": {"$exists": True}}
    )

    for doc in result:
        print("Collection:", collection_name)
        print("NUMREQEGPRSBPC:", doc["NUMREQEGPRSBPC"])