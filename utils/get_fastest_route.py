import wikipedia
import time
import subprocess
import json

from models.graph import Graph
from models.queue import Queue


g = Graph()

# the limit of the api is said to be 200 requests per minute


def old_get_links(parent):
    links = []
    try:
        links = wikipedia.WikipediaPage(parent).links
    except wikipedia.exceptions.PageError:
        links = None
    except wikipedia.exceptions.DisambiguationError as e:
        print(f"Disambiguation page: {
              parent}. Picking first option: {e.options[0]}")
        links = e.options  # Use first option

    return links


def get_links(parent):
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


def add_path_to_graph(path):
    for index in range(len(path)):
        if index >= len(path) - 1:
            break

        g.add_node(path[index])
        g.add_node(path[index + 1])
        g.add_edge(path[index], path[index + 1])

    matrix = g.graph_to_adjacency_matrix()
    g.print_matrix(matrix)


def get_fastest_route(start_article, end_article, degree):
    q = Queue()
    visited = set()
    depth = 0

    q.enqueue((start_article, [start_article]))

    while (q.size() > 0 and depth <= degree):
        level_size = q.size()

        for _ in range(level_size):
            current_node, path = q.dequeue()

            print(f"Exploring: {current_node} at degree: {depth}")

            if current_node in visited:
                continue

            visited.add(current_node)

            links = get_links(current_node)
            if links is None:
                print(f"Error: Page '{current_node}' not found.")
                return

            for link in links:
                if link in visited:
                    continue

                new_path = path + [link]

                if link == end_article:
                    print('Success! Route found.', " --> ".join(new_path))
                    add_path_to_graph(new_path)
                    return new_path

                if link is not None:
                    q.enqueue((link, new_path))
                visited.add(current_node)

        depth += 1

    print("No route found within the specified degree")
    return None


result = get_fastest_route("An American in Paris", "Joseph Brody", 4)
