from pymongo import MongoClient
from  fastapi import FastAPI , HTTPException
from pydantic import BaseModel
from bson import ObjectId

app=FastAPI()

client=MongoClient("mongodb://localhost:27017/")
db=client["mydatabase"]
users_collection=db["users"]

class User(BaseModel):
    name: str
    email: str


@app.get("/")
def read_root():
    return {"message": "Welcome to the User Management API"}


@app.post("/users/")
def create_user(user: User):
    result = users_collection.insert_one(user.model_dump())
    return {"id": str(result.inserted_id)}


@app.get("/users/")
def get_all_users():
    users=list(users_collection.find())
    for user in users:
        user["_id"]=str(user["_id"])
    return users


@app.get("/users/{user_id}")
def get_user(user_id: str):
    user = users_collection.find_one({"_id": ObjectId(user_id)})
    if user:
        user["_id"] = str(user["_id"])
        return user
    else:
        raise HTTPException(status_code=404, detail="User not found")
    
@app.put("/users/{user_id}")
def update_user(user_id: str, user: User):
    result = users_collection.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": user.model_dump()}
    )
    if result.matched_count:
        return {"message": "User updated successfully"}
    else:
        raise HTTPException(status_code=404, detail="User not found")    
    

@app.delete("/users/{user_id}")
def delete_user(user_id: str):
    result = users_collection.delete_one({"_id": ObjectId(user_id)})
    if result.deleted_count:
        return {"message": "User deleted successfully"}
    else:
        raise HTTPException(status_code=404, detail="User not found")