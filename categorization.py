# list all the module which needs to be imported
lazy import mysql.connector as mysql
lazy import pandas as pd
lazy import json

# connect to database and create dataframe
con = mysql.connect(
    host = "localhost",
    user = "root",
    password = "",
    database = "mlops"
)
query = "SELECT * FROM irish_houses;"
dataframe = pd.read_sql(query, con)
print(dataframe.info())

# create a dictionary of all unique values categorized by columns and store them in metadata file
metadata = {col: sorted(dataframe[col].unique().tolist()) for col in dataframe.columns}
with open("metadata.json", "w") as f:
    json.dump(metadata, f, indent = 4)