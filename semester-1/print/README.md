# Printing the Semester 1 book by hand (front and back)

For a printer that cannot print both sides by itself. 89 sheets of A4.

| File | What it holds |
|---|---|
| `1_FRONTS_print_first.pdf` | the front of every sheet (book pages 1, 3, 5 ... 177) |
| `2_BACKS_print_second.pdf` | the back of every sheet (book pages 2, 4, 6 ... 178), same sheet order |
| `2_BACKS_print_second_REVERSE_ORDER.pdf` | the same backs, last sheet first, for printers that stack the other way |

Page n of each file is sheet n, so you can print in batches: for example fronts pages 1-20, then backs pages 1-20.

## Steps

1. **Test with 2 sheets first.** Print pages 1-2 of the FRONTS file. Put the 2 printed sheets back in the paper tray
   (see step 3), print pages 1-2 of the BACKS file. Check: the back of the cover is the Contents page, the back of
   "Week 1" is "Book page 4", and both are the right way up.
2. **Print all of `1_FRONTS_print_first.pdf`** at "Actual size" / 100% (not "Fit to page"), single-sided.
3. **Put the stack back in the tray** so the blank side gets printed, turning it over along the long edge, as you
   would turn a page. Do not shuffle or rotate the stack in any other way.
4. **Print `2_BACKS_print_second.pdf`.**

## If the test goes wrong

- The cover's back is "Book page 178" (or the backs are in the wrong order): use
  `2_BACKS_print_second_REVERSE_ORDER.pdf` instead.
- The back is upside down: put the stack back in the tray rotated by 180 degrees (top edge first), or tick
  "Rotate 180" / "Reverse" in the printer dialog for the backs.
- The back printed on the same side as the front: turn the stack over the other way in the tray.

Rebuild after any change: `python3 -I tools/notes/build_semester1_book.py`, then `python3 -I tools/notes/build_print_sides.py`.
