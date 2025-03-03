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
    # Memoization dictionary to avoid recalculating combinations
    if not hasattr(generate_case_combinations, 'memo'):
        generate_case_combinations.memo = {}

    if input_string in generate_case_combinations.memo:
        return generate_case_combinations.memo[input_string]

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

    # Cache the result
    generate_case_combinations.memo[input_string] = result
    return result


def correct_article(title: str) -> Union[str, None]:
    # Cache for article correctness to avoid repeated API calls
    if not hasattr(correct_article, 'cache'):
        correct_article.cache = {}

    if title in correct_article.cache:
        return correct_article.cache[title]

    article = None
    try:
        article = wikipedia.page(title)
        print(f"The article named: {title} exists in our record")
        result = article.title

    except wikipedia.exceptions.DisambiguationError as e:
        print(f"Disambiguation page: {
              title}. Picking first option: {e.options[0]}")
        result = e.options[0]
    except Exception:
        print(f"The article {title} does not exist in our record!")
        result = None

    # Cache the result
    correct_article.cache[title] = result
    return result


def get_links(title: str) -> Union[list, None]:
    # Cache to avoid repeated database lookups
    if not hasattr(get_links, 'cache'):
        get_links.cache = {}

    if title in get_links.cache:
        return get_links.cache[title]

    start_time = time.time()
    article = collection.find_one({"_id": title})

    end_time = time.time() - start_time
    # print(end_time * 1000)

    # first fail in finding the page
    if not article:
        for item in generate_case_combinations(title):
            article = collection.find_one({"_id": item})
            if article is not None:
                break

        if not article:
            get_links.cache[title] = None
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

    result = capitalise_list(links)
    get_links.cache[title] = result
    return result


def efficiency_test(tm):
    times.append(tm)


def average(nums):
    if (len(nums) == 0):
        return 0
    return sum(nums) / len(nums)


def capitalise_list(arr):
    # Memoize results to avoid redundant processing
    if not hasattr(capitalise_list, 'cache'):
        capitalise_list.cache = {}

    result = []
    for text in arr:
        if text in capitalise_list.cache:
            result.append(capitalise_list.cache[text])
            continue

        # Original process: split by space, capitalize, join, split by hyphen, capitalize, join
        space_split = ' '.join([word.capitalize() for word in text.split()])
        final = '-'.join([word.capitalize()
                         for word in space_split.split('-')])

        capitalise_list.cache[text] = final
        result.append(final)

    return result


def add_path_to_graph(path: list):
    for index in range(len(path) - 1):  # Optimized range
        g.add_node(path[index])
        g.add_node(path[index + 1])
        g.add_edge(path[index], path[index + 1])


def validate_path(path):
    """Validates that each step in the path is a valid link on Wikipedia"""
    if len(path) < 2:
        return True

    for i in range(len(path) - 1):
        current = path[i]
        next_article = path[i+1]

        try:
            # Check if current article links to next article
            links = get_links(current)
            if links is None or next_article not in links:
                print(f"ERROR: {current} does not link to {next_article}")
                return False
        except Exception as e:
            print(f"Error validating {current}: {e}")
            return False

    return True


def prioritize_links(links, target):
    """Prioritize links that are more likely to lead to the target."""
    if not links:
        return []

    # Simple heuristic: prioritize links containing words from the target
    target_words = set(target.lower().replace(
        '-', ' ').replace('_', ' ').split())

    def score_link(link):
        link_lower = link.lower().replace('-', ' ').replace('_', ' ')
        # Count how many target words appear in the link
        word_matches = sum(1 for word in target_words if word in link_lower)
        # Prioritize shorter titles (often more general articles)
        length_score = 1.0 / (len(link_lower.split()) + 1)
        return (word_matches, length_score)

    # Sort links by score, highest first
    return sorted(links, key=score_link, reverse=True)


