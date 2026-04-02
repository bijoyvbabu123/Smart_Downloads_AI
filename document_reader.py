import os
import PyPDF2
import docx
import ollama


def extract_text_from_pdf(filepath: str) -> str:
    text = ""
    try:
        with open(filepath, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                text += page.extract_text() + " "
    except Exception as e:
        print(f"Error reading PDF {filepath}: {e}")
    return text.strip()


def extract_text_from_docx(filepath: str) -> str:
    text = ""
    try:
        doc = docx.Document(filepath)
        for para in doc.paragraphs:
            text += para.text + "\n"
    except Exception as e:
        print(f"Error reading Word {filepath}: {e}")
    return text.strip()


def extract_text_from_txt(filepath: str) -> str:
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read().strip()
    except Exception as e:
        print(f"Error reading TXT {filepath}: {e}")
        return ""


def describe_image(filepath: str) -> str:
    try:
        if not os.path.exists(filepath):
            return ""

        with open(filepath, "rb") as f:
            img_bytes = f.read()

        # Call llama3.2-vision via Ollama
        response = ollama.chat(
            model="llama3.2-vision",
            messages=[
                {
                    "role": "user",
                    "content": "Describe this image in detail so it can be indexed and searched later.",
                    "images": [img_bytes],
                }
            ],
        )
        return response["message"]["content"].strip()
    except Exception as e:
        print(f"Error describing image {filepath}: {e}")
        return ""


def get_content(filepath: str) -> str:
    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".pdf":
        return extract_text_from_pdf(filepath)
    elif ext in [".doc", ".docx"]:
        return extract_text_from_docx(filepath)
    elif ext == ".txt":
        return extract_text_from_txt(filepath)
    elif ext in [".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif"]:
        return describe_image(filepath)
    return ""
