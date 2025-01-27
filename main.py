import mysql.connector


def execute_sql_file(mysql_config, sql_file_path):
    try:
        # Connect to the MySQL server
        connection = mysql.connector.connect(
            host=mysql_config["host"],
            user=mysql_config["user"],
            password=mysql_config["password"],
            database=mysql_config["database"]
        )
        cursor = connection.cursor()

        # Read and execute the SQL file
        with open(sql_file_path, "r") as sql_file:
            sql_script = sql_file.read()

        for statement in sql_script.split(";"):
            if statement.strip():  # Ignore empty statements
                print(f"Executing: {statement[:50]}...")  # Print progress
                cursor.execute(statement)

        connection.commit()  # Commit changes
        print("SQL script executed successfully!")

    except mysql.connector.Error as err:
        print(f"Error: {err}")
    finally:
        # Close the connection
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# MySQL server configuration
mysql_config = {
    "host": "localhost",
    "user": "typ",
    "password": "mysqlpass",
    "database": "localhost"
}

# Path to your SQL file
db_config = "page_links_config.sql"
sql_file_path = "split_files/chunk_2.sql"

# Execute the SQL file
execute_sql_file(mysql_config, db_config)

execute_sql_file(mysql_config, sql_file_path)
