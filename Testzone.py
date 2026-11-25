import os
from contextlib import asynccontextmanager
import uvicorn
import mysql.connector
from mysql.connector import pooling
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from psycopg_pool import ConnectionPool


load_dotenv()


# ==============================
# PostgreSQL Connection
# ==============================
conninfo = (
    f"host={os.getenv('DB_HOST')} "
    f"port={os.getenv('DB_PORT')} "
    f"dbname={os.getenv('DB_NAME')} "
    f"user={os.getenv('DB_USER')} "
    f"password={os.getenv('DB_PASSWORD')}"
)



# ==============================
# MySQL Connection Pool
# ==============================

mysql_pool = pooling.MySQLConnectionPool(
    pool_name="warehouse_pool",
    pool_size=5,
    host=os.getenv("MYSQL_HOST"),
    port=int(os.getenv("MYSQL_PORT", 3306)),
    user=os.getenv("MYSQL_USER"),
    password=os.getenv("MYSQL_PASSWORD"),
    database=os.getenv("MYSQL_DATABASE")
)

pool = ConnectionPool(conninfo, open=False)


# FastAPI Lifespan
@asynccontextmanager
async def lifespan(app: FastAPI):
    pool.open()
    yield
    pool.close()


# Create FastAPI
app = FastAPI(lifespan=lifespan)


# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)


# CV Data Model CarrerHub
class UploadData(BaseModel):
    FullName: str
    Profes: str
    Email: str
    address: str
    Phon: str
    Bio: str
    jobName: str
    jobType: str
    salary: str
    jobSkill: str
    userId: str


# Home
@app.get("/")
def home():
    return {
        "message": "This API is running on port 9509"
    }


# ==============================
# CareerHub 
# ==============================

# Analyze CV with Ollama
@app.post("/AI/AnalyzeCV")
async def AnalyzeCV(data: UploadData):

    prompt = f"""
    You are an AI assistant specialized in CV analysis.

    Analyze the following candidate information.

    Candidate Information:
    FullName: {data.FullName}
    Profession: {data.Profes}
    Email: {data.Email}
    Address: {data.address}
    Phone: {data.Phon}
    Bio: {data.Bio}
    Job: {data.jobName}
    JobType: {data.jobType}
    Salary: {data.salary}
    Skills: {data.jobSkill}

    Analyze the CV and return JSON only.

    Use this JSON structure:

    {{
        "Summary": "Candidate summary",
        "Skills": [],
        "Experience": "Candidate experience",
        "Strengths": [],
        "Weaknesses": [],
        "JobMatch": "Job suitability analysis"
    }}

    Do not invent experience or skills that are not present in the data.
    """

    try:
        async with httpx.AsyncClient(timeout=180) as client:

            response = await client.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": "qwen3:4b",
                    "prompt": prompt,
                    "stream": False,
                    "format": "json"
                }
            )

            response.raise_for_status()

            result = response.json()

            ai_result = json.loads(result["response"])

            print("\n========== AI ANALYSIS ==========")
            print(json.dumps(ai_result, indent=4, ensure_ascii=False))
            print("=================================\n")

            return {
                "status": "success",
                "FullName": data.FullName,
                "Analysis": ai_result
            }

    except httpx.HTTPError as e:
        raise HTTPException(
            status_code=502,
            detail=f"Ollama API Error: {str(e)}"
        )

    except (json.JSONDecodeError, KeyError) as e:
        raise HTTPException(
            status_code=500,
            detail=f"Invalid AI Response: {str(e)}"
        )

# ==============================
# CareerHub END
# ==============================


# Run Server
if __name__ == "__main__": uvicorn.run( app,host="localhost", port=9509 )
