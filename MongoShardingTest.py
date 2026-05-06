import os
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

def run_app():
    # Detect if running inside Docker or on Localhost
    # If the env var MONGO_HOST is not set, it defaults to localhost
    mongo_host = os.environ.get("MONGO_HOST", "localhost")
    mongo_port = os.environ.get("MONGO_PORT", "27018")
    
    uri = f"mongodb://{mongo_host}:{mongo_port}/"
    
    try:
        client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        db = client["happylearning"]
        collection = db["employees"]

        # 1. Insert Data
        employee_data = [
            {"employeeId": 101, "name": "Alice", "dept": "Engineering"},
            {"employeeId": 102, "name": "Bob", "dept": "Design"},
            {"employeeId": 103, "name": "Charlie", "dept": "Marketing"}
        ]
        
        print(f"--- Connecting to {uri} ---")
        result = collection.insert_many(employee_data)
        print(f"Successfully inserted {len(result.inserted_ids)} documents.")

        # 2. Retrieve Data
        print("\n--- Retrieving Employees ---")
        for emp in collection.find():
            print(f"ID: {emp['employeeId']} | Name: {emp['name']} | Dept: {emp['dept']}")

    except ConnectionFailure:
        print("Could not connect to MongoDB. Check your connection string and container status.")
    finally:
        client.close()

if __name__ == "__main__":
    run_app()