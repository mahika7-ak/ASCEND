
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="ASCEND API",
    description="Student Growth and Opportunity Platform",
    version="1.0"
)

# Allow communication with the frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Development only
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {
        "message": "Welcome to ASCEND Backend!",
        "status": "Running successfully"
    }

@app.get("/about")
def about():
    return {
        "project": "ASCEND",
        "purpose": "Student Skill and Opportunity Platform"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy"
    }
