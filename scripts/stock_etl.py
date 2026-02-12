import requests
import pandas as pd
import boto3
import os

API_KEY = "0qc3ySMkG8wLDYp1OSBR02OR7ArB61sf"
STOCK_SYMBOL = "AAPL"
BUCKET_NAME = "your-s3-bucket-name"

def extract_data():
    url = f"https://financialmodelingprep.com/api/v3/historical-price-full/{STOCK_SYMBOL}?apikey={API_KEY}"
    
    response = requests.get(url)
    if response.status_code != 200:
        raise Exception("API call failed")

    data = response.json()
    historical_data = data["historical"][:200]

    df = pd.DataFrame(historical_data)
    df = df[["date", "close"]]

    return df

def transform_data(df):
    df = df.sort_values(by="date")

    df["SMA_50"] = df["close"].rolling(window=50).mean()
    df["SMA_200"] = df["close"].rolling(window=200).mean()

    return df

def load_to_s3(df):
    file_name = f"{STOCK_SYMBOL}_stock_data.csv"
    df.to_csv(file_name, index=False)

    s3 = boto3.client("s3")
    s3.upload_file(file_name, BUCKET_NAME, file_name)

    print("File uploaded to S3 successfully")

def run_etl():
    df = extract_data()
    df = transform_data(df)
    load_to_s3(df)

if __name__ == "__main__":
    run_etl()
