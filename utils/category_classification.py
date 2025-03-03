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


def breadth_first_search():
    """
    Performs a breadth-first search through category hierarchy
    using manual iteration to avoid recursive CTEs which can be slow
    """
    start_time = time.time()

    # Get the page ID of the starting article
    article_query = "SELECT page_id FROM page WHERE page_title = ? AND page_namespace = 0"
    page_result = cursor.execute(article_query, (start_article,)).fetchone()

    if not page_result:
        print(f"Article '{start_article}' not found")
        return False, None, None

    page_id = page_result[0]

    # Keep track of categories we've seen
    visited = set()

    # Current depth level categories to check (page_id, depth)
    current_level = [(page_id, 1)]

    while current_level and current_level[0][1] <= max_depth:
        next_level = []
        current_depth = current_level[0][1]

        # Build a list of all page IDs at this level for a single query
        current_ids = [item[0] for item in current_level]

        # Use parameter substitution for the IN clause
        placeholders = ','.join(['?'] * len(current_ids))

        # Get all categories for the current batch of pages
        categories_query = f"""
            SELECT cl_from, cl_to FROM categorylinks
            WHERE cl_from IN ({placeholders})
        """

        try:
            cursor.execute(categories_query, current_ids)
            results = cursor.fetchall()

            # Process all results (page_id -> category_name pairs)
            for page_id, category_name in results:
                # Check if this is a target category
                if category_name in target_categories:
                    elapsed = (time.time() - start_time) * 1000
                    print(f"Sqlite execution: {elapsed:.2f} ms")
                    return True, category_name, current_depth

                # If not already visited, add to next level
                if category_name not in visited:
                    visited.add(category_name)

                    # Get page_id for this category to check its parents in next iteration
                    cat_page_query = """
                        SELECT page_id FROM page 
                        WHERE page_title = ? AND page_namespace = 14
                    """
                    cat_page = cursor.execute(
                        cat_page_query, (category_name,)).fetchone()

                    if cat_page:
                        next_level.append((cat_page[0], current_depth + 1))

        except sqlite3.Error as e:
            print(f"SQL error: {e}")
            break

        # Move to next level
        current_level = next_level

        print(f"Checked depth {current_depth}, found {
              len(next_level)} new categories to check")

    elapsed = (time.time() - start_time) * 1000
    print(f"Sqlite execution: {elapsed:.2f} ms")
    return False, None, None


# Run the BFS search
found, category, depth = breadth_first_search()

if found:
    print(f"SUCCESS: Article '{start_article}' is connected to target category '{
          category}' within {depth} levels")
else:
    print(f"NOT FOUND: Article '{
          start_article}' is not connected to any target categories within {max_depth} levels")

conn.close()
