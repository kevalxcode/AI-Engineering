from langchain_community.document_loaders import CSVLoader


loader = CSVLoader(file_path="CSV_FILE")

data = loader.load()

print(data[0])