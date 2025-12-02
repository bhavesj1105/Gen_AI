from fastapi import FastAPI

app = FastAPI(
    title="VisaGuard API",
    version="0.0.1",
)

@app.get("/health")
def health():
    return {"status": "ok"}
