from fastapi import FastAPI,HTTPException
from fastapi.responses import PlainTextResponse
import redis.asyncio as aioredis
from contextlib import asynccontextmanager
import logging

logging.basicConfig(level=logging.INFO)
redis=aioredis.Redis(host="localhost",port=6379,db=0,decode_responses=False)

@asynccontextmanager
async def lifespan(app:FastAPI):
    try:
        pong=await redis.ping()
        if pong:
            logging.info(" Connected to Redis")
    except Exception as e:
        logging.info(" Redis connection failed:", e)
    
    yield

    await redis.close()
    logging.info("redis closed")
app=FastAPI(lifespan=lifespan)

@app.get("/")
def check_health():
    return "ok"

@app.post("/set/{key}/{value}")
async def set_key(key:str,value:str):
    await redis.set(key,value)
    return {"status": "success", "key": key, "value": value}

@app.post("/get/{key}")
async def get_value(key:str):
    value=await redis.get(key)
    if value is None:
        raise HTTPException(status_code=404, detail="Key not found")
    return {"key": key, "value": value}

@app.get("/metrics")
async def metrics():
    """Return Redis basic monitoring info."""
    info = await redis.info()
    metrics_data = {
        "used_memory_human": info["used_memory_human"],
        "connected_clients": info["connected_clients"],
        "total_commands_processed": info["total_commands_processed"],
        "instantaneous_ops_per_sec": info["instantaneous_ops_per_sec"],
    }
    return {"info":info,"data":metrics_data}

