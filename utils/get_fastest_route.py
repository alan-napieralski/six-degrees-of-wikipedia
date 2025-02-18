from typing import Union

import wikipedia
import re
import time
import subprocess
import json

from models.graph import Graph
from models.queue import Queue

from pymongo import MongoClient

from utils.matrix_manipulation import graph_to_adjacency_matrix, serialise_graph


g = Graph()

wikipedia.set_lang('af')
# the limit of the api is said to be 200 requests per minute

client = MongoClient("mongodb://localhost:27017/")
db = client["afwiki"]
collection = db["pages"]

times = []


def does_article_exist(title: str) -> bool:
    article = None
    try:
        article = wikipedia.page(title)
        print(f"The article named: {title} exists in our record")

    except wikipedia.exceptions.DisambiguationError as e:
        print(f"Disambiguation page: {
              title}. Picking first option: {e.options[0]}")
        article = e.options

    except Exception:
        print(f"The article {title} does not exist in our record!")
        return False

    if article is None:
        return False

    return True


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


def get_links(parent: str) -> Union[list, None]:
    result = subprocess.run(
        ["node", "wikilinks.js", parent],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        print("Error:", result.stderr)
        return []

    links = []
    try:
        links = json.loads(result.stdout)
    except json.JSONDecodeError:
        print("Failed to parse JSON:", result.stdout)
        return []

    return links


def get_afrikaans_links(title: str) -> Union[list, None]:
    start_time = time.time()
    try:
        article = collection.find_one(
            {"title": re.compile(f"^{title}$", re.IGNORECASE)})
    except re.PatternError:
        article = collection.find_one({"title": title})
    links = []

    # first fail in finding the page
    if not article:
        # print('Warning: Trying to get the alternative links from the API')
        # links = old_get_links(title)
        # print('Success!')
        return None

    for section in article.get("sections", []):
        for paragraph in section.get("paragraphs", []):
            for sentence in paragraph.get("sentences", []):
                for link in sentence.get("links", []):
                    if link.get("type") == "internal":
                        links.append(link.get("page"))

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
    if not does_article_exist(start_article) or not does_article_exist(end_article):
        print('Error: Some of the provided articles do not exist')
        return []

    print('')

    q = Queue()
    visited = set()
    depth = 1
    pages_traversed = 0  # data analysis

    q.enqueue((start_article, [start_article]))

    ignored_pages = []

    while (q.size() > 0 and depth <= degree):
        print(f"Exploring at degree: {depth}")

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
