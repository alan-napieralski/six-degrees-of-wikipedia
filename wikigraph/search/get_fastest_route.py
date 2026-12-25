from typing import Union, List, Dict

import signal
import sys
import wikipedia
import time

from wikigraph.models.graph import Graph
from wikigraph.models.queue import Queue
from wikigraph.search.generate_case_variations import generate_case_combinations

from pymongo import MongoClient
import pymongo.errors

REQUEST_TIMEOUT = 1  # seconds
LANG = 'pl'

g = Graph()

wikipedia.set_lang(LANG)

# the limit of the api is said to be 200 requests per minute
times = []


last_iteration_error = False
timeout_errors = 0

try:
    client = MongoClient(
        "mongodb://localhost:27017/",
        serverSelectionTimeoutMS=5000,
        maxPoolSize=10,
        document_class=dict,
        tz_aware=False,
        connect=False  # connect on first operation instead of at client creation
    )
    client.server_info()
    db = client[f"{LANG}wiki"]
    collection = db["pages"]
except Exception as e:
    print(f"Failed to connect to MongoDB: {e}")
    sys.exit(1)


def valid_article(title: str) -> Union[str, None]:
    article = None
    try:
        article = wikipedia.page(title)
        print(f"The article named: {title} exists in our record")

    except wikipedia.exceptions.DisambiguationError as e:
        print(f"Disambiguation page: {
              title}. Picking first option: {e.options[0]}")
        article = e.options[0]
    except Exception:
        print(f"The article {title} does not exist in our record!")
        return None

    if article is None:
        return None

    return article.title


def get_api_links(parent: str) -> Union[list, None]:
    links = []
    try:
        links = wikipedia.WikipediaPage(parent).links
    except wikipedia.exceptions.PageError:
        links = None
    except wikipedia.exceptions.DisambiguationError as e:
        print(f"Disambiguation page: {
              parent}. Picking first option: {e.options[0]}")
        links = e.options

    return links


def get_links(title: str) -> Union[list, None]:
    global last_iteration_error
    global timeout_errors

    try:
        start_time = time.time()
        article = collection.find_one({"_id": title})
        end_time = time.time() - start_time

        if not article:
            for el in generate_case_combinations(title):
                article = collection.find_one({"_id": el})
                if article is not None:
                    break

        start_time = time.time()

        links = None
        if article:
            links = extract_links_from_article(article)

        end_time = time.time() - start_time
        efficiency_test(end_time * 1000)  # convert to ms

        last_iteration_error = False
        timeout_errors = 0

    except pymongo.errors.OperationFailure as e:
        print(f"Database operation failed: {e}")
        return None
    except Exception as e:
        print(f"Unexpected error in get_links: {type(e).__name__}: {e}")
        if last_iteration_error:
            timeout_errors += 1
            print(f"Timeout errors: {timeout_errors}")
        last_iteration_error = True

        if timeout_errors >= 5:
            print('Error: get_links function failed to run')
            return []

        return None

    return links


def efficiency_test(tm):
    times.append(tm)


def average(nums):
    if (len(nums) == 0):
        return 0
    return sum(nums) / len(nums)


def capitalise_list(arr):
    result = []
    for text in arr:
        capitalized_words = [word.capitalize() for word in text.split()]
        result.append(' '.join(capitalized_words))
    return result


def add_path_to_graph(path: list):
    for index in range(len(path)):
        if index >= len(path) - 1:
            break

        g.add_node(path[index])
        g.add_node(path[index + 1])
        g.add_edge(path[index], path[index + 1])


def extract_links_from_article(article: Dict) -> List[str]:
    # faster lookup and avoiding duplicates with a list
    links = set()

    for section in article.get("sections", []):
        for paragraph in section.get("paragraphs", []):
            for sentence in paragraph.get("sentences", []):
                for link in sentence.get("links", []):
                    page = link.get("page")
                    if (link.get("type") == "internal" and page and ":" not in page):
                        links.add(page)

    return capitalise_list(list(links))


