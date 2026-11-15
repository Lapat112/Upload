import os
from contextlib import asynccontextmanager
import uvicorn
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
from psycopg_pool import ConnectionPool
from fastapi import Request
from fastapi import HTTPException

load_dotenv()
receivedData = None

conninfo = (
    f"host={os.getenv('DB_HOST')} "
    f"port={os.getenv('DB_PORT')} "
    f"dbname={os.getenv('DB_NAME')} "
    f"user={os.getenv('DB_USER')} "
    f"password={os.getenv('DB_PASSWORD')}"
)

pool = ConnectionPool(conninfo, open=False)



@asynccontextmanager
async def lifespan(app: FastAPI):
    pool.open()
    yield
    pool.close()


app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)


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





class User(BaseModel):
    name: str


@app.get("/")
def home():
    return {"message": "this API is running 9500"}



@app.post("/getinput")
async def getinput(req: Request):

    global receivedData

    print("=== REQUEST IN ===")

    print("METHOD:", req.method)
    print("CONTENT TYPE:", req.headers.get("content-type"))

    receivedData = await req.json()

    print("DATA IN:", receivedData)

    return Uploadtest(receivedData)




def Uploadtest(data):
    try:
        # แก้ตรงนี้: ดึง RawData จากข้อมูลที่ getinput รับมา
        data = data["RawData"]

        with pool.connection() as conn:
            with conn.cursor() as cur:

                cur.execute(
                    '''
                    INSERT INTO public."CV"
                    ("FullName", "Profes", "Email", "address", "Phon", "Bio")
                    VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING "Id"
                    ''',
                    (
                        data["FullName"],
                        data["Profes"],
                        data["Email"],
                        data["address"],
                        data["Phon"],
                        data["Bio"]
                    )
                )

                newId = cur.fetchone()[0]

                cur.execute(
                    '''
                    INSERT INTO public."SearchforPersonnel"
                    ("jobName", "jobType", "salary",
                     "jobSkill", "Usercreate", "Cvlink")
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ''',
                    (
                        data["jobName"],
                  
                        data["jobType"],
                        data["salary"],
                        data["jobSkill"],
                        data["userId"],
                        newId
                    )
                )

        return {"message": "เพิ่มข้อมูลสำเร็จ", "CvId": newId}

    except Exception as error:
        print("ERROR:", error)
        raise HTTPException(status_code=500, detail="เพิ่มข้อมูลไม่สำเร็จ")

""""
@app.get("/BackShowdata")
async def BackShowdata(req: Request):

    return {
        "data": receivedData
    }
"""



if __name__ == "__main__":
   uvicorn.run(app, host="localhost", port=9500)