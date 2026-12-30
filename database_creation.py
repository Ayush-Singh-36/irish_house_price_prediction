lazy import mysql.connector as mysql
lazy import pandas as pd
lazy from sqlalchemy import create_engine

data1 = pd.read_csv("/Users/ayushsingh/Documents/ML Models/Statistical Interface/Supervised/Regression/Linear Regression/Irish_house_price_prediction/irish_house_price_prediction/data/irish_rent_by_county.csv")
data2 = pd.read_csv("/Users/ayushsingh/Documents/ML Models/Statistical Interface/Supervised/Regression/Linear Regression/Irish_house_price_prediction/irish_house_price_prediction/data/irish_rent_specific.csv")
data3 = pd.read_csv("/Users/ayushsingh/Documents/ML Models/Statistical Interface/Supervised/Regression/Linear Regression/Irish_house_price_prediction/irish_house_price_prediction/data/irish_rent_full.csv")

#take a look at the (dataset)s
print("data1")
print("Information\n")
print(data1.info())
print("Description\n")
print(data1.describe)
print("Few Starting values\n")
print(data1.head())
data1 = data1.drop(columns = ["half_year"])

print("\ndata2")
print("Information\n")
print(data2.info())
print("Description\n")
print(data2.describe)
print("Few Starting values\n")
print(data2.head())
data2 = data2.drop(columns = ["half_year"])

print("\ndata3")
print("Information\n")
print(data3.info())
print("Description\n")
print(data3.describe)
print("Few Starting values\n")
print(data3.head())

# drop insignificant columns
data1 = data1.drop(columns = "bedrooms_num")
# print(data1.info())

# create dataframe
dataframe = pd.merge(data2, data1, on = ['county', 'time_period'], how = "left")
print(dataframe.info())
print(dataframe.describe)
dataframe = dataframe.drop(columns = ["rent_euro_x", "year_x", "half_x", "province_x", "area_x", "location_x", "is_dublin_x", "is_city_x", "bedrooms_x", "county", "location_y", "property_type_y", "bedrooms_y", "is_county_aggregate_y", "is_dublin_y"])
print(dataframe.head())
print("\ndataframe ", dataframe.info())
# create database and connect it
con = create_engine('mysql+pymysql://root@localhost/mlops')
dataframe.to_sql(name = 'irish_houses', con = con, if_exists = 'replace', index = False)
print("Database has been created, successfully!")
