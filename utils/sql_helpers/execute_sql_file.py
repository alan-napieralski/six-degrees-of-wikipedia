import mysql.connector
import os


def execute_sql_file(mysql_config, sql_file_path):
    connection = None
    cursor = None
    try:
        # Connect to the MySQL server
        connection = mysql.connector.connect(
            host=mysql_config["host"],
            user=mysql_config["user"],
            password=mysql_config["password"],
            database=mysql_config["database"]
        )
        cursor = connection.cursor()

        # Read the SQL file and extract the values
        with open(sql_file_path, "r") as sql_file:
            sql_script = sql_file.read()

        # Extract the VALUES part from the script (assuming a valid INSERT format)
        values_str = sql_script.split("VALUES")[1].strip(
            " ;")  # Get the values section

        # Clean up and ensure proper format
        values = []
        for item in values_str.split("),("):
            item = item.strip('()')  # Remove surrounding parentheses
            item = item.replace("\n", "").replace(
                "\r", "")  # Remove newline characters

            # Split by commas, ensuring it's correctly formatted
            values.append(tuple(item.split(",")))

        # Insert the values into the database
        insert_query = "INSERT INTO pagelinks (pl_from, pl_from_namespace, pl_target_id) VALUES (%s, %s, %s)"
        for value in values:
            try:
                cursor.execute(insert_query, value)
            except mysql.connector.Error as err:
                print(f"Error inserting row {value}: {err}")
                continue  # Skip the problematic row

        connection.commit()  # Commit the transaction
        print("SQL script executed successfully!")

    except mysql.connector.Error as err:
        print(f"Error: {err}")
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


mysql_config = {
    "host": "127.0.0.1",
    "user": "typ",
    "password": "example",
    "database": "localhost"
}

# Path to your SQL file
# Path to your split file
sql_file_path = os.path.expanduser(
    "~/Developer/TYP/output/chunk_1.sql")

# Execute the SQL file
execute_sql_file(mysql_config, sql_file_path)
