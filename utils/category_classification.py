import argparse
import sqlite3
import os.path
import time
from typing import Tuple, List, Set, Optional


LANG = 'pl'


def db_connect(db_path):
    """Connect to the SQLite database"""
    print(f"Database file exists: {os.path.exists(db_path)}")

    try:
        return sqlite3.connect(db_path)
    except sqlite3.Error as e:
        print(f"Detailed SQLite error: {e}")
        return None


def count_parent_categories(conn, category_name):
    """
    Count how many parent categories a category has.

    Args:
        conn: SQLite connection
        category_name: Name of the category to check

    Returns:
        Number of parent categories
    """
    cursor = conn.cursor()

    # First get the page ID for this category
    cat_page_query = """
        SELECT page_id FROM page 
        WHERE page_title = ? AND page_namespace = 14
    """
    cat_page = cursor.execute(cat_page_query, (category_name,)).fetchone()

    if not cat_page:
        return 0

    cat_id = cat_page[0]

    # Count the number of parent categories
    parent_count_query = """
        SELECT COUNT(cl_to) FROM categorylinks
        WHERE cl_from = ?
    """

    cursor.execute(parent_count_query, (cat_id,))
    count = cursor.fetchone()[0]

    return count


def get_category_parents(conn, category_name):
    """
    Get all parent categories of a given category.

    Args:
        conn: SQLite connection
        category_name: Name of the category

    Returns:
        List of parent category names
    """
    cursor = conn.cursor()

    # First get the page ID for this category
    cat_page_query = """
        SELECT page_id FROM page 
        WHERE page_title = ? AND page_namespace = 14
    """
    cat_page = cursor.execute(cat_page_query, (category_name,)).fetchone()

    if not cat_page:
        return []

    cat_id = cat_page[0]

    # Get all parent categories
    parent_query = """
        SELECT cl_to FROM categorylinks
        WHERE cl_from = ?
    """

    cursor.execute(parent_query, (cat_id,))
    parents = [row[0] for row in cursor.fetchall()]

    return parents


def classify_article(conn, start_article, target_categories, max_depth=10, track_path=False, skip_single_parents=False):
    """
    Performs a breadth-first search through category hierarchy to find if an article
    is connected to any of the target categories, processing one-by-one for single-parent categories.

    Args:
        conn: SQLite connection
        start_article: Article title to classify
        target_categories: Set or list of target category names
        max_depth: Maximum depth to search up the category hierarchy (default: 10)
        track_path: Whether to track and return the category path
        skip_single_parents: Whether to avoid incrementing depth for single-parent categories

    Returns:
        If track_path=False:
            Tuple of (found, category, depth) where:
                - found: Boolean indicating if a target category was found
                - category: Name of the found category or None
                - depth: Depth at which the category was found or None
        If track_path=True:
            Tuple of (found, category, depth, category_path) where:
                - category_path: List of categories traversed to reach target category
    """
    cursor = conn.cursor()
    start_time = time.time()
    # Ensure it's a set for O(1) lookups
    target_categories = set(target_categories)

    # Get the page ID of the starting article
    article_query = "SELECT page_id FROM page WHERE page_title = ? AND page_namespace = 0"
    page_result = cursor.execute(article_query, (start_article,)).fetchone()

    if not page_result:
        print(f"Article '{start_article}' not found")
        return (False, None, None, []) if track_path else (False, None, None)

    page_id = page_result[0]

    # Keep track of categories we've seen
    visited = set()

    # Get direct categories of the article
    direct_categories_query = """
        SELECT cl_to FROM categorylinks
        WHERE cl_from = ?
    """
    cursor.execute(direct_categories_query, (page_id,))
    initial_categories = [(cat[0], [cat[0]], 1)
                          # (category, path, depth)
                          for cat in cursor.fetchall()]

    # Check if any direct categories match target
    for cat, path, depth in initial_categories:
        if cat in target_categories:
            return (True, cat, depth, path) if track_path else (True, cat, depth)
        visited.add(cat)

    # Current level and queues for processing
    current_depth = 1
    current_queue = initial_categories

    while current_queue and current_depth <= max_depth:
        next_queue = []

        for category, path, depth in current_queue:
            # For each category, check how many parents it has
            parent_count = count_parent_categories(conn, category)

            # If it has only one parent and we're skipping single parents
            if parent_count == 1 and skip_single_parents:
                # Process the single parent without incrementing depth
                parents = get_category_parents(conn, category)
                if parents and parents[0] not in visited:
                    parent = parents[0]

                    # Check if this parent is a target
                    if parent in target_categories:
                        new_path = path + [parent]
                        return (True, parent, depth, new_path) if track_path else (True, parent, depth)

                    # Otherwise, add to queue with same depth
                    visited.add(parent)
                    next_queue.append((parent, path + [parent], depth))
                    print(f"Depth: {depth}")
            else:
                # Process all parents normally with depth increment
                parents = get_category_parents(conn, category)
                for parent in parents:
                    if parent not in visited:
                        # Check if this parent is a target
                        if parent in target_categories:
                            new_path = path + [parent]
                            return (True, parent, depth + 1, new_path) if track_path else (True, parent, depth + 1)

                        # Otherwise, add to queue with incremented depth
                        visited.add(parent)
                        next_queue.append((parent, path + [parent], depth + 1))

        # Move to next level
        current_queue = next_queue
        current_depth += 1

        print(f"Checked depth {
              current_depth-1}, found {len(next_queue)} new categories to check")

    elapsed = (time.time() - start_time) * 1000
    print(f"Sqlite execution: {elapsed:.2f} ms")
    return (False, None, None, []) if track_path else (False, None, None)


