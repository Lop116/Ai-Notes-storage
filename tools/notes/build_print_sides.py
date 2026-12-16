# Splits the Semester 1 book into separate FRONT and BACK files for printing double-sided by hand
# (a printer without automatic duplex: print all the fronts, put the stack back in, print all the backs).
# Run from the repo root AFTER build_semester1_book.py:  python3 -I tools/notes/build_print_sides.py
#
# Page n of every file is sheet n, so any range of sheets can be printed in batches:
#   1_FRONTS_print_first.pdf               book pages 1, 3, 5, ... 177  (sheet n = book page 2n - 1)
#   2_BACKS_print_second.pdf               book pages 2, 4, 6, ... 178  (sheet n = book page 2n), same order
#   2_BACKS_print_second_REVERSE_ORDER.pdf the same backs, last sheet first (for printers that stack the other way)

import os, sys
from pypdf import PdfReader, PdfWriter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BOOK = os.path.join(ROOT, "semester-1", "Semester1_Weeks01-10_Revision_Book.pdf")
OUTDIR = os.path.join(ROOT, "semester-1", "print")
os.makedirs(OUTDIR, exist_ok=True)

book = PdfReader(BOOK); n = len(book.pages)
assert n % 2 == 0, "the book must have an even number of pages (every sheet has a back)"
sheets = n // 2

def write(name, idxs, title):
    w = PdfWriter()
    for i in idxs: w.add_page(book.pages[i])
    w.add_metadata({"/Title": title, "/Author": "ICT 2210Y revision notes"})
    with open(os.path.join(OUTDIR, name), "wb") as fh: w.write(fh)
    return [i + 1 for i in idxs]

fr = write("1_FRONTS_print_first.pdf", range(0, n, 2), f"Semester 1 book - FRONTS ({sheets} sheets)")
bk = write("2_BACKS_print_second.pdf", range(1, n, 2), f"Semester 1 book - BACKS ({sheets} sheets)")
rv = write("2_BACKS_print_second_REVERSE_ORDER.pdf", range(n - 1, 0, -2), f"Semester 1 book - BACKS, reverse order ({sheets} sheets)")
assert len(fr) == len(bk) == len(rv) == sheets
assert all(b == f + 1 for f, b in zip(fr, bk)) and rv == bk[::-1] and fr[0] == 1 and bk[-1] == n
print(f"{sheets} sheets | fronts {fr[:3]}...{fr[-1]} | backs {bk[:3]}...{bk[-1]} | reverse {rv[:3]}...{rv[-1]}")
