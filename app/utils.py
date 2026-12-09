# TODO(bader): future: migrate to Path instead of str for file paths
def save_file(file_data: bytes, filepath: str):
    with open(filepath, "wb") as fh:
        fh.write(file_data)
