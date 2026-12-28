# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "synapse_pyspark"
# META   },
# META   "dependencies": {
# META     "lakehouse": {
# META       "default_lakehouse": "6b82b8f4-f521-42a7-9bd0-86705afd1b4f",
# META       "default_lakehouse_name": "LH_Sales",
# META       "default_lakehouse_workspace_id": "3cb385c3-305a-4c9b-81d5-8aa659b81427",
# META       "known_lakehouses": [
# META         {
# META           "id": "6b82b8f4-f521-42a7-9bd0-86705afd1b4f"
# META         }
# META       ]
# META     }
# META   }
# META }

# CELL ********************

from pyspark.sql import Row

data = [
    Row(OrderID=1, Store="Kingston", Amount=45.0, ModifiedDate="2026-12-18"),
    Row(OrderID=2, Store="Morden",   Amount=19.5, ModifiedDate="2026-12-19"),
    Row(OrderID=3, Store="Kingston", Amount=88.0, ModifiedDate="2026-12-20"),
]
df = spark.createDataFrame(data)
df.write.format("delta").mode("overwrite").saveAsTable("orders")
display(spark.sql("SELECT * FROM orders"))


# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

from pyspark.sql import Row
hr = [Row(EmpID=1, Name="Maria", Salary=52000),
      Row(EmpID=2, Name="Atif",  Salary=48000)]
spark.createDataFrame(hr).write.format("delta").mode("overwrite").saveAsTable("hr_salaries")
display(spark.sql("SHOW TABLES"))

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
