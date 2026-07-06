from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import chat

app = FastAPI(
    title="Thoth Chat Service",
    version="1.0.0",
    description="Standalone chat endpoint: hybrid RAG search over product data, "
                 "falling back to general LLM knowledge when a query is out of store context.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)


@app.get("/", tags=["Health Check"])
def health_check():
    return {"status": "online", "system": "thoth-chat-service"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
