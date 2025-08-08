import pdfplumber
from typing import List

import pinecone
import uuid
import os




def table_to_markdown(table: List[List[str]]) -> str:
    if not table:
        return ""
    header = table[0]
    markdown = "| " + " | ".join(header) + " |\n"
    markdown += "| " + " | ".join(["---"] * len(header)) + " |\n"
    for row in table[1:]:
        markdown += "| " + " | ".join(row) + " |\n"
    return markdown


def extract_and_store_tables(file_path: str):
    """
    Extract tables from PDF and store them in Pinecone with metadata.
    """
    table_counter = 1
    file_name = os.path.basename(file_path)

    with pdfplumber.open(file_path) as pdf:
        for page_number, page in enumerate(pdf.pages, start=1):
            tables = page.extract_tables()
            if tables:
                for table in tables:
                    markdown = table_to_markdown(table)
                    print(f"\n[Page {page_number}] Extracted Table {table_counter}:\n{markdown}")

                    # # 🧠 Create embedding
                    # embedding = model.encode(markdown).tolist()

                    # 📎 Metadata
                    metadata = {
                        "table_id": f"table_{table_counter}",
                        "page_number": page_number,
                        "source": file_name
                    }

                    # # 🚀 Store in Pinecone
                    # index.upsert([
                    #     (
                    #         str(uuid.uuid4()),  # unique ID
                    #         embedding,
                    #         metadata
                    #     )
                    # ])

                    # table_counter += 1


# ✅ Run it
extract_and_store_tables("D:/Projects/PaperBreeze New/Hesitaless__Tech_enhanced_language_learning[1].pdf")
