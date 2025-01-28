import os


def split_insert_statements(input_file, output_dir, max_lines=1000):
    # Ensure the output directory exists
    os.makedirs(output_dir, exist_ok=True)

    with open(input_file, "r") as infile:
        insert_lines = []  # Buffer for `INSERT` statements
        file_count = 1
        for line in infile:
            if line.startswith("INSERT INTO"):
                insert_lines.append(line)
                # If buffer reaches max_lines, write to a new chunk file
                if len(insert_lines) >= max_lines:
                    output_file = os.path.join(
                        output_dir, f"chunk_{file_count}.sql")
                    with open(output_file, "w") as outfile:
                        outfile.write("\n".join(insert_lines))
                    print(f"Written chunk file: {output_file}")
                    file_count += 1
                    insert_lines = []  # Clear buffer

        # Write remaining lines if any
        if insert_lines:
            output_file = os.path.join(output_dir, f"chunk_{file_count}.sql")
            with open(output_file, "w") as outfile:
                outfile.write("\n".join(insert_lines))
            print(f"Written final chunk file: {output_file}")


# Specify the input file and output directory
input_file = "data/enwiki-latest-categorylinks.sql"
output_dir = "data/split_files_category"

# Call the function to split the file
split_insert_statements(input_file, output_dir)
