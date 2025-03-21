import csv
import sqlite3
import argparse
from collections import Counter

from typing import Tuple, Optional, Dict, List

from utils.category_classification import classify_article
from models.pl_wiki_categories import category_to_domain
from utils.generate_case_variations import generate_case_combinations

db_path = "./db_data/plwiki.sqlite"
csv_path = "./output_data/all_paths.csv"

conn = None
try:
    conn = sqlite3.connect(db_path)
except sqlite3.Error as e:
    print(f"Detailed SQLite error: {e}")


def load_csv():
    paths = []

    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            for row in reader:
                if row:
                    paths.append(row)

        print("Loaded in the paths from the CSV file")
        return paths

    except Exception as e:
        print(f"Error loading CSV file: {e}")
        return []


def find_article(article: str) -> Tuple[bool, Optional[str]]:
    """Find an article with proper case in database."""
    if not conn:
        return False, None

    cursor = conn.cursor()
    article_query = "SELECT page_id, page_title FROM page WHERE page_title = ? AND page_namespace = 0"

    case_combinations = generate_case_combinations(article)

    for title_var in case_combinations:
        result = cursor.execute(article_query, (title_var,)).fetchone()
        if result:
            return True, result[1]

    # # using a flexible approach with LIKE in sqlite3 when still not found
    # words = article.replace(' ', '_').split('_')
    # key_words = [wrd for wrd in words if len(wrd) > 3]
    #
    # if key_words:
    #     search_words = key_words[:3]
    #     like_conditions = [
    #         "lower(page_title) like ?" for _ in search_words]
    #     like_params = [f"%{word.lower()}%" for word in search_words]
    #
    #     flexible_query = f"""
    #         select page_id, page_title from page
    #         where {' and '.join(like_conditions)}
    #         and page_namespace = 0
    #         limit 5
    #     """
    #
    #     print('Using LIKE ..........')
    #     results = cursor.execute(flexible_query, like_params).fetchall()
    #
    #     for result in results:
    #         db_title = result[1].lower()
    #         search_title = article.lower().replace(' ', '_')
    #
    #         # compare word sets
    #         db_words = set(db_title.split('_'))
    #         search_words_set = set(search_title.split('_'))
    #
    #         common_words = db_words.intersection(search_words_set)
    #         if len(common_words) >= len(search_words_set) / 2:
    #             return True, result[1]

    return False, None


def classify_paths(paths):
    result = []
    for path_idx, path in enumerate(paths):
        print()
        print(f"{path_idx} / {len(paths)} paths have been classified")
        path_dict = {}
        for article in path:
            res = find_article(article)
            actual_article = res[1]
            if not res[0]:
                print(f'Could not find the article: {article}')
                continue

            path_dict[actual_article] = classify_article(conn,
                actual_article, category_to_domain)[1]
            print(f"{article} -> {path_dict[actual_article]}")
        result.append(path_dict)

    print(f"{len(result)} out of {len(paths)} have been classified")
    return result


