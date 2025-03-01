from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")
db = client["enwiki"]
collection = db["pages"]


def category_count():
