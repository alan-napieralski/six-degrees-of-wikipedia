import wikipedia

from models.graph import Graph
from models.queue import Queue


g = Graph()


def get_links(parent):
    try:
        return wikipedia.WikipediaPage(parent).links
    except wikipedia.exceptions.PageError:
        return None
    except wikipedia.exceptions.DisambiguationError as e:
        print(f"Disambiguation page: {
              parent}. Picking first option: {e.options[0]}")
        return e.options  # Use first option


def add_route_to_graph(path):
    for index in range(len(path)):
        if index >= len(path) - 1:
            break

        g.add_node(path[index])
        g.add_node(path[index + 1])
        g.add_edge(path[index], path[index + 1])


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
                    add_route_to_graph(new_path)
                    return new_path

                q.enqueue((link, new_path))
                visited.add(current_node)

        depth += 1

    print("No route found within the specified degree")
    return None


result = get_fastest_route("An American in Paris", "'S Wonderful!", 4)
