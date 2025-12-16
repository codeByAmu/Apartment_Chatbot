from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")
db = client.apartment_chatbot

complaints_col = db.complaints
chat_col = db.chat_logs