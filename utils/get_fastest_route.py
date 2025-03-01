from typing import Union

from itertools import product
import wikipedia
import time

from models.graph import Graph
from models.queue import Queue

from pymongo import MongoClient


g = Graph()

wikipedia.set_lang('en')
# the limit of the api is said to be 200 requests per minute

client = MongoClient("mongodb://localhost:27017/")
db = client["enwiki"]
collection = db["pages"]

times = []


def generate_case_combinations(input_string):
    def capitalize_combinations(word):
        # Generate combinations of lowercase and uppercase for the first letter of a word
        return [word[0].lower() + word[1:], word[0].upper() + word[1:]] if word else []

    def process_word(word):
        # For hyphen-separated words, generate combinations for each part
        if '-' in word:
            parts = word.split('-')
            part_combinations = [
                capitalize_combinations(part) for part in parts]
            return ['-'.join(comb) for comb in product(*part_combinations)]
        else:
            return capitalize_combinations(word)

    # Split the input string into words (by space)
    words = input_string.split()
    word_combinations = [process_word(word) for word in words]

    # Generate all combinations of the words
    result = [' '.join(comb) for comb in product(*word_combinations)]

    return result


def correct_article(title: str) -> Union[str, None]:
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


def old_get_links(parent: str) -> Union[list, None]:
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


def get_afrikaans_links(title: str) -> Union[list, None]:
    start_time = time.time()
    article = collection.find_one({"_id": title})

    end_time = time.time() - start_time
    # print(end_time * 1000)
    # first fail in finding the page
    if not article:
        for item in generate_case_combinations(title):
            article = collection.find_one({"_id": item})
            if article is not None:
                return article

        return None

    start_time = time.time()
    links = [
        link.get("page")
        for section in article.get("sections", [])
        for paragraph in section.get("paragraphs", [])
        for sentence in paragraph.get("sentences", [])
        for link in sentence.get("links", [])
        if link.get("type") == "internal"
    ]

    end_time = time.time() - start_time
    efficiency_test(end_time * 1000)  # convert to ms
    return capitalise_list(links)


def efficiency_test(tm):
    times.append(tm)


def average(nums):
    if (len(nums) == 0):
        return 0
    return sum(nums) / len(nums)


def capitalise_list(arr):
    space_split_word_arr = map(lambda text: ' '.join(
        [word.capitalize() for word in text.split()]), arr)
    return list(map(lambda text: '-'.join([word.capitalize() for word in text.split('-')]), space_split_word_arr))


def add_path_to_graph(path: list):
    for index in range(len(path)):
        if index >= len(path) - 1:
            break

        g.add_node(path[index])
        g.add_node(path[index + 1])
        g.add_edge(path[index], path[index + 1])


def get_fastest_route(start_article: str, end_article: str, degree: int) -> list:
    corrected_start_article = correct_article(start_article)
    corrected_end_article = correct_article(end_article)

    if corrected_start_article is None or corrected_end_article is None:
        print("The starting or ending article does not exist in the database")
        return []

    start_article = corrected_start_article
    end_article = corrected_end_article

    print('')

    q = Queue()
    visited = set()
    depth = 1
    pages_traversed = 0  # data analysis
    count = 0

    q.enqueue((start_article, [start_article]))

    ignored_pages = []

    while (q.size() > 0 and depth <= degree):
        print('')
        print(f"Exploring at degree: {depth}")
        print('')
        level_size = q.size()
        for _ in range(level_size):
            current_node, path = q.dequeue()

            if current_node in visited:
                continue

            visited.add(current_node)

            links = get_afrikaans_links(current_node)
            if links is None:
                # print(f"Error: Page '{current_node}' not found.")
                ignored_pages.append(current_node)
                continue

            page_traverse_hop_range = len(links)
            if (100000 - page_traverse_hop_range) <= pages_traversed % 100000 <= (100000 + page_traverse_hop_range):
                print(f"{count}: + 100,000 articles")
                count += 1

            for link in links:
                if link in visited:
                    continue

                new_path = path + [link]

                if link == end_article:
                    print('')
                    print('Success! Route found.', " --> ".join(new_path))
                    print('')
                    print(f'Number of ignored articles: {len(ignored_pages)}')
                    print(f'Number of traversed pages {pages_traversed}')
                    print(f'Average time for the links retrieval per page: {
                          average(times)} ms')

                    return new_path

                if link is not None:
                    q.enqueue((link, new_path))
                visited.add(current_node)

                pages_traversed += 1

        depth += 1

    print("No route found within the specified degree")
    print(f'Number of ignored articles: {len(ignored_pages)}')
    print(f'Number of traversed pages {pages_traversed}')
    print(f'Average time for the links retrieval per page: {
          average(times)} ms')

    return []