class WikiAnalyser():
    def __init__(self) -> None:
        self.csv_path = "./output_data/all_paths.csv"

        self.all_category_pairs = []
        self.all_domain_pairs = []
        self.all_domain_pairs_with_position = []
        self.transition_percentages_by_position = {}
        self.chain_stats = {}
        self.average_first_transitions = None

    def analyze_domain_transitions(self, paths: List[Dict[str, str]]):
        """
        Analyze domain transitions from paths where each path is a dictionary
        with article names as keys and their categories as values.

        Args:
            paths: List of dictionaries, each representing a path
                   where keys are article names and values are categories
        """
        all_domain_pairs = []
        all_domain_pairs_with_position = []
        first_transitions_list = []
        transitions_by_position = {}
        transition_found = False

        for _, path in enumerate(paths):
            transition_found = False
            # conversion to separete ordered lists of articles and categories
            articles = list(path.keys())
            categories = [path[article] for article in articles]
            domains = [category_to_domain[category] for category in categories]

            for i in range(len(articles) - 1):
                prev_domain = domains[i]
                curr_domain = domains[i + 1]

                # skip if either of the domains are None
                if prev_domain is None or curr_domain is None:
                    continue

                # skip if there's no transition
                if prev_domain == curr_domain:
                    continue

                all_domain_pairs.append((prev_domain, curr_domain))

                all_domain_pairs_with_position.append(
                    (prev_domain, curr_domain, i))

                # handle transitions by degree
                if i not in transitions_by_position:
                    transitions_by_position[i] = 0
                transitions_by_position[i] += 1

                # handle first transition of the path
                if not transition_found:
                    first_transitions_list.append(i)
                transition_found = True

        # transitions data
        self.all_domain_pairs = all_domain_pairs
        self.all_domain_pairs_with_position = all_domain_pairs_with_position
        self.average_first_transitions = sum(
            first_transitions_list) / len(first_transitions_list) if first_transitions_list else 0

        # transitions by degree
        total_transitions = sum(transitions_by_position.values())
        if total_transitions == 0:
            return {}

        percentages_by_position = {}
        for position, count in transitions_by_position.items():
            percentages_by_position[position] = (
                count / total_transitions) * 100

        self.transition_percentages_by_position = percentages_by_position

    def analyze_same_domain_chains(self, paths):
        chain_stats = {
            "chains_by_position": {},  # starting position -> count
            "position_percentages": {},  # starting position -> percentage
            "chains_by_position_and_length": {},  # (position, length) -> count
            # (position, length) -> percentage
            "position_length_percentages": {},
            "total_chains": 0,
            "avg_chain_length": 0,
            "longest_chain": 0,
            "start_position_mode": None
        }

        all_chains = []

        for path in paths:
            articles = list(path.keys())
            categories = [path[article] for article in articles]
            domains = [category_to_domain[category] for category in categories]

            current_chain_start = None
            current_chain_domain = None
            current_chain_length = 0

            for i, domain in enumerate(domains):
                # valid domain and either starting a chain or continuing
                if domain and (current_chain_domain is None or domain == current_chain_domain):
                    if current_chain_start is None:
                        current_chain_start = i
                        current_chain_domain = domain
                    current_chain_length += 1
                else:
                    # recording the chain when it's got length 2 or more
                    if current_chain_length >= 2:
                        all_chains.append(
                            (current_chain_start, current_chain_length, current_chain_domain))
                    # reset
                    if domain:
                        current_chain_start = i  # start again at current position
                        current_chain_domain = domain
                        current_chain_length = 1  # starting length of 1
                    else:  # chain is inactive
                        current_chain_start = None
                        current_chain_domain = domain
                        current_chain_length = 0

            if current_chain_length >= 2:
                all_chains.append(
                    (current_chain_start, current_chain_length, current_chain_domain))

        # populate the results dictionary
        if all_chains:
            # simple data
            chain_stats["total_chains"] = len(all_chains)

            chain_stats["avg_chain_length"] = sum(
                length for _, length, _ in all_chains) / len(all_chains) if all_chains else 0

            chain_stats["longest_chain"] = max(
                length for _, length, _ in all_chains)

            # by position
            for start, length, _ in all_chains:
                chain_stats["chains_by_position"][start] = chain_stats["chains_by_position"].get(
                    start, 0) + 1

                # Track combinations of position and length
                position_length_key = (start, length)
                chain_stats["chains_by_position_and_length"][position_length_key] = chain_stats["chains_by_position_and_length"].get(
                    position_length_key, 0) + 1

            # percentages
            total = chain_stats["total_chains"]
            for position, count in chain_stats["chains_by_position"].items():
                chain_stats["position_percentages"][position] = (
                    count / total) * 100

            for (position, length), count in chain_stats["chains_by_position_and_length"].items():
                chain_stats["position_length_percentages"][(
                    position, length)] = (count / total) * 100

            if chain_stats["chains_by_position"]:
                chain_stats["start_position_mode"] = max(
                    chain_stats["chains_by_position"],
                    key=chain_stats["chains_by_position"].get
                )

        self.chain_stats = chain_stats

    def display_domain_transition_results(self):
        print("\n" + "-"*40)
        print("DOMAIN TRANSITIONS ANALYSIS")
        print("-"*40)

        if self.all_domain_pairs:
            print(f"Total domain transitions: {
                  len(self.all_domain_pairs)}")
            print(f"Average position of first transition: {
                  self.average_first_transitions:.2f}")

            print("\nTransition percentage by position:")
            positions = sorted(
                self.transition_percentages_by_position.keys())
            for pos in positions:
                percentage = self.transition_percentages_by_position[pos]
                print(f"  Degree {pos}: {percentage:.2f}%")

            transition_counter = Counter(self.all_domain_pairs)
            print("\nMost common domain transitions:")
            for (from_domain, to_domain), count in transition_counter.most_common(5):
                percentage = (count / len(self.all_domain_pairs)) * 100
                print(f"  {from_domain} -> {to_domain}: {
                      count} times ({percentage:.2f}%)")
        else:
            print("No domain transitions found in the data.")

    def display_same_domain_chains_results(self):
        print("\n" + "-"*40)
        print("SAME-DOMAIN CHAIN ANALYSIS")
        print("-"*40)

        if self.chain_stats and self.chain_stats.get("total_chains", 0) > 0:
            print(f"Total chains found: {
                  self.chain_stats['total_chains']}")
            print(f"Average chain length: {
                  self.chain_stats['avg_chain_length']:.2f} articles")
            print(f"Longest chain: {
                  self.chain_stats['longest_chain']} articles")

            if self.chain_stats.get("start_position_mode") is not None:
                print(f"Most common starting position: {
                      self.chain_stats['start_position_mode']}")

