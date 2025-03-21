import time
import pandas as pd
from typing import List, Tuple, Dict, Optional
import os
import sqlite3
from itertools import product

# Import categories from models
from models.pl_wiki_categories import polish_wikipedia_categories


class WikiPathAnalyzer:
    def __init__(self, lang='pl', db_path=None, max_depth=100, root_category="Kategorie"):
        self.lang = lang
        self.db_path = db_path or f"./db_data/{lang}wiki.sqlite"
        self.max_depth = max_depth
        self.root_category = root_category
        self.conn = None

    def connect(self):
        """Connect to the SQLite database."""
        try:
            self.conn = sqlite3.connect(self.db_path)
            return True
        except sqlite3.Error as e:
            print(f"Database connection error: {e}")
            return False

    def disconnect(self):
        """Close the database connection."""
        if self.conn:
            self.conn.close()
            self.conn = None

    def format_wiki_title(self, title: str) -> str:
        """Format article title for Wikipedia by replacing spaces with underscores."""
        return title.replace(' ', '_')

    def generate_case_combinations(self, title: str) -> List[str]:
        """Generate reasonable case combinations for a title, handling parentheses."""
        # Format title properly for wiki
        title = self.format_wiki_title(title)

        # Handle parentheses if present
        if '(' in title and ')' in title:
            before_paren = title[:title.find('(')]
            paren_content = title[title.find('(')+1:title.find(')')]
            after_paren = title[title.find(')')+1:]

            # Generate combinations for parts before, inside, and after parentheses
            before_combos = self._generate_simple_case_combinations(
                before_paren) if before_paren else ['']
            after_combos = self._generate_simple_case_combinations(
                after_paren) if after_paren else ['']

            # Handle words inside parentheses
            paren_words = paren_content.split('_')
            paren_word_combos = []

            for word in paren_words:
                if word:
                    # Generate capitalization options for each word in parentheses
                    word_caps = [word[0].upper() + word[1:] if len(word) > 1 else word[0].upper(),
                                 word[0].lower() + word[1:] if len(word) > 1 else word[0].lower()]
                    paren_word_combos.append(word_caps)

            # Generate all combinations for parenthesis content
            from itertools import product
            paren_combos = []

            if paren_word_combos:
                for combo in product(*paren_word_combos):
                    paren_combos.append('_'.join(combo))
            else:
                paren_combos = ['']

            # Combine all parts
            results = []
            for b in before_combos:
                for p in paren_combos:
                    for a in after_combos:
                        # Only add parentheses when there's content inside them
                        if p:
                            results.append(f"{b}({p}){a}")
                        else:
                            results.append(f"{b}{a}")

            # Remove duplicates while preserving order
            unique_results = []
            seen = set()
            for item in results:
                if item not in seen:
                    seen.add(item)
                    unique_results.append(item)

            if "(" in title:
                print(unique_results)
            return unique_results

        # If no parentheses, use simple case combinations
        return self._generate_simple_case_combinations(title)

    def _generate_simple_case_combinations(self, text: str) -> List[str]:
        """Generate case combinations for text without parentheses."""
        if not text:
            return ['']

        words = text.split('_')
        if not words:
            return [text]

        results = []

        # Original case
        results.append(text)

        # All lowercase
        results.append(text.lower())

        # First word capitalized, rest lowercase
        if len(words) > 0:
            results.append(
                '_'.join([words[0].capitalize()] + [w.lower() for w in words[1:]]))

        # All words capitalized
        results.append('_'.join([w.capitalize() for w in words]))

        # Special case for Polish conjunctions
        conjunctions = {"i", "oraz", "lub", "albo", "a",
                        "lecz", "w", "na", "z", "o", "do", "od", "przez"}

        capitalized_except_conj = []
        for word in words:
            if word.lower() in conjunctions:
                capitalized_except_conj.append(word.lower())
            else:
                capitalized_except_conj.append(word.capitalize())

        results.append('_'.join(capitalized_except_conj))

        # Remove duplicates while preserving order
        unique_results = []
        seen = set()
        for item in results:
            if item not in seen:
                seen.add(item)
                unique_results.append(item)

        return unique_results

    def find_article(self, article: str) -> Tuple[bool, Optional[str]]:
        """Find an article with proper case in database."""
        if not self.conn:
            if not self.connect():
                return False, None

        cursor = self.conn.cursor()
        article_query = "SELECT page_id, page_title FROM page WHERE page_title = ? AND page_namespace = 0"

        # Try all reasonable case combinations
        case_variations = self.generate_case_combinations(article)

        for variation in case_variations:
            result = cursor.execute(article_query, (variation,)).fetchone()
            if result:
                return True, result[1]

        # If still not found, try a more flexible search using LIKE
        words = article.replace(' ', '_').split('_')
        key_words = [w for w in words if len(w) > 3]

        if key_words:
            search_words = key_words[:3]  # Use up to 3 words
            like_conditions = [
                "LOWER(page_title) LIKE ?" for _ in search_words]
            like_params = [f"%{word.lower()}%" for word in search_words]

            flexible_query = f"""
                SELECT page_id, page_title FROM page
                WHERE {' AND '.join(like_conditions)}
                AND page_namespace = 0
                LIMIT 5
            """

            results = cursor.execute(flexible_query, like_params).fetchall()

            for result in results:
                db_title = result[1].lower()
                search_title = article.lower().replace(' ', '_')

                # Compare word sets
                db_words = set(db_title.split('_'))
                search_words_set = set(search_title.split('_'))

                common_words = db_words.intersection(search_words_set)
                if len(common_words) >= len(search_words_set) / 2:
                    return True, result[1]

        return False, None

    def classify_article(self, article: str, target_categories: List[str]) -> Tuple[bool, Optional[str], Optional[int], bool]:
        """
        Classify an article by finding its category path.

        Returns:
            Tuple of (found_target, category, depth, article_found)
        """
        if not self.conn:
            if not self.connect():
                return False, None, None, False

        # Find the article with proper case
        article_found, actual_title = self.find_article(article)

        if not article_found:
            return False, None, None, False

        cursor = self.conn.cursor()
        article_query = "SELECT page_id FROM page WHERE page_title = ? AND page_namespace = 0"
        page_result = cursor.execute(article_query, (actual_title,)).fetchone()

        if not page_result:
            return False, None, None, False

        page_id = page_result[0]
        visited = set()
        current_level = [(page_id, 1)]

        while current_level and current_level[0][1] <= self.max_depth:
            next_level = []
            current_depth = current_level[0][1]
            current_ids = [item[0] for item in current_level]

            # Prepare query with placeholders
            placeholders = ','.join(['?'] * len(current_ids))
            categories_query = f"""
                SELECT cl_from, cl_to FROM categorylinks
                WHERE cl_from IN ({placeholders})
            """

            cursor.execute(categories_query, current_ids)
            results = cursor.fetchall()

            for page_id, category_name in results:
                # Check if this is a target category
                if category_name in target_categories:
                    return True, category_name, current_depth, True

                # Check if this is the root category
                if category_name == self.root_category:
                    return

                # If not already visited, add to next level
                if category_name not in visited:
                    visited.add(category_name)

                    # Get page_id for this category
                    cat_page_query = """
                        SELECT page_id FROM page 
                        WHERE page_title = ? AND page_namespace = 14
                    """
                    cat_page = cursor.execute(
                        cat_page_query, (category_name,)).fetchone()

                    if cat_page:
                        next_level.append((cat_page[0], current_depth + 1))

            # Move to next level
            current_level = next_level

        # If we only found the root category, return uncategorized
        return False, None, None, True

    def analyze_path(self, path: List[str], target_categories: List[str]) -> Tuple[int, List[Tuple[str, Optional[str], bool]]]:
        """
        Analyze a path of articles and determine category transitions.

        Returns:
            Tuple containing (number of category transitions, list of article info)
        """
        if not self.connect():
            return 0, []

        try:
            article_categories = []
            category_transitions = 0
            prev_category = None
            not_found_count = 0

            for article in path:
                found, category, _, article_found = self.classify_article(
                    article, target_categories)

                if not article_found:
                    not_found_count += 1
                    article_categories.append((article, None, False))
                    if prev_category is not None:
                        category_transitions += 1
                    prev_category = None
                    continue

                if found:
                    article_categories.append((article, category, True))
                    if prev_category is not None and category != prev_category:
                        category_transitions += 1
                    prev_category = category
                else:
                    article_categories.append((article, None, True))
                    if prev_category is not None:
                        category_transitions += 1
                    prev_category = None

            if not_found_count > 0:
                print(f"Warning: {
                      not_found_count} articles were not found in the database")

            return category_transitions, article_categories

        finally:
            self.disconnect()


