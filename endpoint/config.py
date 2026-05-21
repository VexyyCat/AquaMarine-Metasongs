"""from pymongo import MongoClient

connection_string = "mongodb://localhost:27017/"
client = MongoClient(connection_string)
#try:
db = client['aquamarine']

users_col           = db['users']
songs_col           = db['songs']
searches_col        = db['searches']
favorites_col       = db['favorites']
recommendations_col = db['recommendations']

client.admin.command('ping')
    #print("Connected to MongoDB successfully!")
#except Exception as e:
    #print(f"Error connecting to MongoDB: {e}")
    """
from pymongo import MongoClient
import os

connection_string = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
client = MongoClient(connection_string)

db = client[os.getenv("DB_NAME", "aquamarine")]

users_col           = db['users']
songs_col           = db['songs']
searches_col        = db['searches']
favorites_col       = db['favorites']
recommendations_col = db['recommendations']

client.admin.command('ping')