# display chain starting position distribution
            print("\nChain starting position distribution:")
            for position in sorted(self.chain_stats["chains_by_position"].keys()):
                count = self.chain_stats["chains_by_position"][position]
                percentage = self.chain_stats["position_percentages"][position]
                print(f"  Degree {position}: {
                      count} chains ({percentage:.2f}%)")

# show top combinations of position and length
            print("\nTop position-length combinations:")
            sorted_combinations = sorted(
                self.chain_stats["chains_by_position_and_length"].items(),
                key=lambda x: x[1],
                reverse=True
            )

# show top 5
            for (position, length), count in sorted_combinations[:5]:
                percentage = self.chain_stats["position_length_percentages"][(
                    position, length)]
                print(f"  Degree {position}, length {length}: {
                      count} chains ({percentage:.2f}%)")
        else:
            print("No same-domain chains found in the data.")

    def display_analysis_results(self):
        """
        Display analysis results in a user-friendly way.

        """

        print("\n" + "="*80)
        print(" "*30 + "WIKI ANALYSIS RESULTS")
        print("="*80 + "\n")

        self.display_domain_transition_results()
        self.display_same_domain_chains_results()
        print("\n" + "="*80)


def main(use_sample: bool):

    sample_paths = [
        ["Piłka_nożna", "Sport", "Rekreacja"],
        ["Uniwersytet_Jagielloński", "Uczelnie_w_Polsce", "Edukacja"],
    ]
    analyser = WikiAnalyser()
    paths = load_csv()
    mapped_paths = classify_paths(paths if not use_sample else sample_paths)
    analyser.analyze_domain_transitions(mapped_paths)
    analyser.analyze_same_domain_chains(mapped_paths)
    analyser.display_analysis_results()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Analyze domain transitions and chain creation in Wikipedia article paths")
    parser.add_argument('--sample', action='store_true',
                        help='use the sample instead of real data')
    args = parser.parse_args()
    main(args.sample)
