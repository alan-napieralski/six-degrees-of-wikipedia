def print_first_n_lines(file_path, n=100):
    with open(file_path, "r") as file:
        for i, line in enumerate(file):
            if i >= n:
                break
            # Print each line without trailing newlines or spaces
            print(line.strip())


# Example usage
file_path = "enwiki-latest-pages-articles-multistream.xml"
print_first_n_lines(file_path, n=100)