def read_paths_from_csv(csv_path: str) -> List[List[str]]:
    """Read article paths from CSV file, handling different formats."""
    try:
        df = pd.read_csv(csv_path)

        # Check if we have a path column
        if 'path' in df.columns:
            paths = []
            for path_str in df['path']:
                # Handle different separators
                for sep in ['→', '->', ',', ' ']:
                    if sep in path_str:
                        path = [p.strip() for p in path_str.split(sep)]
                        paths.append(path)
                        break
            return paths

        # Check for node columns
        node_cols = [col for col in df.columns if col.startswith(
            'node') or col.startswith('article')]
        if node_cols:
            node_cols.sort()
            paths = []
            for _, row in df.iterrows():
                path = [row[col] for col in node_cols if pd.notna(row[col])]
                if path:
                    paths.append(path)
            return paths

        # Check for start/end columns
        if 'start_article' in df.columns and 'end_article' in df.columns:
            paths = []
            for _, row in df.iterrows():
                path = [row['start_article'], row['end_article']]
                paths.append(path)
            return paths

        # Last resort: assume each row is a path
        paths = []
        for _, row in df.iterrows():
            path = [str(val) for val in row if pd.notna(val)]
            if path:
                paths.append(path)
        return paths

    except Exception as e:
        print(f"Error reading CSV: {e}")

        # Try simpler approach
        import csv
        paths = []
        with open(csv_path, 'r') as f:
            reader = csv.reader(f)
            for row in reader:
                if row:
                    paths.append([cell.strip()
                                 for cell in row if cell.strip()])
        return paths


