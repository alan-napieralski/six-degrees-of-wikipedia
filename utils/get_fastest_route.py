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


def add_route_to_graph(q):
    for idx in range(q.size() - 1):
        node = q.index(idx)
        print("Is supposed to be a node" + node)
        edge = q.index(idx + 1)
        print("Is supposed to be an edge" + edge)

        g.add_node(node)
        g.add_edge(node, edge)


def get_fastest_route(start_article, end_article, degree):
    q = Queue()
    visited = set()
    depth = 0

    g.add_node(start_article)
    q.enqueue(start_article)

    while (q.size() > 0 and depth <= degree):
        level_size = q.size()

        for _ in range(level_size):

            current_node = q.dequeue()
            print(f"Exploring: {current_node} at degree: {depth}")

            links = get_links(current_node)
            if links is None:
                print(f"Error: Page '{current_node}' not found.")
                return

            if current_node in visited:
                continue

            for link in links:
                if link in visited:
                    continue

                if link == end_article:
                    print('Success! Route found.')
                    q.print_queue_as_route()
                    add_route_to_graph(q)
                    return q

                q.enqueue(link)
                visited.add(current_node)

        depth += 1

    print("No route found within the specified degree")
    return None


result = get_fastest_route("An American in Paris", "Music Genre", 4)
