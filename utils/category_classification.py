import argparse
import sqlite3
import os.path
import sys
import time

parser = argparse.ArgumentParser()
parser.add_argument('-d', '--depth', type=int,
                    help='Maximum depth to search up the category hierarchy')
parser.add_argument('--db', help='Path to the database file',
                    default="./db_data/enwiki.sqlite")
parser.add_argument('start_article', help='The starting article title')
parser.add_argument('target_categories', nargs='+',
                    help='List of target categories to search for')
args = parser.parse_args()

max_depth = args.depth if args.depth is not None else 10
db_path = args.db
start_article = args.start_article
target_categories = set(args.target_categories)

print(f"Database file exists: {os.path.exists(db_path)}")

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
except sqlite3.Error as e:
    print(f"Detailed SQLite error: {e}")
    sys.exit(1)


def check_target_categories_recursive():
    """
    Uses a single recursive SQL query to find if the start article
    has any of the target categories within the specified depth.
    """
    start_time = time.time()

    # Format target categories for SQL IN clause
    target_categories_str = ', '.join(f"'{cat}'" for cat in target_categories)

    # This query does a recursive search up the category tree
    recursive_query = f"""
    WITH RECURSIVE CategoryPath AS (
        -- Base case: Get initial categories for the article
        SELECT
            cl_to AS category,
            1 AS depth
        FROM
            categorylinks
        WHERE
            cl_from = (
                SELECT page_id FROM page
                WHERE page_title = ? AND page_namespace = 0
            )

        UNION ALL

        -- Recursive case: Get parent categories
        SELECT
            cl_to AS category,
            cp.depth + 1 AS depth
        FROM
            categorylinks
        JOIN
            page ON categorylinks.cl_from = page.page_id
        JOIN
            CategoryPath cp ON page.page_title = cp.category
        WHERE
            page.page_namespace = 14
            AND cp.depth < ?
    )
    -- Check if any target category exists in the path
    SELECT
        category,
        depth
    FROM
        CategoryPath
    WHERE
        category IN ({target_categories_str})
    LIMIT 1;
    """

    try:
        result = cursor.execute(
            recursive_query, (start_article, max_depth)).fetchone()

        print(f"Sqlite execution: {(time.time() - start_time) * 1000:.2f} ms")

        if result:
            category, depth = result
            print(f"Found target category '{category}' at depth {depth}")
            return True, category, depth
        else:
            print(f"No target categories found within depth {max_depth}")
            return False, None, None

    except sqlite3.Error as e:
        print(f"Error in SQL query: {e}")
        return False, None, None


# Check if any target category exists in the hierarchy
found, category, depth = check_target_categories_recursive()

if found:
    print(f"SUCCESS: Article '{start_article}' is connected to target category '{
          category}' within {depth} levels")
else:
    print(f"NOT FOUND: Article '{
          start_article}' is not connected to any target categories within {max_depth} levels")

conn.close()
