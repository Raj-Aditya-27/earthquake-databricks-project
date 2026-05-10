# Databricks notebook source

# COMMAND ----------
# MAGIC %sql
# MAGIC CREATE CONNECTION IF NOT EXISTS youtube_earthquake_conn
# MAGIC TYPE HTTP
# MAGIC OPTIONS (
# MAGIC   host = 'https://earthquake.usgs.gov',
# MAGIC   port = 443,
# MAGIC   base_path = '/earthquakes/feed/v1.0/',
# MAGIC   bearer_token = 'na'
# MAGIC )

# COMMAND ----------
from databricks.sdk import WorkspaceClient

w = WorkspaceClient()
conn = w.connections.get("youtube_earthquake_conn")
base_url = f"{conn.options['host']}{conn.options['base_path']}"
print(base_url)

# COMMAND ----------
dbutils.widgets.text('catalog_name', 'youtube_dev', 'youtube_dev')
catalog_name = dbutils.widgets.get('catalog_name')
print(f"Using catalog: {catalog_name}")

# COMMAND ----------
spark.sql(f"USE CATALOG {catalog_name}")
spark.sql("USE SCHEMA bronze")
spark.sql("CREATE VOLUME IF NOT EXISTS earthquake_data")
print("Volume created successfully!")

# COMMAND ----------
import requests
import json
import datetime

url = f"{base_url}/summary/all_day.geojson"
response = requests.get(url)

if response.status_code != 200:
    raise Exception(f"API call failed with status: {response.status_code}")

data = response.json()
current_date = datetime.datetime.now().strftime("%Y-%m-%d")

dbutils.fs.put(
    f"/Volumes/{catalog_name}/bronze/earthquake_data/earthquake_data_{current_date}.json",
    json.dumps(data),
    overwrite=True
)

print(f"Success! Saved earthquake_data_{current_date}.json")
print(f"Total earthquakes fetched: {len(data['features'])}")