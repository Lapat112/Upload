from fastapi import FastAPI ,Request
from pymongo import MongoClient
import uvicorn
import os
from dotenv import load_dotenv

dataStore = []

load_dotenv()

app = FastAPI()

MONGODB_URI = os.getenv("MONGODB_URI")

client = MongoClient(MONGODB_URI)

db = client["CareerHub"]


@app.get("/")
def home():
    return {"message": "this API is running"}


@app.post("/insert")
def insert_data():
    collection = db["Users"]

    data = {
        "name": "olo"
    }

    result = collection.insert_one(data)

    return {
        "message": "Insert successful",
        "id": str(result.inserted_id)
    }






@app.post("/InputdataformGway")
async def receive_data(request: Request):

    global dataStore

    dataStore = await request.json()

    return {"message": "Receive successful"}


# แสดงข้อมูลที่รับมา
@app.get("/GetData")
async def get_data():
    return dataStore


uvicorn.run(app, host="localhost", port=9500)