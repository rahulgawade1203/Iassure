import json
import os
from pymongo import MongoClient
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

MONGO_URI = os.getenv('MONGO_URI', 'mongodb+srv://rahulgawade360_db_user:rahul@cluster0.s6uqxwl.mongodb.net/?appName=Cluster0')
DB_NAME = os.getenv('DB_NAME', 'scraped_data')

# Connect to MongoDB
client = MongoClient(MONGO_URI)
db = client[DB_NAME]

print("Connected to MongoDB")
print(f"Database: {DB_NAME}")

# Function to upload JSON file to collection
def upload_json_to_collection(json_file, collection_name):
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if not isinstance(data, list):
            print(f"Error: {json_file} does not contain a list of documents")
            return
        
        collection = db[collection_name]
        
        # Clear existing data (optional)
        collection.delete_many({})
        
        # Insert data
        result = collection.insert_many(data)
        
        print(f"✅ Uploaded {len(result.inserted_ids)} documents to collection '{collection_name}'")
        
    except FileNotFoundError:
        print(f"❌ File not found: {json_file}")
    except json.JSONDecodeError:
        print(f"❌ Invalid JSON in file: {json_file}")
    except Exception as e:
        print(f"❌ Error uploading {json_file}: {e}")

# Upload each JSON file
upload_json_to_collection('books.json', 'books')
upload_json_to_collection('hm_products.json', 'hm_products')
upload_json_to_collection('png_products.json', 'png_products')
upload_json_to_collection('kidocode_electronics.json', 'kidocode_electronics')

print("\n🎉 All uploads completed!")
print("You can now query these collections from your frontend.")

# Close connection
client.close()