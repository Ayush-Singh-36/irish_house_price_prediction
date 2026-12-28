# list all the modules which you need to import
lazy import mysql.connector as mysql
lazy import pandas as pd
lazy from sklearn.model_selection import train_test_split
lazy from sklearn.compose import ColumnTransformer
lazy from sklearn.preprocessing import OneHotEncoder, StandardScaler
lazy from sklearn.linear_model import LinearRegression
lazy from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
lazy import joblib

# connect to database and create a dataframe out of it
con = mysql.connect(
    host= "localhost",
    user = "root", 
    password = "",
    database = "mlops",
)
query = "SELECT * FROM irish_houses"
dataframe = pd.read_sql(query, con)
print(dataframe.info())
print(dataframe.describe())
print(dataframe.head())

# divide the dataset
x = dataframe.drop(columns = ["rent_euro_y"])
y = dataframe["rent_euro_y"]
x_train, x_test, y_train, y_test = train_test_split(x, y, test_size = 0.2, random_state = 42)
categorical_cols = x_train.select_dtypes(include = ["object"]).columns.tolist()
numerical_cols = x_train.select_dtypes(include = ["number"]).columns.tolist()

# preprocess the data
preprocessor = ColumnTransformer(transformers = [("encode", OneHotEncoder(sparse_output = False, handle_unknown = "ignore"), categorical_cols), ("scale", StandardScaler(), numerical_cols)], remainder = "drop")
x_train_processed = preprocessor.fit_transform(x_train)
x_test_processed = preprocessor.transform(x_test)

# train the model
model = LinearRegression()
model.fit(x_train_processed, y_train)
y_pred = model.predict(x_test_processed)

# metrices calculation 
r2 = r2_score(y_pred, y_test)
mae = mean_absolute_error(y_pred, y_test)
mse = mean_squared_error(y_pred, y_test)

print(f"\n\nR2: {r2}")
print(f"\nMAE: {mae}")
print(f"\nMSE: {mse}")

# Save model artifacts in a joblib file
artifacts = {
    "model": model,
    "preprocessor": preprocessor
}
joblib.dump(artifacts, "model_artifacts.joblib")
dataframe.to_csv("sample_data.csv", index = False)
print("Model artifacts saved successfully!")