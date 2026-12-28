# list all the modules which you need to import
lazy from fastapi import FastAPI, HTTPException
lazy from pydantic import BaseModel, Field
lazy import joblib
lazy import pandas as pd
lazy import json

# start creating app and page
app = FastAPI()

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
    bedrooms_x: str = Field(min_length = 7, max_length = 13)
    bedrooms_num: float = Field(ge = 1.0, le = 4.0)
    is_county_aggregate_x: bool = Field(default = False)
    year_y: int = Field(ge = 2020, le = 2025)
    half_y: int = Field(ge = 1, le = 2)
    province_y: str = Field(min_length = 6, max_length = 8)
    area_y: str = Field(min_length = 4, max_length = 9)
    is_dublin_y: bool = Field(default = False)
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
            "Expect": f"Considering the error of $25.396 you can expect between: ${prediction - 25.396} - ${prediction + 25.396}"
        }
    except Exception as e:
        raise HTTPException(
            status_code = 500,
            detail = f"You got an error which came out to be {str(e)}"
        )