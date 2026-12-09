import os
from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from mysql.connector import pooling, IntegrityError
load_dotenv()
mysql_pool = pooling.MySQLConnectionPool(
    pool_name="warehouse_pool",
    pool_size=5,
    host=os.getenv("MYSQL_HOST"),
    port=int(os.getenv("MYSQL_PORT", 3306)),
    user=os.getenv("MYSQL_USER"),
    password=os.getenv("MYSQL_PASSWORD"),
    database=os.getenv("MYSQL_DATABASE")
)
router = APIRouter(tags=["Product"])

class Product(BaseModel):
    Name: str
    Remaining: int
    Price: float

# เก็บข้อมูล SellProduct
data = {
    "SellProductUpload": None,
    "SellProductResult": None
}

@router.post("/AddProduct")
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
        return {
            "message": "เพิ่มข้อมูลสำเร็จ",
            "result": {
                "insertId": cursor.lastrowid,
                "affectedRows": cursor.rowcount
            }
        }
    except IntegrityError as error:
        if conn:
            conn.rollback()
        if error.errno == 1062:
            raise HTTPException(status_code=409, detail="ชื่อสินค้านี้มีอยู่แล้ว")
        raise HTTPException(status_code=500, detail="Database Error")
    except Exception as error:
        if conn:
            conn.rollback()
        print(error)
        raise HTTPException(status_code=500, detail="เพิ่มข้อมูลไม่สำเร็จ")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()





class SellProduct(BaseModel):
    Name: str
    quantitysold: int
    calculatedProfit: float
    day: str

@router.post("/SellProduct")
async def sell_product(request: SellProduct):
    conn = None
    cursor = None
    try:
        print("\n========== SellProduct START ==========")
        # 1. รับข้อมูล
        print("[1] RECEIVED DATA")
        print("Name:", request.Name)
        print("quantitysold:", request.quantitysold)
        print("calculatedProfit:", request.calculatedProfit)
        print("day:", request.day)
        print("[SUCCESS] รับข้อมูลจาก Gateway แล้ว")
        # 2. เชื่อมต่อ MySQL
        print("\n[2] CONNECTING TO MYSQL")
        conn = mysql_pool.get_connection()
        print("[SUCCESS] เชื่อมต่อ MySQL สำเร็จ")
        cursor = conn.cursor()
        # 3. INSERT DATA
        print("\n[3] INSERT DATA")
        cursor.execute(
            '''
            INSERT INTO `dashbordproducts`.`selltrace`
            (`Name`, `QuantitySold`, `Profit`, `Day`)
            VALUES (%s, %s, %s, %s)
            ''',
            (request.Name, request.quantitysold, request.calculatedProfit, request.day)
        )
        print("Insert ID:", cursor.lastrowid)
        print("Affected Rows:", cursor.rowcount)
        # 4. Commit
        conn.commit()
        print("\n[4] DATABASE COMMIT")
        print("[SUCCESS] บันทึกข้อมูลลง Database สำเร็จ")
        print("========== SellProduct END ==========\n")
        return {
            "status": "success",
            "message": "บันทึกข้อมูลการขายสำเร็จ",
            "result": {
                "insertId": cursor.lastrowid,
                "affectedRows": cursor.rowcount
            }
        }
    except Exception as error:
        if conn:
            conn.rollback()
        print("\n========== SellProduct ERROR ==========")
        print("[ERROR]", repr(error))
        print("========== SellProduct FAILED ==========\n")
        raise HTTPException(
            status_code=500,
            detail={
                "status": "error",
                "message": "บันทึกข้อมูลการขายไม่สำเร็จ",
                "error": str(error)
            }
        )
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
            print("[INFO] ปิด MySQL Connection แล้ว")