def get_category_path(conn, article, target_categories, max_depth=10, skip_single_parents=False):
    """
    Find the path of categories from an article to a target category.

    Args:
        conn: SQLite connection
        article: Article title to classify
        target_categories: Set or list of target category names
        max_depth: Maximum depth to search (default: 10)
        skip_single_parents: Whether to skip incrementing depth for single-parent categories

    Returns:
        Tuple of (found, category, depth, path) where path is the list of categories
    """
    return classify_article(conn, article, target_categories, max_depth,
                            track_path=True, skip_single_parents=skip_single_parents)


def analyze_category_structure(conn, article, target_categories, max_depth=10, skip_single_parents=False):
    """
    Analyzes the category structure of an article to determine if it has 
    multiple parent categories or a single path up to a target category.

    Args:
        conn: SQLite connection
        article: Article title
        target_categories: List of target category names
        max_depth: Maximum depth to search
        skip_single_parents: Whether to skip incrementing depth for single-parent categories

    Returns:
        Tuple of (found, category, branch_count, path, true_depth) where:
            - found: If a target category was found
            - category: The found category or None
            - branch_count: Number of different category branches found
            - path: The category path to the target
            - true_depth: The true depth (not counting single-parent categories if skip_single_parents=True)
    """
    cursor = conn.cursor()

    # Get direct categories of the article
    article_query = "SELECT page_id FROM page WHERE page_title = ? AND page_namespace = 0"
    page_result = cursor.execute(article_query, (article,)).fetchone()

    if not page_result:
        return False, None, 0, [], 0

    page_id = page_result[0]

    # Get direct categories
    direct_categories_query = """
        SELECT cl_to FROM categorylinks
        WHERE cl_from = ?
    """

    cursor.execute(direct_categories_query, (page_id,))
    direct_categories = [row[0] for row in cursor.fetchall()]

    # If no direct categories, return early
    if not direct_categories:
        return False, None, 0, [], 0

    # If there's a direct match with target categories
    target_set = set(target_categories)
    direct_matches = [cat for cat in direct_categories if cat in target_set]

    if direct_matches:
        # Depth is 1 because it's directly in the target category
        return True, direct_matches[0], 1, [direct_matches[0]], 1

    # Otherwise run the full algorithm
    found, category, depth, path = get_category_path(
        conn, article, target_categories, max_depth, skip_single_parents)

    if found:
        return found, category, len(direct_categories), path, depth
    else:
        return False, None, len(direct_categories), [], 0


