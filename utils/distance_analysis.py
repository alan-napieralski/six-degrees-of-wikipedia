import random
import time
import pandas as pd
from typing import List, Tuple, Dict, Optional
import sys
import os

# Import existing functions
from utils.get_fastest_route import get_fastest_route, correct_article
from utils.category_classification import classify_wiki_article
from utils.csv_generator import append_path_to_csv
from models.pl_wiki_categories import polish_wikipedia_categories

# Configuration
LANG = 'pl'  # Language from your existing code
NUM_SAMPLES = 100  # Number of random article pairs to analyze
MAX_DEGREE = 5  # Maximum search depth for paths
TIMEOUT_MINUTES = 5  # Timeout for each path search
DB_PATH = f"./db_data/{LANG}wiki.sqlite"  # Path to SQLite database


def get_random_articles(num_pairs: int, mongodb_collection) -> List[Tuple[str, str]]:
    """
    Get random pairs of articles from MongoDB collection.

    Args:
        num_pairs: Number of article pairs to return
        mongodb_collection: MongoDB collection to query

    Returns:
        List of tuples containing (start_article, end_article)
    """
    # Assuming mongodb_collection has a count() method
    try:
        from pymongo import MongoClient
        client = MongoClient("mongodb://localhost:27017/")
        db = client[f"{LANG}wiki"]
        collection = db["pages"]

        # Get total count of articles
        total_articles = collection.count_documents({})

        article_pairs = []
        for _ in range(num_pairs):
            # Get two random articles
            start_article = None
            end_article = None

            # Keep trying until we get two valid articles
            while start_article is None or end_article is None or start_article == end_article:
                # Get random article from collection
                start_random = collection.aggregate([{"$sample": {"size": 1}}])
                end_random = collection.aggregate([{"$sample": {"size": 1}}])

                start_doc = next(start_random, None)
                end_doc = next(end_random, None)

                if start_doc and end_doc:
                    # Ensure article IDs have underscores instead of spaces
                    start_article = start_doc["_id"].replace(' ', '_')
                    end_article = end_doc["_id"].replace(' ', '_')

            article_pairs.append((start_article, end_article))

        print(f"Generated {len(article_pairs)} random article pairs")
        return article_pairs
    except Exception as e:
        print(f"Error getting random articles: {e}")
        # Alternative implementation if MongoDB query fails
        # Generate dummy article pairs with underscores
        return [("Polska", "Fizyka"), ("Matematyka", "Sport"),
                ("Historia", "Chemia"), ("Film", "Biologia")]


def format_wiki_title(title: str) -> str:
    """
    Format article title for Wikipedia by replacing spaces with underscores.

    Args:
        title: Article title

    Returns:
        Formatted title with spaces replaced by underscores
    """
    return title.replace(' ', '_')


def analyze_path_categories(path: List[str], target_categories: List[str]) -> Tuple[int, List[Tuple[str, Optional[str]]]]:
    """
    Analyze a path of articles and determine category transitions.

    Args:
        path: List of article titles
        target_categories: List of categories to check against

    Returns:
        Tuple containing (number of category transitions, list of (article, category) pairs)
    """
    article_categories = []
    category_transitions = 0
    prev_category = None

    for article in path:
        # Format article title with underscores instead of spaces
        formatted_article = format_wiki_title(article)

        # Classify article using existing function
        found, category, _ = classify_wiki_article(
            formatted_article, target_categories, max_depth=5, db_path=DB_PATH)

        if found:
            article_categories.append((article, category))
            # Check if category changed from previous article
            if prev_category is not None and category != prev_category:
                category_transitions += 1
            prev_category = category
        else:
            article_categories.append((article, None))
            # If an article has no category, it's potentially a transition
            if prev_category is not None:
                category_transitions += 1
            prev_category = None

    return category_transitions, article_categories


def save_results_to_csv(results: List[Dict], filename: str = "path_category_analysis.csv"):
    """
    Save analysis results to CSV file.

    Args:
        results: List of dictionaries with analysis results
        filename: Output CSV filename
    """
    df = pd.DataFrame(results)
    df.to_csv(filename, index=False)
    print(f"Saved results to {filename}")


