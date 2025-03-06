import wikipedia

from models.graph import Graph
from utils.get_fastest_route import add_path_to_graph, get_fastest_route
from utils.matrix_manipulation import *
from utils.csv_generator import append_path_to_csv


def get_random_article() -> Union[str, None]:
    title = wikipedia.random(1)
    if not isinstance(title, str):
        raise TypeError("The random article has not been computed")

    return title


def run_test():
    start_article = get_random_article()
    end_article = get_random_article()
    degree = 6
    max_time_min = 5

    if start_article is None or end_article is None:
        print(
            "Error: Testing have failed. Starting and/or Ending article has not been computed")
        return None

    path = get_fastest_route(start_article, end_article, degree, max_time_min)
    if len(path) <= 0:
        return None

    add_path_to_graph(path)
    graph = Graph()
    key_list, matrix = graph_to_adjacency_matrix(graph)
    serialise_graph(key_list, matrix)
    append_path_to_csv([path])

    return True
