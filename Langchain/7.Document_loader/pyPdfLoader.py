# PyPDFLoader

# PyPDFLoader is a document loader in LangChain that extracts
# text from PDF files and, by default, converts each page
# into a separate Document object.

# It uses the pypdf library internally.
# It has limitations with scanned PDFs and complex layouts.


# PDF loader selection:

# Simple text-based PDFs:
# PyPDFLoader

# PDFs containing tables and columns:
# PDFPlumberLoader

# Scanned or image-based PDFs requiring OCR:
# UnstructuredPDFLoader / AmazonTextractPDFLoader

# Fast extraction and image extraction support:
# PyMuPDFLoader

# Complex documents requiring structured extraction:
# UnstructuredPDFLoader

from langchain_community.document_loaders import PyPDFLoader
from dotenv import load_dotenv

load_dotenv()

loader = PyPDFLoader("testingPDF.pdf")

docs = loader.load()

print("DOCS ", docs[1].metadata)