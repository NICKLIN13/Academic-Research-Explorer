import pymongo
import pandas as pd
import datetime
from datetime import datetime

def get_mongo_db():
    try:
        client = pymongo.MongoClient("mongodb://localhost:27017/")
        db = client["academicworld"]
        db.command("ping")
        return db
    except Exception as e:
        print(f"MongoDB connection error: {e}")
        return None

# Get the top keywords from a years parameter    
def get_top_keywords(db, years):
    if years is None:
        raise ValueError("Missing required 'years' parameter")

    try:
        current_year = datetime.now().year
        cutoff_year = current_year - years

        pipeline = [
            {"$match": {"year": {"$gte": cutoff_year}}},
            {"$unwind": "$keywords"},
            {"$group": {
                "_id": "$keywords.name",
                "total_citations": {"$sum": "$numCitations"},
                "count": {"$sum": 1}
            }},
            {"$sort": {"total_citations": -1}},
            {"$limit": 20}
        ]

        results = list(db["publications"].aggregate(pipeline))
        return [
            {"keyword": r["_id"], "total_citations": r["total_citations"], "count": r["count"]}
            for r in results
        ]
    except Exception as e:
        print(f"Error in get_top_keywords: {e}")
        return []