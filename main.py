from wikigraph.search.get_fastest_route import get_fastest_route
import wikipedia

MAX_DEPTH = 8
MAX_MINUTES = 3


def get_random_article():
    try:
        random_title = wikipedia.random()
        return random_title
    except Exception as e:
        print(f"Error fetching the random article: {e}")
        return None


if __name__ == "__main__":
    start_article = get_random_article()
    end_article = get_random_article()

    if start_article is not None and end_article is not None:
        get_fastest_route(start_article, end_article, MAX_DEPTH, MAX_MINUTES)
