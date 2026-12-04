import pymupdf


def extract_pdf_text(file_bytes: bytes) -> str:
    
    # Checking the file
    if not file_bytes or not file_bytes.startswith(b"%PDF-"):
        raise ValueError("Upload a valid and non-empty pdf file")

    try:
        with pymupdf.open(stream=file_bytes, filetype="pdf") as doc:
            if doc.is_encrypted:
                raise ValueError("Password-protected pdf are not supported")

            pages = []
            for page_num, page in enumerate(doc, start=1):
                text = page.get_text().strip()
                if text:
                    pages.append(f"[PAGE {page_num}]\n{text}")

        if not pages:
            raise ValueError("Nothing readable found on the pdf")

        return "\n\n".join(pages)

    except ValueError:
        raise
    except Exception as e:
        raise RuntimeError(f"Failed to process. {e}") from e