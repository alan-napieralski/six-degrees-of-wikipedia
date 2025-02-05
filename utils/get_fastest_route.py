# Get the absolute path of folderA and add it to sys.path
import wikipedia

from models.graph import Graph
from models.queue import Queue

graph = Graph()


def get_links(parent):
    try:
        return wikipedia.WikipediaPage(parent).links
    except wikipedia.exceptions.PageError:
        return None
    except wikipedia.exceptions.DisambiguationError as e:
        print(f"Disambiguation page: {
              parent}. Picking first option: {e.options[0]}")
        return e.options  # Use first option


def get_fastest_route(start_article, end_article, degree):
    graph.add_node(start_article)

    queue = Queue()
    visited = set()

    queue.enqueue(start_article)

    while (queue.size() > 0):
        current_node = queue.dequeue()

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

            if link == end_article:
                print('Success! Route found.')
                queue.print_queue_as_route()
                return queue

            queue.enqueue(link)

        print("no route found")
        return None


result = get_fastest_route("An American in Paris", "Charles Hambitzer", 4)
