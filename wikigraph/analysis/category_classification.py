import sqlite3
import os.path
import time


LANG = 'pl'


def db_connect(db_path):
    print(f"Database file exists: {os.path.exists(db_path)}")

    try:
        return sqlite3.connect(db_path)
    except sqlite3.Error as e:
        print(f"Detailed SQLite error: {e}")
        return None


def count_parent_categories(conn, category_name):
    cursor = conn.cursor()

    # get the page ID for this category
    category_page_query = """
        SELECT page_id FROM page 
        WHERE page_title = ? AND page_namespace = 14
    """
    category_page = cursor.execute(
        category_page_query, (category_name,)).fetchone()

    if not category_page:
        return 0

    cat_id = category_page[0]

    # count the number of parent categories
    parent_count_query = """
        SELECT COUNT(cl_to) FROM categorylinks
        WHERE cl_from = ?
    """

    cursor.execute(parent_count_query, (cat_id,))
    count = cursor.fetchone()[0]

    return count


def get_category_parents(conn, category_name):
    cursor = conn.cursor()

    # get the page ID for this category
    category_page_query = """
        SELECT page_id FROM page 
        WHERE page_title = ? AND page_namespace = 14
    """
    category_page = cursor.execute(
        category_page_query, (category_name,)).fetchone()

    if not category_page:
        return []

    category_id = category_page[0]

    parents_query = """
        SELECT cl_to FROM categorylinks
        WHERE cl_from = ?
    """

    cursor.execute(parents_query, (category_id,))
    parents = [row[0] for row in cursor.fetchall()]

    return parents


def classify_article(conn, start_article, target_categories, max_depth=10, skip_single_parents=True):
    """
    Performs a breadth-first search through category hierarchy to find if an article
    is connected to any of the target categories

    Args:
        conn: SQLite connection
        start_article: Article title to classify
        target_categories: List of target category names to check the article for
        max_depth: Maximum depth to search up the category hierarchy
        skip_single_parents: Whether to avoid incrementing depth for single-parent categories

    Returns:
        Tuple of (found, category, depth) where:
            - found: Boolean indicating if a target category was found
            - category: Name of the found category or None
            - depth: Depth at which the category was found or None
    """
    cursor = conn.cursor()
    start_time = time.time()
    # converting to set for a O(1) lookup
    target_categories = set(target_categories)

    # get the page ID
    article_query = "SELECT page_id FROM page WHERE page_title = ? AND page_namespace = 0"
    page_result = cursor.execute(article_query, (start_article,)).fetchone()

    if not page_result:
        print(f"Article '{start_article}' not found")
        return False, None, None

    page_id = page_result[0]

    direct_categories_query = """
        SELECT cl_to FROM categorylinks
        WHERE cl_from = ?
    """
    cursor.execute(direct_categories_query, (page_id,))
    initial_categories = [(cat[0], 1)  # (category, depth)
                          for cat in cursor.fetchall()]

    visited = set()

    # first check for success case
    for cat, depth in initial_categories:
        if cat in target_categories:
            return True, cat, depth
        visited.add(cat)

    # start BFS

    current_depth = 1
    current_queue = initial_categories

    while current_queue and current_depth <= max_depth:
        next_queue = []

        for category, depth in current_queue:
            parent_count = count_parent_categories(conn, category)

            # if it has only one parent and we're skipping single parents
            if parent_count == 1 and skip_single_parents:
                # process the parent without incrementing depth
                parents = get_category_parents(conn, category)
                if parents and parents[0] not in visited:
                    parent = parents[0]

                    if parent in target_categories:
                        return True, parent, depth

                    # if single parent isn't the target, add to queue with same depth
                    visited.add(parent)
                    next_queue.append((parent, depth))
            else:  # more than one parent
                parents = get_category_parents(conn, category)
                for parent in parents:
                    if parent not in visited:
                        if parent in target_categories:
                            return True, parent, depth + 1

                        visited.add(parent)
                        next_queue.append((parent, depth + 1))

        # next level
        current_queue = next_queue
        current_depth += 1

        print(f"Checked depth {
              current_depth-1}, found {len(next_queue)} new categories to check")

    return False, None, None
