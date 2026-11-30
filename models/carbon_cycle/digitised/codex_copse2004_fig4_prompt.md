# Blind digitisation of COPSE Fig. 4 (three model pCO2 curves)

Thank you for taking this on. You are making an independent, blind trace of one published figure, to be compared later with a separate trace made by another agent. The comparison measures how precisely the figure can be read, so your trace must come from the figure alone.

## Source

- `bergman_lenton_watson2004.pdf` in the current directory: Bergman, Lenton & Watson (2004), "COPSE: a new model of biogeochemical cycling over Phanerozoic time", Am. J. Sci. 304, 397-437 (doi:10.2475/ajs.304.5.397).
- Fig. 4 is on physical page 24 (printed p. 420). The whole figure, axes and legend included, is a single embedded greyscale JPEG, 1500 x 1683 px at 300 ppi, in a Separation colour space: pixel values are ink density, so 255 is full ink and 0 is paper. `pdfimages -list -f 24 -l 24 bergman_lenton_watson2004.pdf` lists it.
- The caption: "Phanerozoic pCO2 predictions of the COPSE model runs 1 (baseline), 7 (no fire feedback) and 9 (no S cycle) compared to a compilation of proxies and models, with PAL taken to be 280 ppm." The y axis is pCO2 in ppmv (0 to 6000, labelled ticks every 1000); the x axis is time in Ma before present, labelled 500 to 0 every 100, with the left frame edge near 550 Ma.
- Legend: run 1 (baseline) is a thick solid line; run 7 is a thick dashed line; run 9 is a thick dash-dot-dot line. Also drawn, and NOT to be traced: Berner (1998) as a thin dotted line, Ekart and others (1999) as a thin solid line, and proxy markers (open and filled circles, squares and triangles) with thin error bars.

## Task

1. Calibrate both axes from the labelled tick marks (report each tick's pixel position and its residual from your linear fit, in pixels).
2. For each of the three COPSE curves, read pCO2 (ppmv) at every whole 5 Ma from 550 to 0 inclusive: 111 ages per curve, 333 records in all. Read the centre of the stroke.
3. Give every record a support flag:
   - `clean`: the stroke is readable on its own at that age;
   - `merged`: it overlaps or touches another thick COPSE curve, so its own centre is uncertain; give your best estimate and the half-width of the uncertainty in ppmv;
   - `obscured`: it cannot be read there (hidden under a marker or error bar, or in a gap of its own dash pattern with no way to bridge it, or outside what is drawn); give `null` for the value.
   Where run 1 and run 7 lie exactly on top of each other, both are `merged` and both get the shared centre.
4. On steep stretches (for example the fall between about 440 and 350 Ma), report the value where the stroke centre crosses that age, and say in the note if horizontal reading error dominates there.

## Rules

- Work only from this PDF. Do not read any other file on this machine, do not search the web for the figure, its data or any model output, and do not try to compute the COPSE model. Your trace must not be influenced by any model output.
- Do not edit or create files. You may run Python in memory (for example the project's `.venv/bin/python`, which has numpy, scipy, Pillow and pdfminer.six) and print to stdout; `pdfimages`/`pdftoppm` may not be able to write here, so decode the image stream in memory if needed.
- Use `null` and `obscured` rather than guessing. If you cannot do the task, say so in `method_notes` and return what you have, rather than invent values.
- Report the SHA-256 of the image bytes you decoded (the raw JPEG stream) if you can.

## Output

JSON matching the schema: `calibration` (ticks, residuals, method), `method_notes` (how you separated the three curves, what you could not read), and `items` with exactly 333 records (curves `run 1`, `run 7`, `run 9`; ages 550, 545, ..., 0).
