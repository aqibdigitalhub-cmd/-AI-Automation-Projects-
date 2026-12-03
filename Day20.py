import requests
r = requests .get("https://httpbin.org/get")
print(r.json())

import pandas as pd
data = {"Name": ["Ahmed", "Sara", "Ali"], "Budget": [500, 700, 900]}
df = pd.DataFrame(data)
print(df)

import requests

response = requests.get("https://httpbin.org/get")

print(response.status_code)
print(response.json())

from dotenv import load_dotenv

result = load_dotenv()

print("Dotenv library working successfully!")

import openai

print("OpenAI library imported successfully!")
print(openai.__version__)

import gspread

print("Gspread library imported successfully!")
print(gspread.__version__)