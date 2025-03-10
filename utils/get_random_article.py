import wikipedia

LANG = 'pl'


def get_random_article():
    """Get a random Wikipedia article title"""
    wikipedia.set_lang(LANG)

    try:
        title = wikipedia.random(1)
        if not isinstance(title, str):
            raise TypeError("The random article has not been computed")
        return title
    except wikipedia.exceptions.DisambiguationError as e:
        print(f"Disambiguation page. Picking first option: {e.options[0]}")
        return e.options[0]  # Return the first option, not the list
    except Exception as e:
        print(f"Error fetching random article: {e}")
        return None


if __name__ == "__main__":
    # This block runs when script is executed directly
    random_title = get_random_article()
    # Print the result to stdout so bash script can capture it
    print(random_title)