def main():
    """Command-line entry point"""
    parser = argparse.ArgumentParser(
        description="Classify articles by searching up the category hierarchy")
    parser.add_argument('-d', '--depth', type=int,
                        help='Maximum depth to search up the category hierarchy')
    parser.add_argument('--db', help='Path to the database file',
                        default=f"./db_data/{LANG}wiki.sqlite")
    parser.add_argument('--analyze', action='store_true',
                        help='Analyze category structure including branches')
    parser.add_argument('--skip-single-parents', action='store_true',
                        help="Don't increment depth for single-parent categories")
    parser.add_argument('start_article', help='The starting article title')
    parser.add_argument('target_categories', nargs='+',
                        help='List of target categories to search for')
    args = parser.parse_args()

    # Set defaults
    max_depth = args.depth if args.depth is not None else 10
    db_path = args.db
    start_article = args.start_article
    target_categories = args.target_categories
    analyze = args.analyze
    skip_single_parents = args.skip_single_parents

    # Connect to database
    conn = db_connect(db_path)
    if conn is None:
        print(
            'Error: Cannot establish connection with sqlite server. Exiting the program...')
        return

    # Run the classification
    if analyze:
        found, category, branch_count, path, true_depth = analyze_category_structure(
            conn, start_article, target_categories, max_depth, skip_single_parents)

        if found:
            print(f"SUCCESS: Article '{
                  start_article}' is connected to target category '{category}'")
            print(f"Branch count: {branch_count}")
            print(f"True category depth: {true_depth}")
            print(f"Category path: {' -> '.join(path)}")
        else:
            print(f"NOT FOUND: Article '{
                  start_article}' is not connected to any target categories within {max_depth} levels")
    else:
        found, category, depth, path = get_category_path(
            conn, start_article, target_categories, max_depth, skip_single_parents)

        # Print results
        if found:
            print(f"SUCCESS: Article '{start_article}' is connected to target category '{
                  category}' with true depth {depth}")
            print(f"Category path: {' -> '.join(path)}")
        else:
            print(f"NOT FOUND: Article '{
                  start_article}' is not connected to any target categories within {max_depth} levels")


# Example of how to use as an imported module:
def print_category_structure(start_article, category_path, levels=0):
    """
    Print a visual representation of the category structure.

    Args:
        start_article: The starting article
        category_path: List of categories in the path
        levels: Indentation level
    """
    print(f"Article: {start_article}")
    print("Category Structure:")

    if not category_path:
        print("  No categories found")
        return

    for i, category in enumerate(category_path):
        indent = "  " * (i + 1)
        print(f"{indent}↳ {category}")


def classify_wiki_article(start_article, target_categories, max_depth=10, db_path=f"./db_data/{LANG}wiki.sqlite",
                          print_path=False, skip_single_parents=False):
    """
    Public API function for using this module from other Python code.

    Args:
        start_article: Article title to classify
        target_categories: List of target category names
        max_depth: Maximum depth to search (default: 10)
        db_path: Path to the SQLite database file
        print_path: Whether to print the category path (default: False)
        skip_single_parents: Whether to skip incrementing depth for single-parent categories

    Returns:
        Tuple of (found, category, depth) where:
            - found: Boolean indicating if a target category was found
            - category: Name of the found category or None
            - depth: Depth at which the category was found or None
    """
    conn = db_connect(db_path)
    if conn is None:
        print("Error: Connection could not been established")
        return False, None, None

    found, category, depth, path = get_category_path(
        conn, start_article, target_categories, max_depth, skip_single_parents)

    if print_path and found:
        print_category_structure(start_article, path)

    conn.close()
    return found, category, depth


def analyze_wiki_article_categories(start_article, target_categories, max_depth=10,
                                    db_path=f"./db_data/{LANG}wiki.sqlite", skip_single_parents=False):
    """
    Analyze an article's category structure including whether it has multiple branches.

    Args:
        start_article: Article title to classify
        target_categories: List of target category names
        max_depth: Maximum depth to search (default: 10)
        db_path: Path to the SQLite database file
        skip_single_parents: Whether to skip incrementing depth for single-parent categories

    Returns:
        Tuple of (found, category, branch_count, path, true_depth) where:
            - found: If a target category was found
            - category: The found category or None
            - branch_count: Number of different category branches
            - path: List of categories from article to target
            - true_depth: The true depth (not counting single-parent categories if skip_single_parents=True)
    """
    conn = db_connect(db_path)
    if conn is None:
        print("Error: Connection could not been established")
        return False, None, 0, [], 0

    result = analyze_category_structure(
        conn, start_article, target_categories, max_depth, skip_single_parents)
    conn.close()
    return result


if __name__ == "__main__":
    main()
