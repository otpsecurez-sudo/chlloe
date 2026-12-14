from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
import duckdb

app = FastAPI(title="Number to Info API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

PARQUET_URL = "https://huggingface.co/datasets/aryan620501/Inddatainonefile/resolve/main/users_data.parquet"

con = None

def get_db():
    global con
    if con is None:
        con = duckdb.connect()
        con.execute("INSTALL httpfs; LOAD httpfs;")
        con.execute(f"CREATE OR REPLACE VIEW users_view AS SELECT * FROM read_parquet('{PARQUET_URL}')")
    return con

@app.get("/")
def home():
    return {
        "status": "online",
        "message": "Number to Info API - Railway",
        "usage": "/search?mobile=9876543210"
    }

@app.get("/search")
def search(mobile: str = Query(..., description="Mobile number")):
    try:
        db = get_db()
        query = """
            SELECT mobile, name, fname, address, alt, circle, id, email
            FROM users_view
            WHERE CAST(mobile AS VARCHAR) = ?
            LIMIT 5
        """
        result = db.execute(query, [mobile.strip()]).fetchall()

        if not result:
            return {"status": "error", "message": f"Number {mobile} nahi mila"}

        columns = ["mobile", "name", "fname", "address", "alt", "circle", "id", "email"]
        data = [dict(zip(columns, row)) for row in result]

        return {
            "status": "success",
            "mobile": mobile,
            "total": len(data),
            "data": data
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/health")
def health():
    return {"status": "ok"}
