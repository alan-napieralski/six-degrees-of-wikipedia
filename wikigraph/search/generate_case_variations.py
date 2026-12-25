from itertools import product


def generate_case_combinations(input_string):
    """
    Generate all possible capitalization variants for a Wikipedia title string.
    """
    words = input_string.split()
    word_variants = [process_word(word) for word in words]

    # Generate all combinations of word variants
    all_combinations = []
    for combination in product(*word_variants):
        all_combinations.append(' '.join(combination))

    # Remove duplicates while preserving order
    return remove_duplicates(all_combinations)


def process_word(word):
    if '(' in word and ')' in word:
        return process_parenthetical_word(word)
    elif '-' in word:
        return process_hyphenated_word(word)
    else:
        return capitalize_word(word)


def process_parenthetical_word(word):
    # split the word into components
    open_idx = word.find('(')
    close_idx = word.find(')')

    prefix = word[:open_idx]
    inside_text = word[open_idx+1:close_idx]
    suffix = word[close_idx+1:]

    # process each component
    prefix_variants = capitalize_word(prefix) if prefix else [""]
    suffix_variants = process_word(suffix) if suffix else [""]

    # handle the inside text
    inner_word_variants = []
    for inner_word in inside_text.split():
        inner_word_variants.append(capitalize_word(inner_word))

    # construct back
    result = []
    for p in prefix_variants:
        for inner_combo in product(*inner_word_variants):
            inner_text = ' '.join(inner_combo)
            for s in suffix_variants:
                result.append(f"{p}({inner_text}){s}")

    return result


def process_hyphenated_word(word):
    """process a hyphenated word like 'COVID-19'."""
    parts = word.split('-')
    part_variants = [capitalize_word(part) for part in parts]

    result = []
    for combo in product(*part_variants):
        result.append('-'.join(combo))

    return result


def capitalize_word(word):
    """return two variants of the word: first letter uppercase or lowercase."""
    if not word:
        return [""]
    return [word[0].upper() + word[1:], word[0].lower() + word[1:]]


def remove_duplicates(items):
    """remove duplicates from a list but preserve order."""
    seen = set()
    unique_items = []

    for item in items:
        if item not in seen:
            seen.add(item)
            unique_items.append(item)

    return unique_items