def save_results_to_csv(results: List[Dict], filename: str):
    """Save analysis results to CSV file."""
    df = pd.DataFrame(results)
    df.to_csv(filename, index=False)
    print(f"Saved results to {filename}")


def main():
    # Configuration
    LANG = 'pl'
    DB_PATH = f"./db_data/{LANG}wiki.sqlite"
    CSV_PATH = os.path.expanduser("~/Developer/TYP/output_data/all_paths.csv")
    MAX_DEPTH = 100
    ROOT_CATEGORY = "Kategorie"

    # Setup
    os.makedirs("logs", exist_ok=True)
    print(f"Starting path analysis from CSV: {CSV_PATH}")

    # Create analyzer
    analyzer = WikiPathAnalyzer(
        lang=LANG,
        db_path=DB_PATH,
        max_depth=MAX_DEPTH,
        root_category=ROOT_CATEGORY
    )

    # Define target categories
    target_categories = polish_wikipedia_categories
    print(f"Target categories: {len(target_categories)} categories defined")

    # Read paths from CSV
    paths = read_paths_from_csv(CSV_PATH)
    print(f"Read {len(paths)} paths from CSV")

    if not paths:
        print("No paths found in CSV file. Exiting.")
        return

    # Process paths
    results = []
    for i, path in enumerate(paths):
        print(f"\nProcessing path {
              i+1}/{len(paths)}: {' → '.join(path[:2])}{'...' if len(path) > 2 else ''}")

        if len(path) < 2:
            print(f"Skipping path {i+1}: too few nodes ({len(path)})")
            continue

        # Analyze path
        article_distance = len(path) - 1
        category_transitions, article_categories = analyzer.analyze_path(
            path, target_categories)

        # Extract info
        article_info = []
        article_found_count = 0

        for article, category, found in article_categories:
            article_info.append((article, category))
            if found:
                article_found_count += 1

        # Create result
        result = {
            "start_article": path[0],
            "end_article": path[-1],
            "article_distance": article_distance,
            "category_transitions": category_transitions,
            "path": "→".join(path),
            "category_mapping": article_info,
            "articles_found_percentage": article_found_count / len(path) * 100 if path else 0
        }

        # Print results
        print(f"Path: {' → '.join(path)}")
        print(f"Article distance: {article_distance}")
        print(f"Category transitions: {category_transitions}")
        print(f"Articles found: {
              article_found_count}/{len(path)} ({result['articles_found_percentage']:.2f}%)")

        print("Article categories:")
        for idx, (article, category, found) in enumerate(article_categories):
            status = "Found" if found else "Not found in DB"
            print(f"  {idx+1}. {article}: {category or 'Uncategorized'} ({status})")

        results.append(result)

    # Save results
    save_results_to_csv(results, "path_category_analysis.csv")

    # Generate summary
    if results:
        df = pd.DataFrame(results)
        df['category_ratio'] = df['category_transitions'] / df['article_distance']

        categorized_counts = []
        for result in results:
            categories = [cat for _, cat in result['category_mapping']]
            categorized = sum(1 for cat in categories if cat is not None)
            total = len(categories)
            categorized_counts.append((categorized, total))

        categorized_percentages = [
            cat/total*100 if total > 0 else 0 for cat, total in categorized_counts]
        df['categorized_percentage'] = categorized_percentages

        summary = {
            "avg_article_distance": df['article_distance'].mean(),
            "avg_category_transitions": df['category_transitions'].mean(),
            "avg_category_ratio": df['category_ratio'].mean(),
            "correlation": df['article_distance'].corr(df['category_transitions']),
            "avg_categorized_percentage": df['categorized_percentage'].mean(),
            "avg_articles_found_percentage": df['articles_found_percentage'].mean()
        }

        print("\n--- SUMMARY STATISTICS ---")
        for key, value in summary.items():
            print(f"{key.replace('_', ' ').title()}: {value:.2f}")


if __name__ == "__main__":
    main()
