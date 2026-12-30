# list all the modules which you need to import
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import joblib
import pandas as pd
import json

# start creating app and page
app = FastAPI()

# Enable CORS for frontend (allow all origins for development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origin like "http://localhost:5500"
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# load the model artifacts
artifacts = joblib.load("model_artifacts.joblib")
model = artifacts["model"]
preprocessor = artifacts["preprocessor"]

# load metadata for input validation and schema details
with open("metadata.json") as f:
    metadata = json.load(f)
# create a class for features sequencing
class features(BaseModel):
    time_period: int = Field(ge = 1, le = 11)
    property_type_x: str = Field(min_length = 9, max_length = 19)
    bedrooms_num: float = Field(ge = 1.0, le = 4.0)
    is_county_aggregate_x: bool = Field(default = False)
    year_y: int = Field(ge = 2020, le = 2025)
    half_y: int = Field(ge = 1, le = 2)
    province_y: str = Field(min_length = 6, max_length = 8)
    area_y: str = Field(min_length = 4, max_length = 9)
    is_city_y: bool = Field(default = False)

# assign the page its attributes
@app.post("/")
def home(payload: features):
    if payload.time_period not in metadata.get("time_period"):
        raise HTTPException(
            status_code = 400,
            detail = "Your is invalid. Please check it once again."
        )
    try:
        dataframe = pd.DataFrame([payload.model_dump()])
        processed_data = preprocessor.transform(dataframe)
        prediction = model.predict(processed_data)
        return {
            "Results": float(prediction[0]),
            "Expect": f"Considering the error of $25.392 you can expect between: ${prediction - 25.392} - ${prediction + 25.392}"
        }
    except Exception as e:
        raise HTTPException(
            status_code = 500,
            detail = f"You got an error which came out to be {str(e)}"
        )

