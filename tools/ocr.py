"""Read a scanned PDF with Tesseract (free, runs on this machine) and save its text beside it.

Writes <pdf>.txt, the name every other tool already looks for, with a page marker before each page.
OCR misreads digits, so no amount goes into the database until someone reads that page's image.

Needs: brew install tesseract poppler

Usage:
  .venv/bin/python tools/ocr.py <file.pdf> [--pages 1-80]
  .venv/bin/python tools/ocr.py <file.pdf> --image 12      (saves page 12 as <pdf>.p12.png)
"""
import argparse, os, re, shutil, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor

WORKERS = 3  # several research agents may run this at once
AUTO_PAGES = 60  # tools/fetch.py reads scans up to this length without being asked


def tool(name):
    return shutil.which(name) or shutil.which(name, path="/opt/homebrew/bin:/usr/local/bin")


def available():
    return all(tool(t) for t in ("tesseract", "pdftoppm", "pdfinfo"))


def page_count(pdf):
    r = subprocess.run([tool("pdfinfo"), pdf], capture_output=True, text=True)
    m = re.search(r"^Pages:\s+(\d+)", r.stdout, re.M)
    if not m:
        raise RuntimeError(f"could not open {os.path.basename(pdf)}: {r.stderr.strip()[:200]}")
    return int(m.group(1))


def render(pdf, page, stem, dpi=300):
    subprocess.run([tool("pdftoppm"), "-r", str(dpi), "-gray", "-png", "-singlefile", "-f", str(page), "-l", str(page), pdf, stem],
                   check=True, capture_output=True)
    return stem + ".png"


def read_page(pdf, page):
    with tempfile.TemporaryDirectory() as d:
        img = render(pdf, page, os.path.join(d, "p"))
        r = subprocess.run([tool("tesseract"), img, "-", "--psm", "6"], capture_output=True, text=True,
                           env={**os.environ, "OMP_THREAD_LIMIT": "1"})
        if r.returncode:
            raise RuntimeError(f"page {page}: {r.stderr.strip()[:200]}")
        return r.stdout


def run(pdf, pages=None):
    first, last = pages or (1, page_count(pdf))
    nums = list(range(first, min(last, page_count(pdf)) + 1))
    with ThreadPoolExecutor(WORKERS) as ex:
        texts = list(ex.map(lambda n: read_page(pdf, n), nums))
    with open(pdf + ".txt", "w") as f:
        for n, t in zip(nums, texts):
            f.write(f"\n===== [OCR page {n}] =====\n{t}")
    return pdf + ".txt"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--pages")
    ap.add_argument("--image", type=int)
    a = ap.parse_args()
    if not available():
        raise SystemExit("OCR tools missing: brew install tesseract poppler")
    if a.image:
        print(render(a.pdf, a.image, f"{a.pdf}.p{a.image}", 150))
    else:
        rng = tuple(int(x) for x in a.pages.split("-")) if a.pages else None
        print(run(a.pdf, rng))