def timeout_handler(signum, frame):
    print(f"\nFORCE TIMEOUT: time limit has been reached. Terminating search.")
    if times:
        print(f'Average time for the links retrieval per page: {
              average(times)} ms')
    else:
        print('No links retrieved yet')
    sys.exit(1)


def cancel_alarm(max_minutes):
    if max_minutes != float('inf'):
        signal.signal(signal.SIGALRM, timeout_handler)
        signal.alarm(int(max_minutes * 60))


def get_fastest_route(start_article: str, end_article: str, degree: int, max_minutes: float = float('inf')) -> list:

    # validate the articles
    corrected_start_article = valid_article(start_article)
    corrected_end_article = valid_article(end_article)

    if corrected_start_article is None or corrected_end_article is None:
        print("The starting or ending article does not exist in the database")
        cancel_alarm(max_minutes)
        return []

    start_article = corrected_start_article
    end_article = corrected_end_article

    start_time = time.time()
    last_status_time = start_time  # initial start
    status_interval = 10  # print every x seconds

    print('')
    print(f"Starting search with {max_minutes} minute limit")
    print('')

    q = Queue()
    visited = set()
    depth = 1
    pages_traversed = 0
    count = 0

    q.enqueue((start_article, [start_article]))
    ignored_pages = []

    try:
        while (q.size() > 0 and depth <= degree):
            current_time = time.time()
            elapsed = current_time - start_time
            if current_time - last_status_time > status_interval:
                print(f"Status: {
                      elapsed/60:.1f} minutes elapsed, {q.size()} items in queue, depth {depth}")
                last_status_time = current_time

            print('')
            print(f"Exploring at degree: {depth}")
            print('')

            level_size = q.size()
            items_at_level = 0

            while items_at_level < level_size:
                current_node, path = q.dequeue()

                if current_node in visited:
                    items_at_level += 1
                    continue

                visited.add(current_node)

                links = get_links(current_node)
                if links is None:
                    ignored_pages.append(current_node)
                    items_at_level += 1
                    continue

                page_traverse_hop_range = len(links)
                article_count_range = 50000
                if (article_count_range - page_traverse_hop_range) <= pages_traversed % article_count_range <= (article_count_range + page_traverse_hop_range):
                    print(f"{count}: + {article_count_range} articles")
                    count += 1

                for link in links:
                    if link in visited:
                        continue

                    new_path = path + [link]

                    if link == end_article:
                        print(f"NEW PATH: {new_path}")
                        print('')
                        print('Success! Route found.', " --> ".join(new_path))
                        print('')
                        print(f'Number of ignored articles: {
                              len(ignored_pages)}')
                        print(f'Number of traversed pages {pages_traversed}')
                        print(f'Average time for the links retrieval per page: {
                              average(times)} ms')
                        print(f'Total search time: {
                              (time.time() - start_time) / 60:.2f} minutes')

                        cancel_alarm(max_minutes)
                        return new_path

                    if link is not None:
                        q.enqueue((link, new_path))
                        pages_traversed += 1

                items_at_level += 1

                elapsed = time.time() - start_time
                if elapsed / 60 > max_minutes:
                    print(f"\nTime limit of {
                          max_minutes} minutes exceeded. Stopping search.")
                    print(f'Number of ignored articles: {len(ignored_pages)}')
                    print(f'Number of traversed pages {pages_traversed}')
                    print(f'Average time for the links retrieval per page: {
                          average(times)} ms')

                    cancel_alarm(max_minutes)
                    return []

            depth += 1

        print("No route found within the specified degree")
        print(f'Number of ignored articles: {len(ignored_pages)}')
        print(f'Number of traversed pages {pages_traversed}')
        print(f'Average time for the links retrieval per page: {
              average(times)} ms')

        cancel_alarm(max_minutes)
        return []

    except Exception as e:
        print(f"Search terminated due to error: {type(e).__name__}: {e}")
        print(f'Number of ignored articles: {len(ignored_pages)}')
        print(f'Number of traversed pages {pages_traversed}')
        if times:
            print(f'Average time for the links retrieval per page: {
                  average(times)} ms')

        cancel_alarm(max_minutes)
        return []
    finally:
        # ensure the alarm is always being canceled
        cancel_alarm(max_minutes)
