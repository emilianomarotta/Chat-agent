from fastapi import FastAPI
from api.routers import chat, spider


app = FastAPI()

app.include_router(chat.router)
app.include_router(spider.router)
