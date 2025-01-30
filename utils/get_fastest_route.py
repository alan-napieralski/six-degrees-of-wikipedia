# Get the absolute path of folderA and add it to sys.path
import time
import os
import sys
import wikipedia

sys.path.append(os.path.expanduser("~/Developer/TYP/models"))

import graph

G = graph.Graph()


def get_fastest_route(start_article, end_article):
    G.add_node(start_article)

    route = [start_article]
    current = start_article
    found = False
    visited = set()

    while not found:
        links = []
        try:
            links = wikipedia.WikipediaPage(current).links
        except wikipedia.exceptions.PageError:
            print(f"Page '{current}' not found.")
            return
        except wikipedia.exceptions.DisambiguationError as e:
            print(f"Disambiguation page: {
                  current}. Picking first option: {e.options[0]}")
            links = e.options  # Use first option

        for link in links:
            print(f"Current link: {link}")
            if link in visited:
                continue

            if link == end_article:
                print('Success! Route found.')
                route.append(link)
                return route  # Exit when found

            G.add_node(link)
            G.add_edge(current, link)
            visited.add(link)

        if not links:
            print("No further links found, stopping search.")
            return

        current = links[0]  # Move to the first found link
        route.append(current)
        time.sleep(0.5)  # Prevent excessive Wikipedia requests

    return route


result = get_fastest_route("An American in Paris", "George Gershwin")
print("Route:", result)
