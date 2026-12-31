import pyttsx3
from PyPDF2 import PdfReader
from PyPDF2.errors import PdfReadError
import tkinter as tk
from tkinter import filedialog, messagebox


def main():
    root = tk.Tk()
    root.withdraw()

    book = filedialog.askopenfilename(
        parent=root,
        title="Select a PDF",
        filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
    )
    if not book:
        root.destroy()
        return

    try:
        pdfreader = PdfReader(book)
        if pdfreader.is_encrypted and not pdfreader.decrypt(""):
            raise ValueError("The selected PDF is password-protected.")
        text = "\n".join(page.extract_text() or "" for page in pdfreader.pages)
    except (OSError, PdfReadError, ValueError) as error:
        messagebox.showerror("Unable to read PDF", str(error), parent=root)
        root.destroy()
        return

    if not text.strip():
        messagebox.showinfo(
            "No readable text",
            "No extractable text was found in this PDF. Scanned pages may require OCR.",
            parent=root,
        )
        root.destroy()
        return

    root.destroy()
    player = pyttsx3.init()
    player.say(text)
    player.runAndWait()


if __name__ == "__main__":
    main()