def get_fastest_route(start_article: str, end_article: str, degree: int) -> list:
    """
    Find the shortest path between two Wikipedia articles using breadth-first search.
    Optimized for performance with both high and low degree searches.
    """
    # Initialize result cache if not already present
    if not hasattr(get_fastest_route, 'result_cache'):
        get_fastest_route.result_cache = {}

    # Check cache for this specific query
    cache_key = f"{start_article}|{end_article}|{degree}"
    if cache_key in get_fastest_route.result_cache:
        print("Result found in cache!")
        return get_fastest_route.result_cache[cache_key]

    corrected_start_article = correct_article(start_article)
    corrected_end_article = correct_article(end_article)

    if corrected_start_article is None or corrected_end_article is None:
        print("The starting or ending article does not exist in the database")
        get_fastest_route.result_cache[cache_key] = []
        return []

    start_article = corrected_start_article
    end_article = corrected_end_article

    # Early check - if start and end are the same, return immediately
    if start_article == end_article:
        print(f"Start and end articles are the same: {start_article}")
        result = [start_article]
        get_fastest_route.result_cache[cache_key] = result
        return result

    print('')
    print(f"Finding fastest route from '{start_article}' to '{
          end_article}' within {degree} degrees")
    print('')

    # For high degrees, use bidirectional search
    use_bidirectional = degree >= 4

    if use_bidirectional:
        print("Using bidirectional search for deeper path finding")
        return bidirectional_search(start_article, end_article, degree)

    # Use standard BFS for lower degrees
    q = Queue()
    visited = set()
    depth = 1
    pages_traversed = 0  # data analysis
    count = 0

    q.enqueue((start_article, [start_article]))
    ignored_pages = []

    while q.size() > 0 and depth <= degree:
        print('')
        print(f"Exploring at degree: {depth}, queue size: {q.size()}")
        print('')
        level_size = q.size()

        # For larger breadth searches, limit the number of nodes to explore per level
        if level_size > 5000:
            print(
                f"Large level size ({level_size}), limiting to 5000 most promising nodes")
            # Extract all nodes from queue
            all_nodes = []
            for _ in range(level_size):
                all_nodes.append(q.dequeue())

            # Score and sort nodes by relevance to target
            def node_score(node_data):
                node, path = node_data
                # Check if node name contains words from target
                target_words = end_article.lower().split()
                node_words = node.lower().split()
                word_overlap = sum(1 for w in node_words if any(
                    tw in w for tw in target_words))
                return word_overlap

            all_nodes.sort(key=node_score, reverse=True)

            # Take top 5000 nodes
            top_nodes = all_nodes[:5000]
            for node in top_nodes:
                q.enqueue(node)

            # Update level size
            level_size = q.size()

        for _ in range(level_size):
            current_node, path = q.dequeue()

            if current_node in visited:
                continue

            visited.add(current_node)

            links = get_links(current_node)
            if links is None:
                ignored_pages.append(current_node)
                continue

            # For high degrees, limit links per node to avoid explosion
            if depth >= 3 and len(links) > 100:
                links = prioritize_links(links, end_article)[:100]

            # Direct check for end article
            if end_article in links:
                new_path = path + [end_article]
                print('')
                print('Success! Route found directly:', " --> ".join(new_path))
                print('')
                print(f'Number of ignored articles: {len(ignored_pages)}')
                print(f'Number of traversed pages: {pages_traversed}')
                print(f'Average time for the links retrieval per page: {
                      average(times)} ms')

                # Skip validation for known direct links to improve performance
                add_path_to_graph(new_path)
                get_fastest_route.result_cache[cache_key] = new_path
                return new_path

            # Prioritize links by potential relevance
            prioritized_links = prioritize_links(links, end_article)

            # Progress tracking
            page_traverse_hop_range = len(links)
            if (100000 - page_traverse_hop_range) <= pages_traversed % 100000 <= (100000 + page_traverse_hop_range):
                print(f"{count}: + 100,000 articles")
                count += 1

            for link in prioritized_links:
                if link in visited:
                    continue

                new_path = path + [link]

                if link == end_article:
                    print('')
                    print('Success! Route found:', " --> ".join(new_path))
                    print('')
                    print(f'Number of ignored articles: {len(ignored_pages)}')
                    print(f'Number of traversed pages {pages_traversed}')
                    print(f'Average time for the links retrieval per page: {
                          average(times)} ms')

                    add_path_to_graph(new_path)
                    get_fastest_route.result_cache[cache_key] = new_path
                    return new_path

                q.enqueue((link, new_path))
                pages_traversed += 1

        depth += 1

    print("No route found within the specified degree")
    print(f'Number of ignored articles: {len(ignored_pages)}')
    print(f'Number of traversed pages {pages_traversed}')
    print(f'Average time for the links retrieval per page: {
          average(times)} ms')

    # Cache the negative result
    get_fastest_route.result_cache[cache_key] = []
    return []


