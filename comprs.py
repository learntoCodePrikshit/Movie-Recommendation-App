import gzip
with open("similarity.pkl", "r") as file:
    file_contents = file.read()
gzip.compress(file_contents,compresslevel=9)