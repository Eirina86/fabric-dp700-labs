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

df = spark.sql("""
    SELECT Store, COUNT(*) AS Orders, SUM(Amount) AS Total
    FROM orders
    GROUP BY Store
""")
display(df)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
