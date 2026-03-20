
import sys
from pypdf import PdfReader

def read_pdf(file_path):
    try:
        reader = PdfReader(file_path)
        number_of_pages = len(reader.pages)
        print(f"--- Fichero: {file_path} ({number_of_pages} páginas) ---")
        for i in range(number_of_pages):
            page = reader.pages[i]
            text = page.extract_text()
            print(f"\n--- Página {i+1} ---")
            print(text)
    except Exception as e:
        print(f"Error leyendo {file_path}: {e}")

if __name__ == "__main__":
    for arg in sys.argv[1:]:
        read_pdf(arg)
