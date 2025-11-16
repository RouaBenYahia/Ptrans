from fastapi import FastAPI
import pandas as pd

app = FastAPI()

@app.get("/data")
async def get_data():
    df = pd.read_csv("data/res.csv")
    return df.to_dict(orient="records") 