def bidirectional_search(start_article, end_article, max_degree):
    """
    Bidirectional search that explores from both the start and end points simultaneously.
    Much more efficient for deeper searches.
    """
    print(f"Starting bidirectional search from {
          start_article} to {end_article}")

    # Forward direction
    forward_queue = Queue()
    forward_queue.enqueue((start_article, [start_article]))
    forward_visited = {start_article: [start_article]}

    # Backward direction
    backward_queue = Queue()
    backward_queue.enqueue((end_article, [end_article]))
    backward_visited = {end_article: [end_article]}

    # Statistical tracking
    pages_traversed = 0
    ignored_pages = []

    forward_depth = 1
    backward_depth = 1

    # Keep track of the meeting point
    meeting_point = None

    # Limit how many nodes to process per level for efficiency
    max_nodes_per_level = 2000

    while (forward_queue.size() > 0 and backward_queue.size() > 0 and
           forward_depth + backward_depth <= max_degree + 1):

        # Process forward
        print(f"Forward depth: {forward_depth}, queue size: {
              forward_queue.size()}")
        meeting_point = process_bidirectional_level(
            forward_queue, forward_visited, backward_visited,
            forward_depth, "forward", max_nodes_per_level
        )

        if meeting_point:
            # Found a path! Combine the paths
            forward_path = forward_visited[meeting_point[0]]
            backward_path = list(reversed(backward_visited[meeting_point[1]]))
            # Remove duplicate meeting point
            combined_path = forward_path + backward_path[1:]

            print('')
            print('Success! Route found via bidirectional search:',
                  " --> ".join(combined_path))
            print('')
            add_path_to_graph(combined_path)
            return combined_path

        forward_depth += 1

        # Process backward
        print(f"Backward depth: {backward_depth}, queue size: {
              backward_queue.size()}")
        meeting_point = process_bidirectional_level(
            backward_queue, backward_visited, forward_visited,
            backward_depth, "backward", max_nodes_per_level
        )

        if meeting_point:
            # Found a path! Combine the paths
            forward_path = forward_visited[meeting_point[1]]
            backward_path = list(reversed(backward_visited[meeting_point[0]]))
            # Remove duplicate meeting point
            combined_path = forward_path + backward_path[1:]

            print('')
            print('Success! Route found via bidirectional search:',
                  " --> ".join(combined_path))
            print('')
            add_path_to_graph(combined_path)
            return combined_path

        backward_depth += 1

    print("No route found with bidirectional search")
    return []


def process_bidirectional_level(queue, this_visited, other_visited, depth, direction, max_nodes):
    """Process one level of the bidirectional search"""
    level_size = min(queue.size(), max_nodes)
    print(f"Processing {level_size} nodes at {direction} depth {depth}")

    # First, gather all nodes from this level
    level_nodes = []
    for _ in range(level_size):
        if queue.size() > 0:
            level_nodes.append(queue.dequeue())

    # For high depths, prioritize nodes that might lead to intersection
    if depth >= 2:
        # Sort by potential to connect with the other side
        def connection_potential(node_path):
            node, _ = node_path
            # High score if the node is already close to a node on the other side
            for other_node in other_visited:
                if node.lower() in other_node.lower() or other_node.lower() in node.lower():
                    return 100
            return 0

        level_nodes.sort(key=connection_potential, reverse=True)

    # Process each node
    for current_node, path in level_nodes:
        links = get_links(current_node)
        if not links:
            continue

        # Limit links for deeper levels
        if depth >= 2 and len(links) > 100:
            target_article = path[0] if direction == "backward" else path[-1]
            links = prioritize_links(links, target_article)[:100]

        # Check each link
        for link in links:
            # Skip if already visited from this direction
            if link in this_visited:
                continue

            new_path = path + [link]
            this_visited[link] = new_path

            # Check if we found an intersection
            if link in other_visited:
                return (link, link)

            # Check if any direct link from this node connects to the other direction
            if any(other_node == link for other_node in other_visited):
                return (link, link)

            queue.enqueue((link, new_path))

    return None
