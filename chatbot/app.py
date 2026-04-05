from fastapi import FastAPI
from api.endpoints import router
import warnings
warnings.filterwarnings("ignore")

app = FastAPI(
    title="EzeeChatBot Backend",
    version="1"
)

app.include_router(router)