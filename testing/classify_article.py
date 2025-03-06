from typing import Union
import wikipedia
from collections import Counter
import time
import sys
from models.pl_wiki_categories import polish_wikipedia_categories
from utils.category_classification import classify_wiki_article

LANG = 'pl'


def get_random_article() -> Union[str, None]:
    wikipedia.set_lang(LANG)
    """Get a random Wikipedia article title"""
    try:
        title = wikipedia.random(1)
        if not isinstance(title, str):
            raise TypeError("The random article has not been computed")
        return title
    except wikipedia.exceptions.DisambiguationError as e:
        print(f"Disambiguation page. Picking first option: {e.options[0]}")
        return e.options
    except Exception as e:
        print(f"Error fetching random article: {e}")
        return None


def run_test(num_articles: int = 1000, max_depth: int = 6) -> None:
    """
    Test many random articles against the category classifier

    Args:
        num_articles: Number of articles to test
        max_depth: Maximum category depth to search
        db_path: Path to the SQLite database
    """
    results = {
        "total": 0,
        "classified": 0,
        "categories": Counter(),
        "depths": Counter(),
        "failed": []
    }

    start_time = time.time()

    for i in range(num_articles):
        # Progress indicator
        if (i + 1) % 10 == 0 or i == 0:
            elapsed = time.time() - start_time
            avg_time = elapsed / (i + 1) if i > 0 else 0
            est_remaining = avg_time * (num_articles - i - 1)

            sys.stdout.write(f"\rProcessing article {i+1}/{num_articles} "
                             f"({(i+1)/num_articles*100:.1f}%) - "
                             f"Est. time remaining: {est_remaining:.1f}s")
            sys.stdout.flush()

        # Get random article
        article_title = get_random_article()

        if not article_title:
            continue

        article_title = article_title.replace(" ", "_")

        results["total"] += 1

        # Try to classify it
        try:
            found, category, depth = classify_wiki_article(
                article_title,
                polish_wikipedia_categories,
                max_depth
            )

            if found:
                results["classified"] += 1
                results["categories"][category] += 1
                results["depths"][depth] += 1
            else:
                results["failed"].append(article_title)
        except Exception as e:
            print(f"\nError classifying article '{article_title}': {e}")

    # Calculate final statistics
    total_time = time.time() - start_time
    success_rate = (results["classified"] / results["total"]
                    ) * 100 if results["total"] > 0 else 0

    # Print results
    print("\n\n=== CLASSIFICATION TEST RESULTS ===")
    print(f"Total articles tested: {results['total']}")
    print(f"Articles successfully classified: {
          results['classified']} ({success_rate:.2f}%)")
    print(f"Articles not classified: {
          len(results['failed'])} ({100-success_rate:.2f}%)")
    print(f"Total time: {total_time:.2f} seconds")
    print(f"Average time per article: {
          total_time/results['total']:.2f} seconds")

    # Top categories
    print("\n--- Top Categories ---")
    for category, count in results["categories"].most_common(10):
        percentage = (count / results["classified"]) * \
            100 if results["classified"] > 0 else 0
        print(f"{category}: {count} articles ({percentage:.2f}%)")

    # Distribution by depth
    print("\n--- Depth Distribution ---")
    for depth in sorted(results["depths"].keys()):
        count = results["depths"][depth]
        percentage = (count / results["classified"]) * \
            100 if results["classified"] > 0 else 0
        print(f"Depth {depth}: {count} articles ({percentage:.2f}%)")

    # Category coverage analysis
    covered_categories = set(results["categories"].keys())
    uncovered_categories = set(
        polish_wikipedia_categories) - covered_categories

    print(f"\nCategories with at least one article: {len(covered_categories)}/{len(
        polish_wikipedia_categories)} ({len(covered_categories)/len(polish_wikipedia_categories)*100:.2f}%)")

    if uncovered_categories:
        print("\n--- Categories with No Articles ---")
        print(", ".join(sorted(uncovered_categories)))

    # Save failed articles to file
    if results["failed"]:
        with open("unclassified_articles.txt", "w") as f:
            f.write("\n".join(results["failed"]))
        print(f"\nList of unclassified articles saved to 'unclassified_articles.txt'")


if __name__ == "__main__":
    run_test()
