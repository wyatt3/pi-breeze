from contextlib import asynccontextmanager
from fastapi import FastAPI
import anemometer


@asynccontextmanager
async def lifespan(app: FastAPI):
    anemometer.start()
    yield
    anemometer.stop()

app = FastAPI(title="Pi Zero API", lifespan=lifespan)

@app.get("/")
def root():
    return {
        "status": "online"
    }


@app.get("/wind-speed")
def wind_speed():
    return {
        "wind_speed": round(anemometer.get_wind_speed(), 2),
        "unit": "m/s",
        "rpm": round(anemometer.get_rpm(), 2)
    }
