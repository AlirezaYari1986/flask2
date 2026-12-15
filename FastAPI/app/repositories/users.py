from pymongo import AsyncMongoClient


async def find_user(client: AsyncMongoClient, token: str):
    return await client["NPOUser"]["User"].find_one(
        {"token": token}, {"_id": False, "userName": True, "role": True,
                           "team": True, "province": True}
    )
