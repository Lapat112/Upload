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
from mysql.connector import pooling

load_dotenv()
receivedData = None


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




# ==============================
# CarrerHub
# ==============================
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
                    ''' INSERT INTO public."CV"("FullName", "Profes", "Email", "address", "Phon", "Bio")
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
                    ''' INSERT INTO public."SearchforPersonnel"("jobName", "jobType", "salary",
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


# ==============================
# CarrerHub END
# ==============================



# ==============================
# WarehouseManager
# ==============================

class Product(BaseModel):
    Name: str
    Remaining: int
    Price: float






@app.post("/AddProduct")
async def add_product(data: Product):
    conn = None
    cursor = None

    try:
        conn = mysql_pool.get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            """
            INSERT INTO product (Name, Remaining, Price)
            VALUES (%s, %s, %s)
            """,
            (data.Name, data.Remaining, data.Price)
        )

        conn.commit()

        result = {
            "insertId": cursor.lastrowid,
            "affectedRows": cursor.rowcount
        }

        return {
            "message": "เพิ่มข้อมูลสำเร็จ",
            "result": result
        }

    except Exception as error:
        if conn:
            conn.rollback()

        print(error)

        raise HTTPException(
            status_code=500,
            detail="เพิ่มข้อมูลไม่สำเร็จ"
        )

    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()



#offilne
# class SalesRecord(BaseModel):
#     Name: str
#     QuantitySold: int
#     Profit: float
#     Day: str


# @app.post("/SellProduct/SalesRecord")
# async def sales_record(body: SalesRecord):
#     try:
#         async with pool.acquire() as conn:
#             async with conn.cursor() as cur:
#                 await cur.execute(
#                     "INSERT INTO selltrace (Name, QuantitySold, Profit, Day) VALUES (%s, %s, %s, %s)",
#                     (body.Name, body.QuantitySold, body.Profit, body.Day),
#                 )
#                 result = {
#                     "affectedRows": cur.rowcount,
#                     "insertId": cur.lastrowid,
#                 }

#         return {
#             "message": "เพิ่มข้อมูลสำเร็จ",
#             "SellProduct": result,
#         }

#     except Exception as error:
#         raise HTTPException(
#             status_code=500,
#             detail={"message": "เพิ่มข้อมูลไม่สำเร็จ", "error": str(error)},
#         )


@app.delete("/Product/{item_id}")
def delete_product(item_id: int):
    conn = None
    cur = None

    try:
        conn = mysql_pool.get_connection()   # เปลี่ยนจาก pool เป็น mysql_pool
        cur = conn.cursor()

        cur.execute(
            "DELETE FROM product WHERE id = %s",
            (item_id,)
        )

        affected = cur.rowcount
        conn.commit()

        return {
            "message": "Delete success",
            "affectedRows": affected
        }

    except Exception as error:
        print(error)

        if conn:
            conn.rollback()

        raise HTTPException(
            status_code=500,
            detail={"message": "Delete failed"}
        )

    finally:
        if cur:
            cur.close()

        if conn:
            conn.close()






class ProductUpdate(BaseModel):
    Name: str
    Remaining: int
    Price: float


@app.put("/Product/{id}")
async def update_product(id: int, body: ProductUpdate):
    try:
        async with pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(
                    """
                    UPDATE dashbordproducts.product
                    SET Name = %s, Remaining = %s, Price = %s
                    WHERE id = %s
                    """,
                    (
                        body.Name,
                        body.Remaining,
                        body.Price,
                        id
                    )
                )

                affected = cur.rowcount
                await conn.commit()

        return {
            "message": "Update success",
            "affectedRows": affected
        }

    except Exception as error:
        print(error)

        raise HTTPException(
            status_code=500,
            detail={
                "message": "Update failed"
            }
        )

# ==============================
# WarehouseManager END
# ==============================










if __name__ == "__main__":
   uvicorn.run(app, host="localhost", port=9500)