def main():
    # Setup logging - but don't redirect stdout
    os.makedirs("logs", exist_ok=True)

    # Create a log file but also keep output going to terminal
    log_file = f"logs/analysis_{int(time.time())}.log"

    # Use tee-like functionality - write to both file and stdout
    class TeeLogger:
        def __init__(self, filename):
            self.terminal = sys.stdout
            self.log = open(filename, "w")

        def write(self, message):
            self.terminal.write(message)
            self.log.write(message)
            self.terminal.flush()  # Ensure immediate output
            self.log.flush()

        def flush(self):
            self.terminal.flush()
            self.log.flush()

    # Only use this if you want to capture all output to both console and file
    # Comment out if you prefer standard print statements to console only
    # sys.stdout = TeeLogger(log_file)

    print("Starting path and category distance analysis", flush=True)
    print(f"Target categories: {
          len(polish_wikipedia_categories)} categories defined", flush=True)
    print(f"DB Path: {DB_PATH}", flush=True)
    print(f"Language: {LANG}", flush=True)

    # Define target categories
    target_categories = polish_wikipedia_categories

    # Connect to MongoDB
    try:
        from pymongo import MongoClient
        client = MongoClient("mongodb://localhost:27017/")
        db = client[f"{LANG}wiki"]
        collection = db["pages"]
    except Exception as e:
        print(f"Error connecting to MongoDB: {e}")
        collection = None

    # Get random article pairs
    article_pairs = get_random_articles(NUM_SAMPLES, collection)

    # Initialize results list
    results = []

    # Process each article pair
    for i, (start_article, end_article) in enumerate(article_pairs):
        print(f"\nProcessing pair {
              i+1}/{len(article_pairs)}: {start_article} → {end_article}", flush=True)

        # Ensure article titles have underscores
        start_article_formatted = format_wiki_title(start_article)
        end_article_formatted = format_wiki_title(end_article)

        print(f"Formatted titles: {start_article_formatted} → {
              end_article_formatted}", flush=True)

        # Find path between articles
        path = get_fastest_route(
            start_article_formatted, end_article_formatted, MAX_DEGREE, TIMEOUT_MINUTES)

        if not path:
            print(f"No path found between {start_article} and {
                  end_article}", flush=True)
            continue

        # Analyze path categories
        article_distance = len(path) - 1  # Number of hops
        category_transitions, article_categories = analyze_path_categories(
            path, target_categories)

        # Prepare result dictionary
        result = {
            "start_article": start_article,
            "end_article": end_article,
            "article_distance": article_distance,
            "category_transitions": category_transitions,
            "path": "→".join(path),
            "category_mapping": article_categories
        }

        # Pretty print results
        print(f"Path: {' → '.join(path)}")
        print(f"Article distance: {article_distance}")
        print(f"Category transitions: {category_transitions}")
        print("Article categories:")
        for article, category in article_categories:
            print(f"  - {article}: {category or 'Uncategorized'}")

        # Save to CSV as we go for each individual path
        csv_row = [
            start_article,
            end_article,
            article_distance,
            category_transitions,
            "→".join(path),
            str(article_categories)
        ]
        append_path_to_csv([csv_row])

        # Add to results list
        results.append(result)

    # Save final comprehensive results
    save_results_to_csv(results, "comprehensive_path_analysis.csv")

    # Generate summary statistics
    if results:
        df = pd.DataFrame(results)

        # Calculate ratio of category transitions to article distance
        df['category_ratio'] = df['category_transitions'] / df['article_distance']

        summary = {
            "avg_article_distance": df['article_distance'].mean(),
            "avg_category_transitions": df['category_transitions'].mean(),
            "avg_category_ratio": df['category_ratio'].mean(),
            "correlation": df['article_distance'].corr(df['category_transitions'])
        }

        print("\n--- SUMMARY STATISTICS ---")
        print(f"Average article distance: {
              summary['avg_article_distance']:.2f}")
        print(f"Average category transitions: {
              summary['avg_category_transitions']:.2f}")
        print(
            f"Average category/distance ratio: {summary['avg_category_ratio']:.2f}")
        print(f"Correlation between distance and transitions: {
              summary['correlation']:.2f}")

        # Plot if matplotlib is available
        try:
            import matplotlib.pyplot as plt
            plt.figure(figsize=(10, 6))
            plt.scatter(df['article_distance'], df['category_transitions'])
            plt.xlabel('Article Distance (hops)')
            plt.ylabel('Category Transitions')
            plt.title(
                'Relationship Between Article Distance and Category Transitions')
            plt.savefig('distance_vs_transitions.png')
            print("Saved visualization to distance_vs_transitions.png")
        except ImportError:
            print("Matplotlib not available, skipping visualization")


if __name__ == "__main__":
    main()
