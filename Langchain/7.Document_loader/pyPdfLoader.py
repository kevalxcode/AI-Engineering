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

# One Project idea , can we create the One plugin so as i open any website and through plugin i can ask question based on the page open. this is simple but interseting project and not simple for beginner so he has to build even if with chatgpt or cli, build build build makes u better.