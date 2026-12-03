"""COPSE CP-R16: the uplift (U) and degassing (D) forcings against their sources, frozen before any curve is traced.

    uv run python -m terra_prisca.carbon_cycle.copse2004_upstream pages   # extract and check the page images

Declared on board thread 201 (message 4253) and amended for Codex's CP-R146 to R158. These rules, the page
manifest (PAGES), the curve list (CURVES), the trace format and the strontium integration below were committed
before either reader took a coordinate. A rule changed after that is a new, dated rule, reported apart. The
scores will go to ``copse2004_scores/upstream.csv``. No default changes on this check.

* The claim (COPSE p. 401). D "is modeled after" GEOCARB II's tectonic degassing factor f_G, which takes
  Engebretson et al. (1992) for the past 150 Myr and Gaffin (1987) before. U "is calculated as" GEOCARB II's
  uplift factor f_R, from McArthur et al.'s (2001) LOWESS fit for the past 509 Myr and Burke et al. (1982) for the
  earlier Cambrian. The check asks how far each link can be followed from the printed sources, not whether the
  1-Myr arrays are identical (CP-R157).

* GEOCARB II's construction (Berner 1994, pp. 59, 62-63, 70-71 and 79).
  - eq. 14: dR_oc/dt = {[R_bas - R_oc]F_bas + [R_riv - R_oc]F_riv}/M_Sr, integrated from old to young.
  - eq. 15: F_bas = f_SR(t)F_bas(0), with f_SR = spreading(t)/spreading(0) = f_G; (0) is the present, the
    average over the past 1 Myr (p. 59).
  - Printed constants (p. 62): F_riv = 3.3e16 mol/Myr, R_riv = 0.711, F_bas(0) = 0.92e16 mol/Myr, R_bas = 0.703,
    M_Sr = 12.5e16 mol. At f = 1 the equilibrium is 0.709255924 and the response time 2.962 Myr.
  - eq. 16: f_R = 1 - L[(R_ocb - R_ocm)/(R_ocb - 0.7000)], with L = 2 the standard (p. 79). R_ocb is the
    basalt-exchange curve, R_ocm the measured one.
  - The anchor is open: the integration "is set up so as to arrive at the measured value" at present (p. 62).
  - Fig. 2's upper curve is R_ocb; its lower curve is "actual measured data (Burke and others, 1982)".

* What has been seen. Neither reader is blind to COPSE's U and D, which both have seen throughout. Each is blind
  to the other's coordinates and to every residual until the reveal (below).
  - Claude: GEOCARB II's text on pp. 59, 62-63, 70-71 and 79, with Fig. 2 seen while reading eq. 16 (message
    4253); since then, all seven page images in PAGES, viewed whole at reduced size for their structure only:
    axes, panels, which curve is which, where each starts and stops, and legibility. No coordinate was taken and
    nothing was compared. No rule here was chosen from what the pages show beyond that structure.
  - Codex: the same pages, for curve identity, axis coverage and legibility (CP-R146).

* Sources. The PDFs stay in ``local/`` and are cited by DOI:
  - Berner, R. A. (1994), GEOCARB II, Am. J. Sci. 294, 56-91, doi:10.2475/ajs.294.1.56: Fig. 2 (p. 63) and
    Fig. 3 (p. 71);
  - Engebretson, D. C., Kelley, K. P., Cashman, H. J. & Richards, M. A. (1992), GSA Today 2, 93-95 and 100, no
    DOI: Fig. 5 (p. 95);
  - Gaffin, S. (1987), Am. J. Sci. 287, 596-611, doi:10.2475/ajs.287.6.596: Fig. 4, bottom panel (p. 606);
  - McArthur, J. M., Howarth, R. J. & Bailey, T. R. (2001), J. Geol. 109, 155-170, doi:10.1086/319243: Fig. 1
    (p. 156) and Fig. 2a (p. 159), from the 300-dpi copy in UCL Discovery record 8838, whose artwork has twice
    the resolution of the 150-dpi copy held before (CP-R153);
  - Burke, W. H. et al. (1982), Geology 10, 516-519, doi:10.1130/0091-7613(1982)10<516:VOSSTP>2.0.CO;2: Fig. 1
    (p. 517).

* Page images. Each reader traces only from the seven native images in PAGES. ``extract`` runs Poppler's
  pdfimages and checks the SHA-256 of the decoded 8-bit grey pixels, row by row. Engebretson et al.'s page is
  taken from its 300-ppi line-art layer, which holds all of Fig. 5; the 150-ppi colour layer holds only Fig. 4's
  globes. Its ink decodes as 255, everywhere else as 0.

* The curves (CURVES). Markers are read at their centres and carry the node of the 10-Myr grid nearest them
  (570, 560, ..., 0 Ma). Lines are read at every pixel column the stroke occupies, or along rows where it is
  steeper than 45 degrees. Not traced: the segments joining Berner's markers, Gaffin's rows of dots (his glacial
  intervals), Engebretson's eustatic curve and dashed lag line, McArthur's data symbols, and Burke's grey band
  (an envelope holding 93% of his samples, not a confidence interval).

* Calibration and coverage.
  - Each axis is calibrated by least squares from all its legible labelled ticks, at least two; a reader may
    model rotation and shear. McArthur's eight Fig. 1 panels are calibrated separately.
  - Coverage: for each curve and panel, intervals of age with status read, merged, clipped, obscured or undrawn
    tile the plotted age range. A reader never fills a gap. Missing Berner markers are recorded as obscured.
  - Each point is flagged clear or obstructed (by the frame, a label, other ink or another marker).

* The trace files, three per reader:
  - ``points.csv`` with POINT_COLUMNS: pixel coordinates are zero-based pixel centres in the extracted image, x
    to the right and y down; age_Ma is positive into the past; value is in the figure's printed units; node_Ma is
    blank for lines and panel is "-" outside McArthur's Fig. 1;
  - ``coverage.csv`` with COVERAGE_COLUMNS;
  - ``calibration.json``: per page and panel, the ticks used (label and pixel position), the mapping, the median
    stroke or marker width in pixels, and the decoded-pixel SHA-256 the reader checked.

* Sealing (CP-R146).
  1. Each reader writes its three files outside every checkout and posts their SHA-256 on thread 201. Posts and
     relay summaries carry hashes only, no readings, until both readers have posted.
  2. Until then, neither reader opens the other's files or computes any residual: against U, against D, or
     between readers. The tracer imports nothing from ``copse2004``.
  3. Claude commits the scoring code before the reveal, tested only on synthetic traces.
  4. The reveal: Claude commits both sealed sets unchanged in ``models/carbon_cycle/digitised/cp_r16/<reader>/``
     and records the posted hashes in SEALS; a test checks the files against them.
  5. A re-pick after the reveal goes in a ``repick/`` folder beside the sealed files, never over them. The scores
     use the sealed traces; re-picks are reported apart.

* Normalisations and references, fixed here. A printed number outranks a traced one; the traced equivalent is a
  sensitivity.
  - Gaffin: rate / 3.0 km^2/yr, his printed present rate (p. 606). Sensitivity: rate / his curve's youngest
    traced value. His solution is in 10-Myr intervals to 550 Ma, then one of 70 Myr; his curve ends at 550 Ma.
  - Engebretson: rate / its youngest drawn rate, a proxy, because the curve stops short of the present. Its
    reading error moves the whole segment. No extrapolation to 0 Ma, no second smoothing (the curve already has
    a 10-Myr running window on 5-Myr intervals) and no 30-Myr lag.
  - The 150-Ma join: the native normalised values of both sources at 150 Ma, and their step, are reported first.
    Sensitivity D1(b): Gaffin scaled to meet Engebretson at 150 Ma, with the join excluded as evidence.
  - Strontium standards and time scales (CP-R152). Native, the primary: every series as printed, on its own
    normalisation and time scale (McArthur et al.: NIST 987 = 0.710248, p. 157, with 206-509 Ma on Young and
    Laurie 1996; Burke et al.: SRM 987 = 0.71014, p. 517, with pre-Cenozoic ages on van Eysinga 1975). Common
    reference, a sensitivity: Burke's ratios + 0.000108 (SRM987_SHIFT), with McArthur's and every age fixed. No
    fitted offset and no age shift; either would be a different hypothesis.
  - The present measured ratio m0: for GEOCARB II's baseline (Q3), Burke et al.'s modern mean 0.70907 (p. 517),
    the data GEOCARB II plots; for COPSE's U (Q4), McArthur et al.'s 0.709175 for EN-1 (p. 157). Sensitivities:
    Berner's 0-Ma circle and McArthur's 0-Ma centre, as traced.

* The measured curve R_ocm (CP-R151, R153).
  - McArthur's centre line over 509-0 Ma, each whole Ma from its owning panel: a 0-30, b 31-70, c 71-130,
    d 131-210, e 211-280, f 281-350, g 351-430 and h 431-509 Ma. Each panel owns its oldest age, and the younger
    panel owns the 60-70 and 200-210 Ma overlaps. The other panel's trace of an overlap is a repeat drawing: the
    RMS of its difference from the owner's, per reader, is that reader's repeat spread.
  - Burke's best-estimate line from 510 Ma to the oldest whole Ma that both readers' coverage marks as read.
    Older ages are unscorable, never filled by carrying a value back; their count is reported. The 509-Ma splice
    is reported only if Burke's line is read at 509 Ma.
  - Berner's Fig. 2 circles are Berner's rendering attributed to Burke, used only in comparisons labelled
    "Berner-only", never as Burke.
  - McArthur's 95% band: both bounds where they are read apart; otherwise the centre +- Fig. 2a's half-width
    where the centre is read and the half-width is read below the clip at 50e-6; otherwise indeterminate. A
    clipped width is never set to 50e-6 and an obscured bound never to the centre.

* The basalt-exchange curve B (CP-R149, R150).
  - eq. 14 is integrated from the oldest supported forcing toward the present, with f linear between its nodes,
    in exact exponential steps of 0.01 Myr with f at each step's midpoint (``basalt_ratio``).
  - The spreading history, U2: (b) Fig. 3's f_G markers at their nodes, 570-0 Ma; (a) COPSE's forcing-table D at
    whole Ma, 550-0 Ma. The table's 600-Ma row, the held spin-up value, is not used.
  - Start: equilibrium with the oldest forcing, at 570 Ma under U2(b) and 550 Ma under U2(a). An initial offset
    keeps at most 0.51% of itself after 20 Myr, so the 20 Myr after a start are excluded as evidence: 570-551 Ma
    and 550-531 Ma. Sensitivity: B(570) set to Berner's oldest triangle as traced.
  - The anchor, U1, given m0: (a) the printed constants, unanchored, a reference and not a candidate; (b) R_riv
    making the present equilibrium at f = 1 equal m0; (c) (a) shifted by the constant making B(0) = m0, an
    empirical alignment that no longer satisfies eq. 14; (d) R_riv making the integrated B(0) equal m0, solved
    from two runs because B is affine in R_riv. Each adjusted R_riv is reported. An anchored present is imposed,
    so 0 Ma is never evidence under (b), (c) or (d).

* Precision and grades (CP-R155, R156).
  - A comparison is a residual series, target minus prediction, on its graded ages. Each reader runs the whole
    chain on its own traces and calibration: inputs, denominators, anchor and splice.
  - S: the RMS of the difference between the two readers' residuals on their common graded ages.
  - F, the floor: each traced input is moved by its allowance through the reader's own calibration and the whole
    chain. Vertically, markers 2 px (3 px if obstructed) and lines the larger of 2 px and half their stroke width
    (plus 1 px if obstructed), in two patterns: all points together, and successive points in alternate
    directions. Horizontally, 1 px. Each change is the RMS over the graded ages of the change in the residual.
    An input contributes the larger of its two vertical changes in quadrature with its horizontal change. The
    contributions add in quadrature, with the rounding of a tabulated target (half its last unit over sqrt(3):
    0.0005/sqrt(3) for COPSE's table). F is the larger of the two readers' values. Where a reader's McArthur
    repeat spread exceeds its vertical allowance, the spread replaces that allowance in every McArthur panel.
  - P = max(F, S).
  - Each reader's RMS is graded against P: consistent if at most 2P, departs if above 4P, otherwise unresolved.
    If the two readers' grades differ, the grade is unresolved. Each reader's RMS, S and F are reported beside.
  - Graded at native points: Berner's markers at their nodes; Gaffin, Engebretson and Fig. 3 at the 10-Myr
    nodes; COPSE's U at whole Ma. Whole-Ma comparisons elsewhere are reported beside. Values at 1-Myr spacing
    are not independent observations.
  - Every exclusion is listed with its count: imposed anchors and normalisations, start windows, forced joins,
    and indeterminate bands. A comparison with no graded age is unscorable, which is not a failure.
  - Each question has one primary chain, or named candidates with a verdict rule across them. A sensitivity is
    reported and cannot change a verdict; one beyond 4P does not by itself reject the primary.

* Q1, D against f_G. Primary: COPSE's forcing-table D against Fig. 3's f_G at the nodes 150-10 Ma (Engebretson's
  period) and 550-160 Ma (Gaffin's). 0 Ma is excluded: both are 1 by definition. Control: f_G against 1. A
  consistent period is "identified" only if the control departs. Beside: whole Ma, with f_G linear between nodes;
  COPSE's Fig. 2 D (``digitised/copse2004_fig2_forcings.csv``) in place of the table.

* Q2, f_G against its sources. Primary, each against f_G and against D: Engebretson's normalised rate at the nodes
  from 150 Ma to the youngest node no younger than its youngest drawn age; Gaffin's normalised rate at the nodes
  550-160 Ma. Controls on the overlap: Gaffin in place of Engebretson over the same nodes; Engebretson in place of
  Gaffin from its oldest drawn node to 160 Ma; and 1. A source is identified in its period if it is consistent
  and every control departs. Beside: the 150-Ma join, D1(b) and Gaffin's traced denominator.

* Q3, GEOCARB II's baseline (CP-R156). Primary: B under U2(b) and each U1 candidate, (b), (c) and (d), with
  m0 = 0.70907, against Fig. 2's triangles at the nodes 550-10 Ma.
  - A candidate fits if consistent. Two candidates are indistinguishable if their B differ by an RMS of at most
    2P on the graded nodes.
  - Every fitting candidate goes to Q4. If none fits, the unresolved ones go, flagged. If every candidate
    departs, the baseline reconstruction has failed, and Q4 runs only its diagnostic.
  - Choosing U1 on Fig. 2 is a calibration; Q4 reports it as one.
  - Beside: U1(a); m0 from Berner's traced 0-Ma circle; the start sensitivity; and Q3 under U2(a), which is
    conditional on COPSE's own D.

* Q4, U against f_R's construction. Candidates: B under U2(b) and under U2(a), with each U1 reading Q3 carries,
  anchored to m0 = 0.709175; R_ocm native; L = 2. Target: COPSE's forcing-table U at whole Ma, in two periods,
  McArthur's (509-1 Ma) and Burke's (510 Ma to his oldest read age), excluding start windows. 0 Ma is excluded
  because the anchor imposes U(0) = 1.
  - Verdict per period: consistent, naming the candidates, if at least one candidate is consistent and both
    controls depart; departs if every candidate departs; otherwise unresolved. The controls: B held at m0, which
    tests what the basalt correction adds, and U = 1.
  - Beside, not graded: Burke on the common reference; GEOCARB II's baseline kept (anchored to 0.70907), with the
    present U it gives; McArthur's traced 0-Ma centre as m0; L = 1 and L = 3; the diagnostic, B from Berner's
    traced triangles shifted to put the 0-Ma triangle at 0.709175 (and unshifted), against U at the nodes
    550-10 Ma; the Berner-only comparison over the ages Burke's line leaves blank; McArthur minus Burke where both
    are read; and COPSE's Fig. 2 U in place of the table.
  - The inverse: the R_ocm that COPSE's U implies (``implied_seawater``) under each candidate, and its share
    inside McArthur's band, with numerator, eligible denominator and indeterminate count. It rearranges eq. 16,
    so it is the same result as Q4; the published width adds context.

* Attribution (CP-R158). An unresolved Q4 grade is attributed to one cause: the McArthur trace, if its input
  gives the largest contribution to F or S; Burke's missing ages, if only the Burke period is unresolved or
  unscorable; the baseline, if the carried U1 readings or the U2 candidates disagree; or the references, if the
  native and common-reference grades differ. Only the first makes the V3:10/99 table a way to change the
  conclusion.

* What it cannot show. McArthur et al. name the computer-readable table (V3:10/99) that COPSE used and say it was
  available from the authors; no public copy of it has been verified (CP-R158). A traced Fig. 1 limits Q4 to
  drawing precision: it can show whether U follows f_R's construction, not that the arrays are identical.
  Writing to the authors for the table is outward-facing, and stays Barry's decision.

* Order. (1) This commit: the rules, PAGES, CURVES, the trace format and the strontium integration. (2) Both
  readers trace and post their seals. (3) The scoring code, before the reveal. (4) The reveal. (5) The scores.

* Amendment 1, dated 1 December 2026. Proposed after both seals and before the reveal at ``464255d``, before any
  residual, and accepted by Codex in this narrower form (CP-R169). It is a Q2 sensitivity, reported after the
  literal result and apart from it. On Gaffin's and Engebretson's rate curves only, a gap between two read
  intervals of one line is bridged by linear interpolation between the observations either side of it when the gap
  is all ``obscured`` and those observations lie at most BRIDGE_PX (8) native pixels apart along the age axis; on
  Gaffin's curve also when it is all ``undrawn`` and the observations sit on the columns either side of one missing
  column (DROPOUT_PX), a vertex-dropout assumption. Merged, clipped, terminal and frame gaps stay open, as does any
  gap at 550 Ma. The 150-Ma join needs both rates read there. The report lists each promoted node with its gap's
  status and width, and gives the result on the added nodes apart from the shared ones. Q1, Q3, Q4 and every
  McArthur and Burke curve use the literal rules. The reason: at pixel scale, literal coverage leaves unscorable
  the nodes in 1-px dropouts at a printed polyline's vertices or under a gridline crossing, where the stroke runs on
  unbroken either side.

* Amendment 2, dated 1 December 2026, before the reveal: the scorer's corrections from Codex's review of
  ``464255d`` (CP-R159 to R176), each tested on synthetic traces. Where it differs from the text above, it rules.
  - Paired support (R159, R160). A primary's full-period grade stands as registered. A source or candidate is
    identified only on the ages that it and each control both grade for both readers: there the primary must be
    consistent and the control must depart, each against its own P. An empty intersection discriminates nothing.
    The control's grade against the primary's P is reported as a measure of power and decides nothing; this
    replaces grading a control against its primary's P.
  - Pixel movements (R161 to R163). A movement moves the recorded pixel centres and carries them through the
    reader's own documented mapping: an output changes by the mapping at the moved pixel minus the mapping at the
    recorded one. A marker keeps its node. A line's allowance uses the median width of its own stroke, else its
    panel's, as the calibration names it; with neither, the 2-px base, marked. An age that a movement leaves
    unsupported is dropped from every term of that comparison (base, S and both readers' F) and listed, so each
    comparison is graded on one stated set of ages. A repeat spread with no overlap age read in both panels is no
    estimate.
  - Support (R164 to R166). A line is read only inside one continuous read interval: linear between that interval's own
    points, and held over half a native pixel beyond its outermost points (each traced point stands for its pixel cell),
    never past the interval. A marker is linear only between adjacent present nodes. Engebretson's denominator is his
    youngest supported point, and McArthur's traced 0-Ma centre is the youngest point of panel a's centre line where the
    reader drew that line to 0 Ma; a movement carries each with its line. Burke's period runs from 510 Ma to the oldest
    whole Ma that both readers' traces support; its interior holes and older blank tail are reported apart, and the
    Berner-only comparison covers every node in 510-550 Ma without that support. Under U2(b), B at an age needs every
    f_G node from 570 Ma down to the node at or below it, and U1(c) and (d) need all 58; elsewhere B is unsupported.
  - Q3 (R167). Ties are judged on the nodes both candidates grade, with each one's P there. A candidate with no
    graded node is unscorable. The baseline has failed only if every candidate is graded and departs; the
    triangle-based diagnostic is then the surviving Q4 calculation. If none fits, the unresolved and untested
    candidates go to Q4, flagged.
  - Attribution (R168). The order above stands, and each cause needs its evidence. "The McArthur trace" needs
    McArthur's centre to be the single largest positive part of whichever of F and S sets each unresolved
    candidate's P (S when the readers' grades differ): larger than the table's rounding, the same in both reader
    orders, and, for S, one whose swap alone brings the readers closer. A control-limited, tied or cancelling
    result leaves it undetermined. "Burke's missing ages" needs ages that are missing.
  - The inverse (R170) counts an age as eligible only where both bounds are read and correctly ordered, or the
    centre is read with a half-width that is read, finite, nonnegative and below the 50e-6 clip. Ages where the
    implied ratio is unsupported are counted apart.
  - Seals and format (R171, R172). The production score needs all six posted digests and builds every result from
    the bytes it hashed. The format check runs the scorer's own loading and decoding, and fails with a nonzero exit.
  - Every carried anchor gets every Q4 sensitivity (R173).
  - Wording (R174). U1(b) fixes the present equilibrium at f = 1, not the integrated B(0); 0 Ma stays excluded by
    protocol, and B(0) with the U it gives is reported for each anchor as a diagnostic.
  - Advisory (R175, R176). Engebretson's denominator moved alone is reported as a sensitivity. Q1's whole-Ma grids
    are 150-1 and 550-151 Ma, and every comparison names its graded ages.

* Amendment 3, dated 2 December 2026, before the reveal: the scorer's corrections from Codex's review of
  ``9962194`` (CP-R177 to R187), each tested on synthetic traces. Where it differs from the text above, it rules.
  - Declared support (R177). A line is read only inside a read interval as declared, moved or not. A point up to half
    a native pixel outside joins the nearest interval and shapes the line only inside it; a point as near one interval
    as another is ambiguous and unused. No part of an obscured interval is read. An edge age counts if its interval
    includes it and the trace supports it, and is graded only if it survives every movement.
  - Fixed points (R181). Engebretson's denominator is his rate at his youngest drawn age: his youngest point, or the
    start of its read interval where that point lies just outside. McArthur's traced 0-Ma centre is panel a's ordinate
    at 0 Ma where the recorded trace supports 0 Ma, and is otherwise unavailable. Each is fixed on the recorded trace as
    points and weights, which every movement and swap carries; Gaffin's traced denominator likewise. The printed
    0.709175 stays the primary present reference.
  - The Q2 sensitivity (R178, R182). Gaffin's undrawn gap qualifies only where its flank observations sit on whole
    native columns two apart, one column missing (DROPOUT_PX is retired); no gap at 550 Ma is bridged. A bridge fills
    only where the literal line is unsupported, so every literal value, moved or not, stands. A 150-Ma join exists in
    the sensitivity only where both rates qualify there; the interpolated rate is named, the literal join stays
    unavailable, and every D1(b) row resting on a rate a bridge supplies, as recorded or only once moved, says so. Results are given on all graded ages, on the ages the
    literal reading shares, and on the ages the bridge adds; an added age the literal reading reads but loses only to a
    movement is counted apart.
  - The McArthur repeat spread (R183) becomes the vertical moves, up and down, that change each point's value by exactly
    the spread through the reader's own mapping; each direction uses the larger of that move and the base allowance.
  - Q2's grids (R186). Engebretson's nodes run from 150 Ma to the youngest node no younger than both readers' youngest
    drawn ages, and the old-period overlap from 160 Ma to the oldest node no older than both readers' oldest drawn
    ages. The exclusions are counted from the same endpoints. No separate study limit was declared; an empty overlap
    discriminates nothing.
  - Verdicts (R179, R184, R185). A Q4 verdict resting on anchors Q3 did not fit is conditional on them, and names
    each one's Q3 status. An input that splits the readers' grades by less than the table's rounding is reported as the
    split's source, not as limiting the reconstruction. The baseline is the cause only if the candidates' grades differ
    on the ages all of them grade. Burke's missing ages are the cause only of a Burke period left with no graded age
    while McArthur's period is resolved; otherwise they are reported with their effect undetermined. A period whose
    consistent candidates' controls do not depart, with no other cause, is control-limited.
  - The format check (R180, R187) checks each declared decoded-pixel and source-PDF digest, known by its key, against
    its page and PDF; it lets other digests and non-text flags stand and names the keys it used. It checks recorded ages and values
    against a complete mapping as it stands, and allows only tick-derived offsets one common offset, which it reports.

* Amendment 4, dated 2 December 2026, before the reveal: Codex's rulings on Amendment 3's eight open choices and its
  last corrections (CP-R188 to R197), each tested on synthetic traces. Where it differs from the text above, it rules.
  - Attribution (R188). The native result leads. A period whose consistent candidates' controls do not depart is
    control-limited even where the common reference changes a candidate's grade; the evidence gives each candidate's
    native grade and its grade on the common reference. The references are the cause only where the period's
    verdict on the common reference, judged against controls on that reference (U = 1, and B held at m0), differs
    from its native verdict on the same ages. The registered order above put the references before control-limited.
  - Burke's missing ages (R189). The registered clause named them for any Burke period left unresolved or unscorable
    alone. They are now the cause only of an unscorable Burke period where McArthur's period is resolved, the two
    readers share no Burke age, and some candidate's baseline B is supported, through every movement, where Burke's
    line would be graded. An unscorable period with Burke ages gives the ages both readers read and, for each
    candidate, its ages after the start window and how many lack Burke's line, lack the forcing or are lost to a
    movement. A graded period keeps its grade, and the ages Burke's line lacks are reported as untested.
  - Drawn endpoints (R190). A line's youngest and oldest drawn ages are its extreme points where they lie inside their
    read intervals, and otherwise the first and last ages that interval and the points' pixel cells jointly support.
    The denominator keeps the points and weights fixed there.
  - Ties (R191) are judged within 1e-9 Ma, as before. A flank names its column within 0.01 px inclusive, whatever the
    column's number (R192). No bridge supplies the value at 550 Ma, recorded or moved; a literal observation there
    stands (R195). A join resting on two bridged rates states the literal join's availability once and names each rate
    and how a bridge supplies it (R196). A repeat spread that no finite move attains through a reader's value map fails
    the format check (R197).
  - Identities (R193). Digest roles from key names are verified for the two sealed schemas only. Claude's:
    ``decoded_pixels_sha256_verified`` on the Burke, Engebretson and Gaffin pages, ``-.pixels_sha256_checked`` on both
    GEOCARB II pages, ``a`` to ``h.decoded_pixel_sha256`` on McArthur's Fig. 1 and ``-.decoded_pixel_sha256`` on his
    Fig. 2. Codex's: ``-.pixels_sha256`` on each single-panel page and ``a`` to ``h.pixels_sha256`` on McArthur's
    Fig. 1. Neither declares a source-PDF digest. The tick-derived common offset stays for the marker form alone,
    reported with its age and value components and the residual after it (R194).
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import subprocess
import sys
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, replace
from functools import cached_property, lru_cache
from itertools import pairwise
from pathlib import Path

import numpy as np
from PIL import Image

PAGE_DIR = Path("local/cp_r16/pages")
TRACE_DIR = Path("models/carbon_cycle/digitised/cp_r16")


@dataclass(frozen=True)
class Page:
    """One native page image: where it comes from and the SHA-256 of its decoded 8-bit grey pixels."""

    pdf: str
    pdf_sha256: str
    pdf_page: int
    printed_page: int
    image: int
    size: tuple[int, int]
    pixels_sha256: str
    ink: int
    figure: str


PAGES = {
    "geocarb2_p63": Page(
        "local/sources/geocarb/berner1994_geocarb2.pdf",
        "d2dffe8d601c5e4d31c7297ddf1fd72d8630ecdbcf5b1741a5d88310efe2cc28", 8, 63, 0, (1442, 2314),
        "2d4e485f69b364680be67d98355bea43c9aeb54847a5f7bda7bf36b9a55674b7", 0, "Berner (1994) Fig. 2"),
    "geocarb2_p71": Page(
        "local/sources/geocarb/berner1994_geocarb2.pdf",
        "d2dffe8d601c5e4d31c7297ddf1fd72d8630ecdbcf5b1741a5d88310efe2cc28", 16, 71, 0, (1442, 2314),
        "18ab84d7950c8a641a41caa9761f6fd737170c1081c2be23ac2b6dac1cf1dba6", 0, "Berner (1994) Fig. 3"),
    "engebretson_p95": Page(
        "local/sources/copse/upstream/engebretson_etal1992.pdf",
        "07acfc9f32dca6187f8b42f4d6bd504e1e596924bc94c01b5fe23578a248d4a0", 3, 95, 1, (2908, 4345),
        "c4dace0f90ffbabb09e12006a4a747668bed9a1af78ff4ef64d96f90e0fac20e", 255, "Engebretson et al. (1992) Fig. 5"),
    "gaffin_p606": Page(
        "local/sources/geocarb/gaffin1987.pdf",
        "1aac0cdd815d6a177adacb51704935459401f9fb28be47fd981f5c5050f6d739", 11, 606, 0, (4288, 5360),
        "768195e975a05d0a2fafa0273c0de4f4b92796a68377f6811e6284e31e601c26", 0, "Gaffin (1987) Fig. 4"),
    "mcarthur_p156": Page(
        "local/sources/copse/upstream/mcarthur_etal2001_300dpi.pdf",
        "dd3d0ef80686931ed770a5b2370216b71f4bbb55cb9870420641142cb7d17e77", 2, 156, 0, (1911, 2535),
        "b7c29c65bc0aa435f2eec72e019f3923e2c70365eaf8fe3fee4a950fa528f70d", 0, "McArthur et al. (2001) Fig. 1"),
    "mcarthur_p159": Page(
        "local/sources/copse/upstream/mcarthur_etal2001_300dpi.pdf",
        "dd3d0ef80686931ed770a5b2370216b71f4bbb55cb9870420641142cb7d17e77", 5, 159, 0, (945, 1299),
        "2bd8f632d57a1df0f6d079d959b4b1beb6e9693b590b48419175c6720dbb66d1", 0, "McArthur et al. (2001) Fig. 2"),
    "burke_p517": Page(
        "local/sources/copse/upstream/burke_etal1982.pdf",
        "24ce85b74f2bc08fc6fb74136862cfde6ebfbebcb156662911c5c7408b70fe75", 2, 517, 0, (2565, 3312),
        "53b00965190bb33c8929df1a9aa4fcb378508bd7078cb6521f69834984509c2a", 0, "Burke et al. (1982) Fig. 1"),
}

NODES = tuple(range(570, -1, -10))
MCARTHUR_PANELS = {"a": (0, 30), "b": (31, 70), "c": (71, 130), "d": (131, 210), "e": (211, 280),
                   "f": (281, 350), "g": (351, 430), "h": (431, 509)}


@dataclass(frozen=True)
class Curve:
    page: str
    kind: str
    units: str
    what: str


CURVES = {
    "geocarb2_fig2_sw": Curve("geocarb2_p63", "markers", "ratio",
                              "circles: measured seawater, Berner's rendering attributed to Burke et al."),
    "geocarb2_fig2_bas": Curve("geocarb2_p63", "markers", "ratio", "triangles: R_ocb, basalt-seawater exchange only"),
    "geocarb2_fig3_fG": Curve("geocarb2_p71", "markers", "1", "filled circles: f_G"),
    "engebretson_fig5_subduction": Curve("engebretson_p95", "line", "km2/yr",
                                         "the upper solid curve, subduction rate on the left axis"),
    "gaffin_fig4_rate": Curve("gaffin_p606", "line", "km2/yr", "bottom panel: the solid inversion curve"),
    "mcarthur_fig1_centre": Curve("mcarthur_p156", "line", "ratio", "the LOWESS fit, panels a-h"),
    "mcarthur_fig1_upper": Curve("mcarthur_p156", "line", "ratio", "the upper 95% bound, panels a-h"),
    "mcarthur_fig1_lower": Curve("mcarthur_p156", "line", "ratio", "the lower 95% bound, panels a-h"),
    "mcarthur_fig2a_halfwidth": Curve("mcarthur_p159", "line", "1e-6", "Fig. 2a: half-width of the 95% interval"),
    "burke_fig1_line": Curve("burke_p517", "line", "ratio", "the best-estimate line"),
}

POINT_COLUMNS = ("curve", "panel", "node_Ma", "x_px", "y_px", "age_Ma", "value", "flag")
COVERAGE_COLUMNS = ("curve", "panel", "from_Ma", "to_Ma", "status")
FLAGS = ("clear", "obstructed")
STATUSES = ("read", "merged", "clipped", "obscured", "undrawn")
SEALED_FILES = ("points.csv", "coverage.csv", "calibration.json")
SEALS: dict[str, dict[str, str]] = {  # the SHA-256 each reader posted before the exchange (messages 4271 and 4268)
    "claude": {"points.csv": "89aab2fbd548b7ba7a60c943fd112aa01eec8b9c45454dac54ef82b6ba42730b",
               "coverage.csv": "4c0a251611a0ef8c053dbc8807eb59f8642f3bcefb26e8eb2c68b03155de7ec9",
               "calibration.json": "1a5d1f5057ef19a68e83010eb90276dfcd51f917565d2a059bcab5025bbc02fd"},
    "codex": {"points.csv": "da0a38a87815e3d1182de7824eb699dceebb49e6302056ec3d3b5f7d43558403",
              "coverage.csv": "63c5191c9d4114a85025ae1bb25ee6262a367795fa21752c86fa129340ab7d66",
              "calibration.json": "04bd6ca0fcd6ca8dc44beba7f78a582ded17dce477cea01a7adb4ca7cb219097"},
}

F_RIV, R_RIV, F_BAS0, R_BAS, M_SR = 3.3e16, 0.711, 0.92e16, 0.703, 12.5e16
L_STANDARD, R_ZERO = 2.0, 0.7000
BURKE_MODERN, MCARTHUR_MODERN = 0.70907, 0.709175
SRM987_SHIFT = 0.710248 - 0.71014
GAFFIN_MODERN = 3.0


def pixels_sha256(png: Path) -> str:
    return hashlib.sha256(Image.open(png).convert("L").tobytes()).hexdigest()


def extract(page_id: str, out_dir: Path = PAGE_DIR) -> Path:
    """Extract one native page image with pdfimages and check its decoded pixels against PAGES."""
    p = PAGES[page_id]
    out_dir.mkdir(parents=True, exist_ok=True)
    prefix = out_dir / page_id
    subprocess.run(["pdfimages", "-png", "-f", str(p.pdf_page), "-l", str(p.pdf_page), p.pdf, str(prefix)],
                   check=True, capture_output=True)
    png = out_dir / f"{page_id}-{p.image:03d}.png"
    with Image.open(png) as im:
        size = im.size
    if size != p.size or pixels_sha256(png) != p.pixels_sha256:
        raise ValueError(f"{page_id}: the extracted image does not match the manifest")
    return png


def equilibrium(f, r_riv: float = R_RIV):
    """eq. 14's steady state for a spreading ratio f."""
    return (F_RIV * r_riv + F_BAS0 * f * R_BAS) / (F_RIV + F_BAS0 * f)


def response_time(f):
    return M_SR / (F_RIV + F_BAS0 * f)


def basalt_ratio(node_age, node_f, r_riv: float = R_RIV, start: float | None = None, dt: float = 0.01):
    """Integrate eq. 14 from the oldest node toward the present; B at whole Ma, oldest first.

    f is linear between nodes. Each step of dt Myr is exact for f held at the step's midpoint. Without ``start``
    the integration begins in equilibrium with the oldest node's f.
    """
    order = np.argsort(node_age)
    age, f = np.asarray(node_age, float)[order], np.asarray(node_f, float)[order]
    oldest = round(float(age[-1]))
    n = round(1.0 / dt)
    b = equilibrium(f[-1], r_riv) if start is None else float(start)
    ages = np.arange(oldest, -1, -1)
    fm = np.interp(ages[:-1, None] - (np.arange(n) + 0.5) * dt, age, f)  # one row per Myr, its steps old to young
    target, log_e = equilibrium(fm, r_riv), -(F_RIV + F_BAS0 * fm) / M_SR * dt
    tail = np.cumsum(log_e[:, ::-1], axis=1)[:, ::-1]  # sum of the step's own log decay and every later one's
    carry = np.exp(tail[:, 0])  # over each Myr, B_end = carry * B_start + gain
    gain = np.sum((1.0 - np.exp(log_e)) * target * np.exp(tail - log_e), axis=1)
    out = np.empty(len(ages))
    out[0] = b
    for i in range(len(ages) - 1):
        b = carry[i] * b + gain[i]
        out[i + 1] = b
    return ages, out


def river_ratio_steady(m0: float, f: float = 1.0) -> float:
    """U1(b): the river ratio whose present equilibrium at f is m0."""
    return (m0 * (F_RIV + F_BAS0 * f) - F_BAS0 * f * R_BAS) / F_RIV


def river_ratio_endpoint(node_age, node_f, m0: float, start: float | None = None, dt: float = 0.01) -> float:
    """U1(d): the river ratio whose integrated present B equals m0, from two runs (B is affine in R_riv)."""
    b0 = basalt_ratio(node_age, node_f, 0.0, start, dt)[1][-1]
    b1 = basalt_ratio(node_age, node_f, 1.0, start, dt)[1][-1]
    return (m0 - b0) / (b1 - b0)


def anchored(node_age, node_f, reading: str, m0: float, start: float | None = None):
    """B under U1 reading (a)-(d) for the present measured ratio m0: (ages, B, R_riv)."""
    if reading == "a":
        return (*basalt_ratio(node_age, node_f, R_RIV, start), R_RIV)
    if reading == "b":
        r = river_ratio_steady(m0)
        return (*basalt_ratio(node_age, node_f, r, start), r)
    if reading == "c":
        ages, b = basalt_ratio(node_age, node_f, R_RIV, start)
        return ages, b + (m0 - b[-1]), R_RIV
    if reading == "d":
        r = river_ratio_endpoint(node_age, node_f, m0, start)
        return (*basalt_ratio(node_age, node_f, r, start), r)
    raise ValueError(f"U1 has readings a-d, not {reading!r}")


def uplift(b, m, L: float = L_STANDARD):
    """eq. 16: f_R from the basalt-exchange ratio b and the measured ratio m."""
    return 1.0 - L * (b - m) / (b - R_ZERO)


def implied_seawater(b, u, L: float = L_STANDARD):
    """eq. 16 solved for the measured ratio that gives uplift u."""
    return b - (1.0 - u) * (b - R_ZERO) / L


# Scoring: step (3) of the order, written before the reveal and tested only on synthetic traces. ``score`` reads both
# readers' sealed files once, checks those bytes against SEALS and builds every result from them. Amendments 2 to 4
# above record what changed after Codex's reviews of 464255d, 9962194 and f1ea102; comments cite the rule or review item
# each part applies.

READERS = ("claude", "codex")
OUT = Path("models/carbon_cycle/copse2004_scores/upstream.csv")
FIG2_FORCINGS = Path("models/carbon_cycle/digitised/copse2004_fig2_forcings.csv")
TABLE_RMS = 0.0005 / np.sqrt(3.0)  # the forcing table prints three decimals
PERIODS = {"Engebretson period": (10, 150), "Gaffin period": (160, 550)}  # the 10-Myr nodes of Q1 and Q2
Q1_WHOLE = {"Engebretson period": (1, 150), "Gaffin period": (151, 550)}  # whole Ma beside Q1 (CP-R176)
Q3_NODES = np.arange(550.0, 9.0, -10.0)  # 570 and 560 lie in the start window; 0 Ma is excluded by protocol
STARTS = {"b": 570.0, "a": 550.0}
WINDOW = 20.0
MODES = ("up", "alt", "right")
HALF_CELL = 0.5  # px: a traced line point stands for its native pixel cell (CP-R164)
BRIDGE_PX = 8.0  # px along the age axis: the widest obscured gap the Q2 sensitivity bridges (CP-R169)
COLUMN_TOL = 0.01  # px: how near a whole pixel centre a flank observation must lie to name its column (CP-R178)
BRIDGES = {"engebretson_fig5_subduction": ("obscured",), "gaffin_fig4_rate": ("obscured", "undrawn")}
NO_BRIDGE_AT = 550.0  # Ma: a gap at Gaffin's 550-Ma edge stays open (CP-R169, R178)
MAP_TOL_PX = 0.5  # px: the format check's limit on a recorded age or value against the reader's own mapping
HW_CLIP = 50.0  # Fig. 2a's printed clip, in its units of 1e-6
STROKE_KEYS = ("median_stroke_width_px_by_curve", "stroke_width_px_median", "median_stroke_width_px")
INPUTS = {"fG": "geocarb2_fig3_fG", "tri": "geocarb2_fig2_bas", "sw": "geocarb2_fig2_sw",
          "eng": "engebretson_fig5_subduction", "gaf": "gaffin_fig4_rate", "hw": "mcarthur_fig2a_halfwidth",
          "bk": "burke_fig1_line"}
OWNED = {"mc": "mcarthur_fig1_centre", "mcu": "mcarthur_fig1_upper", "mcl": "mcarthur_fig1_lower"}
UNIT = (1.0, 0.0, 0.0)


class FormatError(ValueError):
    """A sealed file the scorer cannot use. Its message names structure only, never a reading."""


def rms(x) -> float:
    x = np.asarray(x, float)
    return float(np.sqrt(np.mean(np.square(x)))) if x.size else float("nan")


def span(ages) -> str:
    """A set of ages, oldest first, as runs: "550-160 by 10; 509-1"."""
    a = np.unique(np.round(np.asarray(ages, float), 6))[::-1]
    parts, i = [], 0
    while i < a.size:
        j = i
        if i + 1 < a.size:
            step, j = a[i] - a[i + 1], i + 1
            while j + 1 < a.size and np.isclose(a[j] - a[j + 1], step):
                j += 1
        if j == i:
            parts.append(f"{a[i]:g}")
        else:
            step = a[i] - a[i + 1]
            parts.append(f"{a[i]:g}-{a[j]:g}" + ("" if np.isclose(step, 1.0) else f" by {step:g}"))
        i = j + 1
    return "; ".join(parts) or "none"


def whole(lo: int, hi: int) -> np.ndarray:
    return np.arange(float(hi), lo - 1.0, -1.0)


def nodes(lo: int, hi: int) -> np.ndarray:
    return np.arange(float(hi), lo - 1.0, -10.0)


# Each reader's documented pixel mapping (CP-R161).

@dataclass(frozen=True)
class PixelMap:
    """A reader's documented mapping from a pixel centre (x right, y down) to age and value.

    Each output is a ratio of affine forms in (1, x, y); an affine mapping has the denominator (1, 0, 0).
    """

    age_num: tuple
    age_den: tuple
    val_num: tuple
    val_den: tuple
    form: str = "affine in (1, x, y)"

    def __call__(self, x, y):
        return _ratio(self.age_num, self.age_den, x, y), _ratio(self.val_num, self.val_den, x, y)

    def jacobian(self, x, y):
        """d age/dx, d age/dy, d value/dx and d value/dy at each pixel."""
        return (*_slopes(self.age_num, self.age_den, x, y), *_slopes(self.val_num, self.val_den, x, y))


def _ratio(n, d, x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    return (n[0] + n[1] * x + n[2] * y) / (d[0] + d[1] * x + d[2] * y)


def _slopes(n, d, x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    num, den = n[0] + n[1] * x + n[2] * y, d[0] + d[1] * x + d[2] * y
    return (n[1] * den - num * d[1]) / den ** 2, (n[2] * den - num * d[2]) / den ** 2


def _numbers(values, count: int) -> tuple:
    try:
        out = tuple(float(v) for v in values)
    except (TypeError, ValueError):
        raise FormatError("a mapping parameter is not a number") from None
    if len(out) != count or not np.all(np.isfinite(out)):
        raise FormatError(f"a mapping needs {count} finite parameters here")
    return out


def decode_map(entry: dict) -> PixelMap:
    """The pixel mapping a calibration entry documents, in one of the four forms the readers declared.

    Codex (CP-R161): ``mapping.age_Ma`` and ``mapping.value``, each a numerator and a denominator ordered constant,
    x, y. Claude: ``mapping`` with q, s, a0, a1, b0, b1 (age = a0 + a1(x - qy), value = b0 + b1(y - sx)); ``mapping``
    with three-term ``age`` and ``value``; or a marker page's slopes and shears about (x_ref, y_ref), whose offsets
    come from its labelled ticks.
    """
    m = entry.get("mapping")
    if isinstance(m, dict) and isinstance(m.get("age_Ma"), dict) and isinstance(m.get("value"), dict):
        a, v = m["age_Ma"], m["value"]
        return PixelMap(_numbers(a.get("numerator"), 3), _numbers(a.get("denominator"), 3),
                        _numbers(v.get("numerator"), 3), _numbers(v.get("denominator"), 3),
                        "rational: numerator / denominator in (1, x, y)")
    if isinstance(m, dict) and all(k in m for k in ("q", "s", "a0", "a1", "b0", "b1")):
        q, s, a0, a1, b0, b1 = _numbers([m[k] for k in ("q", "s", "a0", "a1", "b0", "b1")], 6)
        return PixelMap((a0, a1, -a1 * q), UNIT, (b0, -b1 * s, b1), UNIT, "affine: u = x - q*y, v = y - s*x")
    if isinstance(m, dict) and isinstance(m.get("age"), list) and isinstance(m.get("value"), list):
        return PixelMap(_numbers(m["age"], 3), UNIT, _numbers(m["value"], 3), UNIT)
    keys = ("value_per_px", "age_per_px", "shear_h", "shear_v", "x_ref", "y_ref")
    if all(k in entry for k in keys) and entry.get("y_ticks") and entry.get("x_ticks"):
        b, d, sh, sv, xr, yr = _numbers([entry[k] for k in keys], 6)
        try:
            a = float(np.mean([float(t["label"]) - b * float(t["px"]) for t in entry["y_ticks"]]))
            c = float(np.mean([float(t["label"]) - d * float(t["px"]) for t in entry["x_ticks"]]))
        except (KeyError, TypeError, ValueError):
            raise FormatError("a marker page's ticks need a label and a px") from None
        return PixelMap((c + d * sv * yr, d, -d * sv), UNIT, (a + b * sh * xr, -b * sh, b), UNIT,
                        "affine with shear about (x_ref, y_ref), offsets from the labelled ticks")
    raise FormatError("no documented pixel mapping")


def cal_entry(cal: dict, page: str, panel: str) -> dict:
    """A page's (and panel's) calibration entry, with or without a top-level "pages" and a panel level."""
    pages = cal.get("pages") if isinstance(cal.get("pages"), dict) else cal
    e = pages.get(page) if isinstance(pages, dict) else None
    if isinstance(e, dict) and isinstance(e.get(panel), dict):
        return e[panel]
    if isinstance(e, dict) and panel == "-" and not any(k in e for k in (*MCARTHUR_PANELS, "-")):
        return e
    raise FormatError(f"no calibration entry for {page}, panel {panel}")


def stroke_of(entry: dict, curve: str) -> tuple[float | None, str]:
    """The median width of this curve's stroke, else its panel's, and the key it came from (CP-R162)."""
    for key in STROKE_KEYS:
        v, name = entry.get(key), key
        if isinstance(v, dict):
            v, name = v.get(curve), f"{key}[{curve}]"
        if isinstance(v, (int, float)) and not isinstance(v, bool) and np.isfinite(v) and v > 0:
            return float(v), name
    return None, "none stated: the 2-px base"


def allowance(marker: bool, obstructed, stroke: float | None) -> np.ndarray:
    """The vertical allowance in px: markers 2, lines the larger of 2 and half the stroke; 1 more if obstructed."""
    base = 2.0 if marker or stroke is None else max(2.0, stroke / 2.0)
    return np.where(np.asarray(obstructed, bool), base + 1.0, base)


# A reader's curves (CP-R164, R177, R181, R182).

@dataclass(frozen=True, eq=False)
class Series:
    """One reader's curve in one panel.

    Each point keeps its recorded pixel, its age (a marker's nominal node), its value, its vertical allowances up and
    down in px, the read interval it belongs to (``seg``) and half its native pixel along the age axis in Ma
    (``half``). ``iv`` holds each read interval's declared bounds. A line is linear between the points of one interval
    and held over the half-pixel cells of its outermost points, always inside the interval as declared, moved or not
    (CP-R177). A marker is linear only between adjacent nodes whose markers are both present. ``fills`` names the pairs
    of observations whose hole the Q2 sensitivity bridges, read only where the literal line is unsupported and never at
    NO_BRIDGE_AT, moved or not (CP-R182, R195). ``young`` and ``old`` are a line's drawn endpoints, and ``anchor`` the
    points and weights that give its ordinate at ``young`` on the recorded trace; a movement carries those points
    (CP-R181, R190).
    """

    x: np.ndarray
    y: np.ndarray
    age: np.ndarray
    value: np.ndarray
    allow: np.ndarray
    down: np.ndarray
    seg: np.ndarray
    iv: np.ndarray
    half: np.ndarray
    pmap: PixelMap
    marker: bool
    fills: tuple = ()
    young: float = float("nan")
    old: float = float("nan")
    anchor: tuple | None = None

    @cached_property
    def table(self):
        """A marker curve's ages (duplicates averaged) and values. A line's read intervals with support, youngest
        first, each as (from, to, unique ages, values, its points' indices in age order)."""
        if self.marker:
            order = np.argsort(self.age, kind="stable")
            u, start, count = np.unique(self.age[order], return_index=True, return_counts=True)
            return u, (np.add.reduceat(self.value[order], start) / count if u.size else u)
        rows = []
        for k in np.unique(self.seg):
            idx = np.flatnonzero(self.seg == k)
            idx = idx[np.argsort(self.age[idx], kind="stable")]
            a = self.age[idx]
            u, start, count = np.unique(a, return_index=True, return_counts=True)
            lo = max(self.iv[k, 0], u[0] - self.half[idx][a == u[0]].max())
            hi = min(self.iv[k, 1], u[-1] + self.half[idx][a == u[-1]].max())
            if lo <= hi:
                rows.append((lo, hi, u, np.add.reduceat(self.value[idx], start) / count, idx))
        return sorted(rows, key=lambda r: r[0])

    @cached_property
    def _lines(self):
        rows = self.table
        lo, hi = np.array([r[0] for r in rows]), np.array([r[1] for r in rows])
        first, last = np.array([r[2][0] for r in rows]), np.array([r[2][-1] for r in rows])
        a = np.concatenate([r[2] for r in rows]) if rows else np.zeros(0)
        v = np.concatenate([r[3] for r in rows]) if rows else np.zeros(0)
        return lo, hi, first, last, a, v, all(p[2][-1] < q[2][0] for p, q in pairwise(rows))

    def at(self, t) -> np.ndarray:
        t = np.atleast_1d(np.asarray(t, float))
        out = np.full(t.shape, np.nan)
        if self.marker:
            u, v = self.table
            if not u.size:
                return out
            j = np.clip(np.searchsorted(u, t), 0, u.size - 1)
            exact = np.abs(u[j] - t) < 1e-9
            out[exact] = v[j[exact]]
            if u.size > 1:
                k = np.clip(np.searchsorted(u, t), 1, u.size - 1)
                inner = ~exact & (t > u[k - 1]) & (t < u[k]) & (u[k] - u[k - 1] <= 10.0 + 1e-9)
                out[inner] = np.interp(t[inner], u, v)
            return out
        lo, hi, first, last, a, v, ordered = self._lines
        if lo.size:
            k = np.searchsorted(lo, t, side="right") - 1
            ok = k >= 0
            ok[ok] = t[ok] <= hi[k[ok]]
            if ordered:  # every interval's ages lie apart from the next one's: one interpolation serves all
                out[ok] = np.interp(np.clip(t[ok], first[k[ok]], last[k[ok]]), a, v)
            else:
                for j in np.unique(k[ok]):
                    m = ok & (k == j)
                    out[m] = np.interp(np.clip(t[m], first[j], last[j]), self.table[j][2], self.table[j][3])
        for i0, i1 in self.fills:
            a0, a1 = self.age[i0], self.age[i1]
            m = np.isnan(out) & (t >= a0) & (t <= a1) & (np.abs(t - NO_BRIDGE_AT) > 1e-9)
            if a1 > a0 and m.any():
                out[m] = self.value[i0] + (t[m] - a0) * (self.value[i1] - self.value[i0]) / (a1 - a0)
        return out

    def weights(self, t: float) -> tuple | None:
        """The recorded points and weights whose values give this line's ordinate at t, or None where the line does
        not support t (CP-R181). Points tied at one age share its weight."""
        if self.marker or not self.table:
            return None
        lo, hi = self._lines[:2]
        k = int(np.searchsorted(lo, t, side="right")) - 1
        if k < 0 or t > hi[k]:
            return None
        _, _, u, _, idx = self.table[k]
        tc = min(max(float(t), float(u[0])), float(u[-1]))
        j = int(np.searchsorted(u, tc, side="right")) - 1
        parts = ([(j, 1.0)] if u[j] == tc or j == u.size - 1 else
                 [(j, (u[j + 1] - tc) / (u[j + 1] - u[j])), (j + 1, (tc - u[j]) / (u[j + 1] - u[j]))])
        a = self.age[idx]
        pts = [idx[a == u[g]] for g, _ in parts]
        return (np.concatenate(pts), np.concatenate([np.full(p.size, w / p.size) for p, (_, w) in zip(pts, parts,
                                                                                                         strict=True)]))

    def shift(self, dx, dy) -> Series:
        """The points moved by (dx, dy) px and carried through the reader's own mapping; a marker keeps its node."""
        dx, dy = np.broadcast_to(dx, self.x.shape), np.broadcast_to(dy, self.y.shape)
        a0, v0 = self.pmap(self.x, self.y)
        a1, v1 = self.pmap(self.x + dx, self.y + dy)
        age = self.age if self.marker else self.age + (a1 - a0)
        return replace(self, x=self.x + dx, y=self.y + dy, age=age, value=self.value + (v1 - v0))

    def moved(self, mode: str) -> Series:
        """The floor's movements: every point up by its allowance; successive points, youngest first, up and down
        by their allowances in each direction; or every point 1 px to the right."""
        if mode == "up":
            return self.shift(0.0, -self.allow)
        if mode == "alt":
            rank = np.argsort(np.argsort(self.age, kind="stable"), kind="stable")
            return self.shift(0.0, np.where(rank % 2 == 0, -self.allow, self.down))
        if mode == "right":
            return self.shift(1.0, 0.0)
        raise ValueError(f"no movement {mode!r}")


def empty(marker: bool) -> Series:
    """A curve with no point in read coverage: unsupported at every age."""
    z = np.zeros(0)
    return Series(z, z, z, z, z, z, np.zeros(0, int), np.zeros((0, 2)), z, PixelMap(UNIT, UNIT, UNIT, UNIT), marker)


def ordinate(s: Series, fixed: tuple | None) -> float:
    """A line's ordinate from points fixed on its recorded trace, as this series, moved or not, carries them."""
    if fixed is None:
        return float("nan")
    idx, w = fixed
    return float(np.dot(w, s.value[idx]))


def denominator(s: Series) -> float:
    """A rate at its youngest drawn age, from the points fixed there on the recorded trace (CP-R181)."""
    return ordinate(s, s.anchor)


def centre_today(i: dict) -> float:
    """McArthur's traced 0-Ma centre: panel a's ordinate at 0 Ma from the points fixed on the recorded trace, which
    every movement carries (CP-R181); unavailable where the recorded trace does not support 0 Ma."""
    mc = i["mc"]
    if not isinstance(mc, Owned) or mc.zero is None or "a" not in mc.panels:
        return float("nan")
    return ordinate(mc.panels["a"], mc.zero)


@dataclass(frozen=True, eq=False)
class Owned:
    """McArthur's Fig. 1 read at whole Ma from each age's owning panel (MCARTHUR_PANELS). ``zero`` holds the points
    and weights that give panel a's ordinate at 0 Ma on the recorded trace, where it supports 0 Ma (CP-R181)."""

    panels: dict
    zero: tuple | None = None

    @classmethod
    def of(cls, panels: dict) -> Owned:
        a = panels.get("a")
        return cls(panels, None if a is None else a.weights(0.0))

    def at(self, t) -> np.ndarray:
        t = np.atleast_1d(np.asarray(t, float))
        out = np.full(t.shape, np.nan)
        rounded = np.round(t)
        for p, (lo, hi) in MCARTHUR_PANELS.items():
            sel = (rounded >= lo) & (rounded <= hi)
            if p in self.panels and sel.any():
                out[sel] = self.panels[p].at(t[sel])
        return out

    def moved(self, mode: str) -> Owned:
        return replace(self, panels={p: s.moved(mode) for p, s in self.panels.items()})


def _reads(ivs: list) -> list[list[float]]:
    """A curve's read intervals, touching ones merged, youngest first."""
    out: list[list[float]] = []
    for lo, hi, status in sorted(ivs):
        if status != "read":
            continue
        if out and lo <= out[-1][1] + 1e-6:
            out[-1][1] = max(out[-1][1], hi)
        else:
            out.append([lo, hi])
    return out


def flank_columns(pmap: PixelMap, x, y) -> int | None:
    """How many native columns apart two flank observations lie (rows, where age runs down the page), if both sit on
    whole pixel centres, within COLUMN_TOL inclusive whatever the column's number; otherwise their columns cannot be
    identified (CP-R178, R192)."""
    dadx, dady = (float(np.mean(np.abs(v))) for v in pmap.jacobian(x, y)[:2])
    c = np.asarray(x if dadx >= dady else y, float)
    if np.any(np.abs(c - np.round(c)) > COLUMN_TOL + 1e-9):
        return None
    return int(abs(round(float(c[1])) - round(float(c[0]))))


def build(pmap: PixelMap, x, y, age, value, allow, ivs: list, marker: bool = False,
          bridge=None, down=None) -> tuple[Series, dict]:
    """A Series as the loader builds it, from one curve's points and its coverage intervals (lo, hi, status).

    A point belongs to the read interval its age (a marker's node) lies in. A line's point outside every interval
    belongs to the nearest one if it lies within half a native pixel of it, and shapes the line only inside that
    interval (CP-R177). A point as near one interval as another is ambiguous; it and every other point outside are
    left out and counted. ``bridge`` names the gap statuses the Q2 sensitivity may bridge (CP-R169, R178): an obscured
    gap whose flank observations lie at most BRIDGE_PX apart along the age axis, and on Gaffin's curve an undrawn one
    whose flanks sit on native columns two apart, one column missing; never a gap at NO_BRIDGE_AT. A line's drawn
    endpoints are its youngest and oldest points where they lie inside their read intervals, and otherwise the first
    and last ages that interval and the points' pixel cells jointly support (CP-R190).
    """
    x, y, age = (np.atleast_1d(np.asarray(v, float)) for v in (x, y, age))
    value, allow = (np.broadcast_to(np.asarray(v, float), x.shape).astype(float) for v in (value, allow))
    down = allow.copy() if down is None else np.broadcast_to(np.asarray(down, float), x.shape).astype(float)
    ax = np.abs(pmap.jacobian(x, y)[0])
    half = np.zeros(x.shape) if marker else HALF_CELL * ax
    reads = _reads(ivs)
    seg, tied = np.full(x.shape, -1), np.zeros(x.shape, bool)
    if reads:
        lo, hi = (np.array([r[j] for r in reads])[:, None] for j in (0, 1))
        dist = np.where(age < lo, lo - age, np.where(age > hi, age - hi, 0.0))
        near = np.argmin(dist, axis=0)
        best = dist[near, np.arange(age.size)]
        close = best <= half + 1e-9
        tied = close & (best > 0.0) & ((np.abs(dist - best) <= 1e-9).sum(axis=0) > 1)
        seg = np.where(close & ~tied, near, -1)
    inside = seg >= 0
    x, y, age, value, allow, down, half, ax, seg = (
        v[inside] for v in (x, y, age, value, allow, down, half, ax, seg))
    iv = np.array(reads, float).reshape(-1, 2)
    gaps, fills = [], []
    if bridge and not marker:
        present = sorted(set(seg.tolist()))
        for k0, k1 in pairwise(present):
            if k1 != k0 + 1:
                continue
            g0, g1 = reads[k0][1], reads[k1][0]
            statuses = sorted({st for lo_, hi_, st in ivs if st != "read" and lo_ >= g0 - 1e-6 and hi_ <= g1 + 1e-6})
            m0, m1 = np.flatnonzero(seg == k0), np.flatnonzero(seg == k1)
            i0, i1 = int(m0[np.argmax(age[m0])]), int(m1[np.argmin(age[m1])])
            status = "+".join(statuses) or "none"
            g = {"from": float(age[i0]), "to": float(age[i1]), "status": status, "columns": None,
                 "width_px": float((age[i1] - age[i0]) / ((ax[i0] + ax[i1]) / 2.0))}
            if len(statuses) != 1 or status not in bridge:
                why = "its status is not bridged"
            elif min(g0, age[i0]) <= NO_BRIDGE_AT <= max(g1, age[i1]):
                why = f"it lies at {NO_BRIDGE_AT:g} Ma"
            elif status == "obscured":
                why = "" if g["width_px"] <= BRIDGE_PX + 1e-9 else f"wider than {BRIDGE_PX:g} px"
            else:
                g["columns"] = flank_columns(pmap, x[[i0, i1]], y[[i0, i1]])
                why = ("" if g["columns"] == 2 else "its flank columns cannot be identified" if g["columns"] is None
                       else f"{g['columns'] - 1} columns are missing, not one")
            gaps.append(g | {"bridged": not why, "why": why})
            if not why:
                fills.append((i0, i1))
    s = Series(x, y, age, value, allow, down, seg, iv, half, pmap, marker, tuple(fills))
    if not marker and s.table:
        (lo0, _, u0, _, j0), (_, hi1, u1, _, j1) = s.table[0], s.table[-1]
        k0, k1 = int(seg[j0[0]]), int(seg[j1[0]])
        young = float(u0[0]) if iv[k0, 0] <= u0[0] <= iv[k0, 1] else float(lo0)
        old = float(u1[-1]) if iv[k1, 0] <= u1[-1] <= iv[k1, 1] else float(hi1)
        s = replace(s, young=young, old=old, anchor=s.weights(young))
    dvdy = np.abs(pmap.jacobian(x, y)[3])
    info = {"form": pmap.form, "points": int(inside.sum()), "outside": int((~inside & ~tied).sum()),
            "ambiguous": int(tied.sum()), "runs": int(np.unique(seg).size),
            "ma_per_px": float(np.median(ax)) if ax.size else float("nan"),
            "value_per_px": float(np.median(dvdy)) if dvdy.size else float("nan"), "gaps": gaps}
    return s, info


def _parse(files: dict) -> tuple[list, list, dict, tuple, tuple]:
    def table(name):
        reader = csv.DictReader(io.StringIO(files[name].decode("utf-8")))
        return tuple(reader.fieldnames or ()), list(reader)

    pcols, rows = table("points.csv")
    ccols, cov = table("coverage.csv")
    cal = json.loads(files["calibration.json"].decode("utf-8"))
    if not isinstance(cal, dict):
        raise FormatError("calibration.json is not an object")
    return rows, cov, cal, pcols, ccols


def load(files: dict, bridge: bool = False) -> tuple[dict, list[dict]]:
    """One reader's three files, as bytes, to Series by curve and panel, and what each used.

    ``bridge`` gives Gaffin's and Engebretson's rate curves the Q2 sensitivity's bridges (CP-R169, R178).
    """
    rows, cov, cal, _, _ = _parse(files)
    ivs: dict = {}
    for c in cov:
        a, b = float(c["from_Ma"]), float(c["to_Ma"])
        ivs.setdefault((c["curve"], c["panel"]), []).append((min(a, b), max(a, b), c["status"]))
    groups: dict = {}
    for r in rows:
        groups.setdefault((r["curve"], r["panel"]), []).append(r)
    out: dict = {}
    meta = []
    for (curve, panel), rs in sorted(groups.items()):
        marker = CURVES[curve].kind == "markers"
        entry = cal_entry(cal, CURVES[curve].page, panel)
        pmap = decode_map(entry)
        stroke, source = (None, "markers: the 2-px base") if marker else stroke_of(entry, curve)
        x, y, age, value = (np.array([float(r[k]) for r in rs]) for k in ("x_px", "y_px", "age_Ma", "value"))
        if marker:
            age = np.array([float(r["node_Ma"]) for r in rs])
        allow = allowance(marker, [r["flag"] == "obstructed" for r in rs], stroke)
        s, info = build(pmap, x, y, age, value, allow, ivs.get((curve, panel), []), marker,
                        BRIDGES.get(curve) if bridge else None)
        out.setdefault(curve, {})[panel] = s
        meta.append({"curve": curve, "panel": panel, "stroke": stroke, "stroke_source": source,
                     "allow_px": float(np.median(allow)), **info})
    return out, meta


def repeat_spread(panels: dict) -> tuple[float | None, int]:
    """The RMS of the non-owning panel's trace minus the owner's at the whole Ma of the two overlaps (CP-R153), and
    how many overlap ages both panels read. With none there is no estimate (CP-R163)."""
    diffs = [np.zeros(0)]
    for owner, other, ages in (("b", "c", whole(60, 70)), ("d", "e", whole(200, 210))):
        if owner in panels and other in panels:
            d = panels[other].at(ages) - panels[owner].at(ages)
            diffs.append(d[np.isfinite(d)])
    d = np.concatenate(diffs)
    return (rms(d) if d.size else None), int(d.size)


def spread_px(pmap: PixelMap, x, y, spread: float) -> tuple[np.ndarray, np.ndarray]:
    """The vertical moves, up and down in px, that change each point's value by exactly ``spread`` through the
    reader's own mapping (CP-R183). At fixed x the value is (A + n2 y) / (B + d2 y), so a move d changes it by c
    where d = c (B + d2 y) / (n2 - (V + c) d2)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    if not spread > 0.0:
        return np.zeros(x.shape), np.zeros(x.shape)
    n, dd = pmap.val_num, pmap.val_den
    den = dd[0] + dd[1] * x + dd[2] * y
    v = (n[0] + n[1] * x + n[2] * y) / den
    with np.errstate(divide="ignore", invalid="ignore"):
        moves = [c * den / (n[2] - (v + c) * dd[2]) for c in (spread, -spread)]
    lo, hi = np.minimum(*moves), np.maximum(*moves)
    if not (np.all(np.isfinite(lo)) and np.all(np.isfinite(hi))):  # CP-R197: at an asymptote of the value map
        raise FormatError("a McArthur value mapping cannot attain the repeat spread: no finite move changes a value "
                          "by it")
    if not (np.all(lo < 0.0) and np.all(hi > 0.0)):
        raise FormatError("a McArthur value mapping is not monotonic in y over the repeat spread")
    return -lo, hi


def inputs(raw: dict) -> tuple[dict, tuple]:
    """One reader's chain inputs. Where its repeat spread moves a McArthur Fig. 1 point's value further than its
    vertical allowance does, the move that changes the value by exactly the spread replaces it, up and down
    separately, through the reader's own mapping (CP-R183)."""
    spread, n = repeat_spread(raw.get(OWNED["mc"], {}))

    def raised(s: Series) -> Series:
        if spread is None or not s.x.size:
            return s
        up_px, down_px = spread_px(s.pmap, s.x, s.y, spread)
        return replace(s, allow=np.maximum(s.allow, up_px), down=np.maximum(s.down, down_px))

    inp = {k: raw[c]["-"] if "-" in raw.get(c, {}) else empty(CURVES[c].kind == "markers") for k, c in INPUTS.items()}
    inp |= {k: Owned.of({p: raised(s) for p, s in raw.get(c, {}).items()}) for k, c in OWNED.items()}
    return inp, (spread, n)


def table_fn(tab: dict, key: str) -> Callable:
    """COPSE's forcing table at any age within 550-0 Ma; its 600-Ma row, the held spin-up value, is not used."""
    age, val = np.asarray(tab["age"], float), np.asarray(tab[key], float)
    keep = age <= 550.0
    order = np.argsort(age[keep])
    a, v = age[keep][order], val[keep][order]
    return lambda t: np.interp(np.asarray(t, float), a, v)


def fig2_fn(path: Path, key: str) -> Callable:
    """COPSE's Fig. 2 forcing as traced before (digitised/copse2004_fig2_forcings.csv)."""
    with open(path, newline="") as fh:
        rows = [r for r in csv.DictReader(fh) if r["curve"] == key]
    a = np.array([float(r["age_Ma"]) for r in rows])
    v = np.array([float(r["value"]) for r in rows])
    order = np.argsort(a)
    a, v = a[order], v[order]
    return lambda t: np.where((np.asarray(t, float) >= a[0]) & (np.asarray(t, float) <= a[-1]),
                              np.interp(np.asarray(t, float), a, v), np.nan)


# Comparisons, their precision and their grades (CP-R155, R156, R159, R160, R163).

@dataclass(frozen=True, eq=False)
class Comp:
    """One comparison: a residual series, target minus prediction, on fixed ages. Comparisons sharing a group are
    one verdict's primary or candidates and its controls."""

    question: str
    period: str
    case: str
    uses: tuple
    ages: np.ndarray
    fn: Callable
    rounding: float = 0.0
    role: str = "primary"
    group: str = ""

    @property
    def key(self) -> tuple:
        return self.question, self.period, self.case


def grade(r: float, p: float) -> str:
    if not (np.isfinite(r) and np.isfinite(p)):
        return "unscorable"
    return "consistent" if r <= 2 * p else "departs" if r > 4 * p else "unresolved"


def joint(grades: dict) -> str:
    """The two readers' grades: the same grade stands; different grades are unresolved."""
    g = set(grades.values())
    return g.pop() if len(g) == 1 else "unresolved"


def run(comp: Comp, readers: dict) -> dict:
    """Every residual a comparison needs, on its own ages: each reader's chain, each traced input moved three ways,
    and each input swapped between the two readers."""

    def res(inp):
        return np.broadcast_to(np.asarray(comp.fn(inp), float), comp.ages.shape).astype(float)

    names = list(readers)
    base = {k: res(readers[k]) for k in names}
    moved = {k: {(n, m): res(readers[k] | {n: readers[k][n].moved(m)}) for n in comp.uses for m in MODES}
             for k in names}
    swapped = {}
    if len(names) == 2:
        a, b = names
        swapped = {n: (res(readers[a] | {n: readers[b][n]}), res(readers[b] | {n: readers[a][n]})) for n in comp.uses}
    return {"comp": comp, "base": base, "moved": moved, "swapped": swapped}


def summarise(rn: dict, keep=None) -> dict:
    """S, F, P and the grades on one stated set of ages (CP-R155, R163).

    The set is the ages in ``keep`` (all by default) where both readers' chains are supported and stay supported
    under every movement of every input. An age a movement leaves unsupported is dropped from every term and listed.
    """
    comp = rn["comp"]
    names = list(rn["base"])
    want = np.ones(comp.ages.shape, bool) if keep is None else np.asarray(keep, bool)
    have = want & np.logical_and.reduce([np.isfinite(r) for r in rn["base"].values()])
    used = have.copy()
    for k in names:
        for r in rn["moved"][k].values():
            used &= np.isfinite(r)
    ev = {"comp": comp, "used": used, "grid": int(want.sum()), "n": int(used.sum()),
          "without": int((want & ~have).sum()),
          "lost": comp.ages[have & ~used], "stats": {}, "grades": {}, "grade": "unscorable", "P": float("nan"),
          "S": float("nan"), "F": {}, "F_parts": {}, "S_parts": {}}
    if not used.any():
        return ev
    base = {k: r[used] for k, r in rn["base"].items()}
    s = rms(base[names[0]] - base[names[-1]])
    f_parts = {}
    for k in names:
        parts = {}
        for n in comp.uses:
            change = {m: rms(rn["moved"][k][(n, m)][used] - base[k]) for m in MODES}
            parts[n] = float(np.hypot(max(change["up"], change["alt"]), change["right"]))
        f_parts[k] = parts
    f = {k: float(np.sqrt(comp.rounding ** 2 + sum(v ** 2 for v in parts.values()))) for k, parts in f_parts.items()}
    p = max(*f.values(), s)
    stats = {}
    for k in names:
        r = base[k]
        i = int(np.argmax(np.abs(r)))
        stats[k] = {"rms": rms(r), "mean": float(np.mean(r)), "largest": float(r[i]), "at": float(comp.ages[used][i])}
    s_parts = {}
    if len(names) == 2:
        a, b = names
        for n, (ab, ba) in rn["swapped"].items():
            ab, ba = ab[used], ba[used]
            ok = np.isfinite(ab) & np.isfinite(ba)
            if ok.any():
                s_parts[n] = {"ab": rms(ab[ok] - base[a][ok]), "ba": rms(ba[ok] - base[b][ok]),
                              "closer_ab": rms(ab[ok] - base[b][ok]), "closer_ba": rms(ba[ok] - base[a][ok]),
                              "s": rms(base[a][ok] - base[b][ok]), "n": int(ok.sum())}
    grades = {k: grade(stats[k]["rms"], p) for k in names}
    return ev | {"S": s, "F": f, "F_parts": f_parts, "S_parts": s_parts, "P": p, "stats": stats, "grades": grades,
                 "grade": joint(grades)}


def discriminate(rp: dict, rc: dict, fp: dict, fc: dict) -> dict:
    """A primary against one control on the ages both grade for both readers (CP-R159), each graded against its own
    P there (CP-R160). The control's grade against the primary's P measures power and decides nothing."""
    ages = np.intersect1d(rp["comp"].ages[fp["used"]], rc["comp"].ages[fc["used"]])
    sp = summarise(rp, np.isin(rp["comp"].ages, ages))
    sc = summarise(rc, np.isin(rc["comp"].ages, ages))
    power = (joint({k: grade(s["rms"], sp["P"]) for k, s in sc["stats"].items()})
             if sc["stats"] and sp["stats"] else "unscorable")
    ok = bool(ages.size) and sp["grade"] == "consistent" and sc["grade"] == "departs"
    return {"ages": ages, "primary": sp, "control": sc, "power": power, "ok": ok}


# The questions.

def en(i: dict, t) -> np.ndarray:
    """Engebretson's rate over his rate at his youngest drawn age, from the points fixed there (CP-R164, R181)."""
    return i["eng"].at(t) / denominator(i["eng"])


def gn(i: dict, t) -> np.ndarray:
    return i["gaf"].at(t) / GAFFIN_MODERN


def q1(tab: dict, fig2_d: Callable | None) -> list[Comp]:
    """Q1: D against f_G at Fig. 3's nodes; 0 Ma is excluded, both being 1 by definition."""
    D = table_fn(tab, "D")
    comps = []
    for period, (lo, hi) in PERIODS.items():
        n, w, g = nodes(lo, hi), whole(*Q1_WHOLE[period]), f"Q1 {period}"
        comps += [Comp("Q1", period, "table D minus f_G", ("fG",), n, lambda i, n=n: D(n) - i["fG"].at(n), TABLE_RMS,
                       "primary", g),
                  Comp("Q1", period, "control: 1 minus f_G", ("fG",), n, lambda i, n=n: 1.0 - i["fG"].at(n),
                       role="control", group=g),
                  Comp("Q1", period, f"beside: whole Ma {span(w)}, f_G linear between nodes", ("fG",), w,
                       lambda i, w=w: D(w) - i["fG"].at(w), TABLE_RMS, "beside")]
        if fig2_d is not None:
            comps.append(Comp("Q1", period, "beside: COPSE's Fig. 2 D minus f_G", ("fG",), n,
                              lambda i, n=n: fig2_d(n) - i["fG"].at(n), role="beside"))
    return comps


def q2_grids(readers: dict) -> dict:
    """Q2's Engebretson nodes, from 150 Ma to the youngest node no younger than every reader's youngest drawn age, and
    the old-period overlap, from 160 Ma to the oldest node no older than every reader's oldest drawn age (CP-R186). A
    reader without the curve leaves both empty, and an empty grid discriminates nothing."""
    young = np.array([i["eng"].young for i in readers.values()])
    old = np.array([i["eng"].old for i in readers.values()])
    ne, nx = nodes(0, 150), nodes(160, 550)
    full = young.size and np.all(np.isfinite(young)) and np.all(np.isfinite(old))
    return {"eng": ne[ne >= young.max() - 1e-9] if full else ne[:0],
            "overlap": nx[nx <= old.min() + 1e-9] if full else nx[:0]}


def q2(tab: dict, grids: dict) -> list[Comp]:
    """Q2: f_G and D against Engebretson / his youngest drawn rate and Gaffin / 3.0, with controls (CP-R154), on the
    grids ``q2_grids`` builds from both readers' drawn endpoints (CP-R186)."""
    D = table_fn(tab, "D")
    ne, ng, nx = grids["eng"], nodes(160, 550), grids["overlap"]
    comps = []
    for tname, T, tuses, rnd in (("f_G", lambda i, t: i["fG"].at(t), ("fG",), 0.0),
                                 ("table D", lambda i, t: D(t), (), TABLE_RMS)):
        e, g = "Engebretson period", "Gaffin period"
        ge, gg = f"Q2 {e} {tname}", f"Q2 {g} {tname}"
        comps += [
            Comp("Q2", e, f"{tname} minus Engebretson / its youngest drawn rate", (*tuses, "eng"), ne,
                 lambda i, T=T: T(i, ne) - en(i, ne), rnd, "primary", ge),
            Comp("Q2", e, f"control: {tname} minus Gaffin / 3.0", (*tuses, "gaf"), ne,
                 lambda i, T=T: T(i, ne) - gn(i, ne), rnd, "control", ge),
            Comp("Q2", e, f"control: {tname} minus 1", tuses, ne, lambda i, T=T: T(i, ne) - 1.0, rnd, "control", ge),
            Comp("Q2", g, f"{tname} minus Gaffin / 3.0", (*tuses, "gaf"), ng, lambda i, T=T: T(i, ng) - gn(i, ng),
                 rnd, "primary", gg),
            Comp("Q2", g, f"control: {tname} minus Engebretson / its youngest drawn rate", (*tuses, "eng"), nx,
                 lambda i, T=T: T(i, nx) - en(i, nx), rnd, "control", gg),
            Comp("Q2", g, f"control: {tname} minus 1", tuses, ng, lambda i, T=T: T(i, ng) - 1.0, rnd, "control", gg),
            Comp("Q2", g, f"beside: {tname} minus Gaffin / his youngest traced value", (*tuses, "gaf"), ng,
                 lambda i, T=T: T(i, ng) - i["gaf"].at(ng) / denominator(i["gaf"]), rnd, "beside"),
            Comp("Q2", g, f"beside D1(b): {tname} minus Gaffin scaled to meet Engebretson at 150 Ma",
                 (*tuses, "eng", "gaf"), ng,
                 lambda i, T=T: T(i, ng) - gn(i, ng) * en(i, [150.0])[0] / gn(i, [150.0])[0], rnd, "beside")]
    return comps


@lru_cache(maxsize=2048)
def _integrated(age: tuple, f: tuple, reading: str, m0: float, start: float | None):
    return anchored(np.array(age), np.array(f), reading, m0, start)


def b_curve(i: dict, u2: str, reading: str, m0: float, tab: dict, start: float | None = None):
    """B under U2(b) (Fig. 3's f_G) or U2(a) (COPSE's D) and a U1 reading, as a function of age, and its R_riv.

    Under U2(b), B at an age needs every f_G node from 570 Ma down to the node at or below that age; U1(c) and (d)
    need all 58 (CP-R166). B is unsupported elsewhere, and never held beyond the integrated range.
    """
    def none(t):
        return np.full(np.atleast_1d(np.asarray(t, float)).shape, np.nan)

    if u2 == "b":
        grid = np.array(NODES, float)
        f = i["fG"].at(grid)
        have = np.isfinite(f)
        if not have[0] or (reading in "cd" and not have.all()):
            return none, float("nan")
        young = 0.0 if have.all() else float(grid[np.argmin(have)] + 10.0)
        a, f = grid[have], f[have]
    else:
        a = np.arange(550.0, -1.0, -1.0)
        f, young = table_fn(tab, "D")(a), 0.0
    if start is not None and not np.isfinite(start):
        return none, float("nan")
    ages, b, r = _integrated(tuple(a), tuple(f), reading, float(m0), None if start is None else float(start))
    old = float(ages[0])

    def fn(t):
        t = np.atleast_1d(np.asarray(t, float))
        return np.where((t >= young - 1e-9) & (t <= old + 1e-9), np.interp(t, ages[::-1], b[::-1]), np.nan)

    return fn, r


def q3(tab: dict) -> list[Comp]:
    """Q3: GEOCARB II's baseline B against Fig. 2's triangles at the nodes 550-10 Ma (CP-R149, R150, R156)."""
    n, na = Q3_NODES, nodes(10, 530)
    per = "550-10 Ma"
    comps = [Comp("Q3", per, f"triangles minus B, U2(b), U1({rd})", ("fG", "tri"), n,
                  lambda i, rd=rd: i["tri"].at(n) - b_curve(i, "b", rd, BURKE_MODERN, tab)[0](n), role="candidate")
             for rd in "bcd"]
    comps.append(Comp("Q3", per, "triangles minus B, U2(b), U1(a), unanchored", ("fG", "tri"), n,
                      lambda i: i["tri"].at(n) - b_curve(i, "b", "a", BURKE_MODERN, tab)[0](n), role="reference"))
    for rd in "bcd":
        comps += [
            Comp("Q3", per, f"beside: m0 from Berner's 0-Ma circle, U2(b), U1({rd})", ("fG", "tri", "sw"), n,
                 lambda i, rd=rd: i["tri"].at(n) - b_curve(i, "b", rd, float(i["sw"].at(0.0)[0]), tab)[0](n),
                 role="beside"),
            Comp("Q3", per, f"beside: B(570) at Berner's oldest triangle, U2(b), U1({rd})", ("fG", "tri"), n,
                 lambda i, rd=rd: i["tri"].at(n) - b_curve(i, "b", rd, BURKE_MODERN, tab,
                                                           float(i["tri"].at(570.0)[0]))[0](n), role="beside"),
            Comp("Q3", "530-10 Ma", f"beside: U2(a), conditional on COPSE's D, U1({rd})", ("tri",), na,
                 lambda i, rd=rd: i["tri"].at(na) - b_curve(i, "a", rd, BURKE_MODERN, tab)[0](na), role="beside")]
    return comps


def m_curve(i: dict, t, common: bool = False) -> np.ndarray:
    """R_ocm at whole Ma: McArthur's centre through 509 Ma, Burke's line from 510 Ma (CP-R151, R152)."""
    t = np.asarray(t, float)
    return np.where(t <= 509.0, i["mc"].at(t), i["bk"].at(t) + (SRM987_SHIFT if common else 0.0))


def burke_support(readers: dict) -> dict:
    """Burke's line at whole Ma 510-550: the ages both readers' traces support, the oldest of them, the interior holes
    and the older blank tail (CP-R165)."""
    t = whole(510, 550)
    ok = np.logical_and.reduce([np.isfinite(i["bk"].at(t)) for i in readers.values()])
    common = t[ok]
    oldest = float(common.max()) if common.size else None
    if oldest is None:
        return {"common": common, "oldest": None, "holes": t[:0], "tail": t}
    return {"common": common, "oldest": oldest, "holes": t[(t <= oldest) & ~ok], "tail": t[t > oldest]}


def q4_periods(burke: dict, u2: str) -> dict:
    top = -1.0 if burke["oldest"] is None else min(burke["oldest"], STARTS[u2] - WINDOW)
    return {"McArthur period": whole(1, 509),
            "Burke period": np.arange(top, 509.0, -1.0) if top >= 510.0 else np.zeros(0)}


def q4(tab: dict, burke: dict, carried: list[str], fig2_u: Callable | None, q3_fail: bool) -> list[Comp]:
    """Q4: COPSE's table U against eq. 16 with B re-anchored to McArthur's 0.709175 (CP-R150, R156, R157), with
    every sensitivity for every carried anchor (CP-R173)."""
    U = table_fn(tab, "U")
    m0 = MCARTHUR_MODERN
    comps = []
    for u2 in ("b", "a") if carried else ():
        traced = ("fG",) if u2 == "b" else ()
        for per, t in q4_periods(burke, u2).items():
            grp = f"Q4 {per} U2({u2})"
            for rd in carried:
                comps.append(Comp("Q4", per, f"table U minus f_R, U2({u2}), U1({rd})", ("mc", "bk", *traced), t,
                                  lambda i, t=t, u2=u2, rd=rd: U(t) - uplift(b_curve(i, u2, rd, m0, tab)[0](t),
                                                                              m_curve(i, t)), TABLE_RMS, "candidate",
                                  grp))
                if per == "Burke period":
                    comps.append(Comp("Q4", per, f"beside: Burke on the common reference, U2({u2}), U1({rd})",
                                      ("mc", "bk", *traced), t,
                                      lambda i, t=t, u2=u2, rd=rd: U(t) - uplift(
                                          b_curve(i, u2, rd, m0, tab)[0](t), m_curve(i, t, common=True)),
                                      TABLE_RMS, "beside"))
            comps += [Comp("Q4", per, f"control U2({u2}): B held at m0", ("mc", "bk"), t,
                           lambda i, t=t: U(t) - uplift(m0, m_curve(i, t)), TABLE_RMS, "control", grp),
                      Comp("Q4", per, f"control U2({u2}): U = 1", (), t, lambda i, t=t: U(t) - 1.0, TABLE_RMS,
                           "control", grp)]
            if per == "Burke period":  # CP-R188: the control the common-reference verdict needs
                comps.append(Comp("Q4", per, f"beside: control U2({u2}): B held at m0, Burke on the common reference",
                                  ("mc", "bk"), t, lambda i, t=t: U(t) - uplift(m0, m_curve(i, t, common=True)),
                                  TABLE_RMS, "beside"))
        if burke["oldest"] is None:  # CP-R189: is each baseline usable where Burke's line would be graded?
            w = whole(510, int(min(550.0, STARTS[u2] - WINDOW)))
            for rd in carried:
                comps.append(Comp("Q4", "Burke period", f"baseline: B alone where Burke's line would be graded, "
                                  f"U2({u2}), U1({rd})", traced, w,
                                  lambda i, w=w, u2=u2, rd=rd: b_curve(i, u2, rd, m0, tab)[0](w), role="baseline"))
    blank = np.array([a for a in nodes(510, 550) if a not in burke["common"]])
    for rd in carried:
        uses = ("mc", "bk", "fG")
        for per, t in q4_periods(burke, "b").items():
            comps += [
                Comp("Q4", per, f"beside: GEOCARB II's baseline kept (anchored to 0.70907), U2(b), U1({rd})", uses, t,
                     lambda i, t=t, rd=rd: U(t) - uplift(b_curve(i, "b", rd, BURKE_MODERN, tab)[0](t), m_curve(i, t)),
                     TABLE_RMS, "beside"),
                Comp("Q4", per, f"beside: m0 from McArthur's traced 0-Ma centre, U2(b), U1({rd})", uses, t,
                     lambda i, t=t, rd=rd: U(t) - uplift(b_curve(i, "b", rd, centre_today(i), tab)[0](t),
                                                         m_curve(i, t)), TABLE_RMS, "beside")]
            for L in (1.0, 3.0):
                comps.append(Comp("Q4", per, f"beside: L = {L:g}, U2(b), U1({rd})", uses, t,
                                  lambda i, t=t, rd=rd, L=L: U(t) - uplift(b_curve(i, "b", rd, m0, tab)[0](t),
                                                                           m_curve(i, t), L), TABLE_RMS, "beside"))
            if fig2_u is not None:
                comps.append(Comp("Q4", per, f"beside: COPSE's Fig. 2 U in place of the table, U2(b), U1({rd})", uses,
                                  t, lambda i, t=t, rd=rd: fig2_u(t) - uplift(b_curve(i, "b", rd, m0, tab)[0](t),
                                                                              m_curve(i, t)), role="beside"))
        comps.append(Comp("Q4", "Burke's missing nodes", f"beside, Berner-only: R_ocm from Berner's circles, U2(b), "
                          f"U1({rd})", ("fG", "sw"), blank,
                          lambda i, rd=rd: U(blank) - uplift(b_curve(i, "b", rd, m0, tab)[0](blank), i["sw"].at(blank)),
                          TABLE_RMS, "beside"))
    n = Q3_NODES
    survives = ", the surviving diagnostic: the baseline reconstruction failed" if q3_fail else ""
    for shifted in (True, False):
        label = "shifted to put the 0-Ma triangle at 0.709175" if shifted else "as drawn"
        comps.append(Comp("Q4", "550-10 Ma", f"diagnostic: B from Berner's triangles, {label}{survives}",
                          ("tri", "mc", "bk"), n,
                          lambda i, s=shifted: U(n) - uplift(i["tri"].at(n) + ((m0 - float(i["tri"].at(0.0)[0]))
                                                                               if s else 0.0), m_curve(i, n)),
                          TABLE_RMS, "diagnostic"))
    w = whole(0, 509)
    comps.append(Comp("Q4", "509-0 Ma", "beside: McArthur's centre minus Burke's line", ("mc", "bk"), w,
                      lambda i: i["mc"].at(w) - i["bk"].at(w), role="beside"))
    return comps


def band(i: dict, t) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """McArthur's 95% band where it is usable (CP-R170): both bounds read and correctly ordered; else the centre +-
    Fig. 2a's half-width, read, finite, nonnegative and below the clip; else not usable."""
    t = np.asarray(t, float)
    lo, hi, c = i["mcl"].at(t), i["mcu"].at(t), i["mc"].at(t)
    hw = i["hw"].at(t)
    bounds = np.isfinite(lo) & np.isfinite(hi) & (lo < hi)
    fallback = ~bounds & np.isfinite(c) & np.isfinite(hw) & (hw >= 0.0) & (hw < HW_CLIP)
    w = np.where(fallback, hw, 0.0) * 1e-6
    return (np.where(bounds, lo, np.where(fallback, c - w, np.nan)),
            np.where(bounds, hi, np.where(fallback, c + w, np.nan)), bounds | fallback)


# Rows for OUT.

def row(item, quantity, case, value, unit="", note=""):
    if isinstance(value, (float, np.floating)):
        value = f"{float(value):.8g}"
    elif isinstance(value, (np.integer, np.bool_)):
        value = int(value)
    return {"item": item, "quantity": quantity, "case": case, "value": value, "unit": unit, "note": note}


def ev_rows(ev: dict, item: str | None = None, extra: str = "") -> list[dict]:
    c = ev["comp"]
    item = item or c.question
    case, note = f"{c.period}: {c.case}", c.role + (f"; {extra}" if extra else "")
    out = [row(item, "ages in the grid", case, ev["grid"], "", note),
           row(item, "graded ages", case, ev["n"], "", f"{note}; {span(c.ages[ev['used']])}"),
           row(item, "ages without both readers", case, ev["without"], "", note),
           row(item, "ages lost to a pixel movement", case, ev["lost"].size, "",
               note + (f"; {span(ev['lost'])}" if ev["lost"].size else ""))]
    if not ev["stats"]:
        return [*out, row(item, "grade", case, "unscorable", "", note)]
    names = list(ev["stats"])
    for k, s in ev["stats"].items():
        out += [row(item, f"RMS, {k}", case, s["rms"], "", note), row(item, f"mean, {k}", case, s["mean"], "", note),
                row(item, f"largest, {k}", case, s["largest"], "", f"{note}; at {s['at']:g} Ma")]
    out.append(row(item, "S", case, ev["S"], "", note))
    out += [row(item, f"F part, {k}, {n}", case, v, "", note) for k, parts in ev["F_parts"].items()
            for n, v in parts.items()]
    if len(names) == 2:
        a, b = names
        for n, sp in ev["S_parts"].items():
            out += [row(item, f"S part, {n}: {b}'s in {a}'s chain", case, sp["ab"], "", note),
                    row(item, f"S part, {n}: {a}'s in {b}'s chain", case, sp["ba"], "", note)]
    out += [row(item, f"F, {k}", case, f, "", note) for k, f in ev["F"].items()]
    out.append(row(item, "P", case, ev["P"], "", note))
    own = ", full period against its own P (the verdict uses the paired ages)" if c.role == "control" else ""
    out += [row(item, f"grade{own}, {k}", case, g, "", note) for k, g in ev["grades"].items()]
    return [*out, row(item, f"grade{own}", case, ev["grade"], "", note)]


def disc_rows(item: str, case: str, d: dict) -> list[dict]:
    rows = [row(item, "paired ages", case, d["ages"].size, note=span(d["ages"]))]
    if d["ages"].size:
        sp, sc = d["primary"], d["control"]
        rows += [row(item, "primary on the paired ages: grade", case, sp["grade"], note=f"P {sp['P']:.6g}"),
                 row(item, "control on the paired ages: grade against its own P", case, sc["grade"],
                     note=f"P {sc['P']:.6g}"),
                 row(item, "control on the paired ages: grade against the primary's P (power, not used)", case,
                     d["power"])]
    return rows


def identify_rows(comps: list[Comp], runs: dict, fulls: dict, item: str | None = None) -> list[dict]:
    """Q1's and Q2's verdicts: a consistent source is identified only if every control departs where both are graded
    (CP-R159, R160)."""
    rows = []
    groups: dict = {}
    for c in comps:
        if c.group:
            groups.setdefault(c.group, []).append(c)
    for members in groups.values():
        p = next(c for c in members if c.role == "primary")
        q = item or p.question
        oks = []
        for c in members:
            if c.role == "control":
                d = discriminate(runs[p.key], runs[c.key], fulls[p.key], fulls[c.key])
                rows += disc_rows(q, f"{p.period}: {p.case} | {c.case}", d)
                oks.append(d["ok"])
        g = fulls[p.key]["grade"]
        label = "verdict" if p.question == "Q1" else f"verdict, {p.case.split(' minus ')[0]}"
        rows.append(row(q, label, p.period, "identified" if g == "consistent" and oks and all(oks) else g))
    return rows


def _top(parts: dict, floor_: float = 0.0) -> tuple[str | None, str]:
    """The single largest positive part, if no other equals it and it exceeds ``floor_``."""
    ranked = sorted(parts.items(), key=lambda kv: kv[1], reverse=True)
    if not ranked or not ranked[0][1] > 0.0:
        return None, "no positive part"
    if len(ranked) > 1 and np.isclose(ranked[1][1], ranked[0][1], rtol=1e-9, atol=0.0):
        return None, "tied parts"
    if ranked[0][1] <= floor_:
        return None, "the table's rounding is as large"
    return ranked[0][0], ""


def limiting_input(ev: dict) -> tuple[str | None, str]:
    """The traced input that sets a comparison's P, when the evidence names one (CP-R168, R184).

    S sets P when it exceeds F or when the readers' grades differ; then one input must be the largest part in both
    reader orders, swapping it alone must bring the readers closer, and its part must exceed the table's rounding in
    both orders. One that splits the readers by less is reported as the split's source, not as limiting the
    reconstruction. Otherwise F sets P, and one input must be the largest part of the larger floor, above the
    table's rounding.
    """
    if not ev["stats"]:
        return None, "unscorable"
    f = max(ev["F"].values())
    if len(set(ev["grades"].values())) > 1 or ev["S"] > f:
        parts = ev["S_parts"]
        tops = [_top({n: sp[d] for n, sp in parts.items()}) for d in ("ab", "ba")]
        if tops[0][0] is None or tops[1][0] is None:
            return None, f"S: {tops[0][1] or tops[1][1]}"
        if tops[0][0] != tops[1][0]:
            return None, "S: the largest part depends on the reader order"
        name = tops[0][0]
        sp = parts[name]
        if not (sp["closer_ab"] < sp["s"] and sp["closer_ba"] < sp["s"]):
            return None, f"S: swapping {name} alone does not bring the readers closer"
        part, r = min(sp["ab"], sp["ba"]), ev["comp"].rounding
        if part <= r:
            return None, (f"S: {name} is the source of the readers' split, but its part ({part:.3g}) is within the "
                          f"table's rounding ({r:.3g}), so it does not limit the reconstruction")
        return name, "S"
    names = set()
    for k, fk in ev["F"].items():
        if fk == f:
            top, why = _top(ev["F_parts"][k], ev["comp"].rounding)
            if top is None:
                return None, f"F: {why}"
            names.add(top)
    return (names.pop(), "F") if len(names) == 1 else (None, "F: the readers' floors name different inputs")


def attribution(per: str, cands: list[dict], crun: list[dict], limited: list[str], burke: dict,
                reference: tuple | None) -> tuple[str, list[str]]:
    """The cause of an unresolved Q4 period, each needing its evidence (CP-R158, R168, R184, R185, R188): the McArthur
    trace; the baseline, only if the candidates' grades differ on the ages all of them grade; control-limited, where a
    consistent candidate's controls do not depart; the references, only if the period's verdict on the common reference
    differs from its native verdict on the same ages; otherwise undetermined. ``reference`` holds that verdict and each
    candidate's native and common-reference grades (the Burke period only), reported whatever the cause. Burke's
    missing ages are reported here as untested, their effect undetermined (CP-R189)."""
    evidence, tops = [], []
    for e in cands:
        if e["grade"] == "unresolved":
            name, why = limiting_input(e)
            tops.append(name)
            evidence.append(f"{e['comp'].case}: {name or 'no single input'} ({why})")
    if limited:
        evidence.append("control-limited: " + "; ".join(limited))
    if reference is not None:
        evidence.append("on the common reference: " + "; ".join(f"{n} {g0} natively, {g1} there"
                                                                 for n, g0, g1 in reference[1])
                        + f"; the period's verdict there: {reference[0]}")
    if tops and not limited and all(t == "mc" for t in tops):
        return "the McArthur trace", evidence
    if per == "Burke period" and (burke["holes"].size or burke["tail"].size):
        evidence.append(f"Burke's line lacks {burke['holes'].size} interior ({span(burke['holes'])}) and "
                        f"{burke['tail'].size} older ({span(burke['tail'])}) whole Ma that both readers read: untested, "
                        "so their effect on the graded ages is undetermined")
    if len({e["grade"] for e in cands}) > 1:
        graded = [(e, rn) for e, rn in zip(cands, crun, strict=True) if e["stats"]]
        common = np.zeros(0)
        if len(graded) > 1:
            common = graded[0][0]["comp"].ages[graded[0][0]["used"]]
            for e, _ in graded[1:]:
                common = np.intersect1d(common, e["comp"].ages[e["used"]])
        if not common.size:
            evidence.append("the candidates share no graded age, so their grades cannot be compared on the same ages")
        else:
            same = {summarise(rn, np.isin(rn["comp"].ages, common))["grade"] for _, rn in graded}
            if len(same) > 1:
                return "the baseline", [*evidence, (f"the candidates' grades differ on the {common.size} ages all of "
                                                    f"them grade ({span(common)})")]
            evidence.append(f"the candidates' grades differ only where their graded ages differ: on the {common.size} "
                            f"ages all of them grade ({span(common)}) each is {same.pop()}")
    if limited:
        return "control-limited", evidence
    if reference is not None and reference[0] != "unresolved":
        return "the references", evidence
    return "undetermined", evidence


def period_verdict(good: list, grades: list[str]) -> str:
    """A Q4 period's verdict (CP-R159): consistent if a candidate is consistent and its controls depart; departs if
    every candidate departs; unscorable if none is graded; otherwise unresolved."""
    return ("consistent" if good else "departs" if all(g == "departs" for g in grades) else
            "unscorable" if all(g == "unscorable" for g in grades) else "unresolved")


def reference_verdict(per: str, cands: list[Comp], runs: dict, fulls: dict) -> tuple[str, list[tuple]]:
    """The period's verdict with Burke's line on the common reference, on the ages each native candidate grades and
    against the controls on that reference (U = 1, and B held at m0), and each candidate's native and common-reference
    grades (CP-R188)."""
    good, pairs = [], []
    for c in cands:
        name, u2 = c.case.split("minus f_R, ")[1], c.group[-2]
        key = ("Q4", per, f"beside: Burke on the common reference, {name}")
        e = summarise(runs[key], fulls[c.key]["used"])
        ctrls = [("Q4", per, f"control U2({u2}): U = 1"),
                 ("Q4", per, f"beside: control U2({u2}): B held at m0, Burke on the common reference")]
        if e["grade"] == "consistent" and all(discriminate(runs[key], runs[x], e, fulls[x])["ok"] for x in ctrls):
            good.append(name)
        pairs.append((name, fulls[c.key]["grade"], e["grade"]))
    return period_verdict(good, [g for _, _, g in pairs]), pairs


def unscorable_rows(per: str, comps: list[Comp], runs: dict, fulls: dict, burke: dict, resolved: bool) -> list[dict]:
    """Why a Q4 period is unscorable (CP-R185, R189). Burke's missing ages are the cause only where McArthur's period is
    resolved, the two readers share no Burke age, and some candidate's baseline B is supported, through every movement,
    where Burke's line would be graded. A Burke period with common ages reports instead, for each candidate, its ages
    after the start window and how many lack Burke's line, lack the forcing or are lost to a pixel movement."""
    if per != "Burke period":
        return [row("Q4", "attribution", per, "none: the period is unscorable (no candidate has a graded age)")]
    if burke["oldest"] is None:
        viable = [x for x in comps if x.role == "baseline" and fulls[x.key]["n"]]
        if resolved and viable:
            return [row("Q4", "attribution", per, "Burke's missing ages"),
                    row("Q4", "attribution, evidence", per,
                        "McArthur's period is resolved; the readers share no Burke age in 510-550 Ma; the baseline B is "
                        "supported through every pixel movement at " + "; ".join(
                            f"{fulls[x.key]['n']} of {x.ages.size} whole Ma under {x.case[x.case.index('U2('):]} "
                            f"({span(x.ages[fulls[x.key]['used']])})" for x in viable))]
        why = "no Burke age that both readers read" + (
            "" if viable else "; no candidate's baseline B is supported where Burke's line would be graded")
        return [row("Q4", "attribution", per, f"none: the period is unscorable ({why})")]
    parts = []
    for c in comps:
        if c.period == per and c.role == "candidate":
            read = np.isin(c.ages, burke["common"])
            base = np.logical_and.reduce([np.isfinite(r) for r in runs[c.key]["base"].values()])
            gap, lost = c.ages[read & ~base], fulls[c.key]["lost"]
            parts.append(f"{c.case.split('minus f_R, ')[1]}: {c.ages.size} whole Ma ({span(c.ages)}); "
                         f"{int((~read).sum())} lack Burke's line, {gap.size} lack the forcing"
                         + (f" ({span(gap)})" if gap.size else "") + f", {lost.size} are lost to a pixel movement"
                         + (f" ({span(lost)})" if lost.size else ""))
    seen = (f"Burke's line: both readers read {burke['common'].size} whole Ma ({span(burke['common'])}); "
            f"{burke['holes'].size} interior and {burke['tail'].size} older are untested")
    return [row("Q4", "attribution", per, "none: the period is unscorable (no candidate keeps a graded age)"),
            row("Q4", "attribution, evidence", per, " | ".join([seen, *parts]))]


def verdict_text(v: str, good: list[str], flagged: dict) -> str:
    """A Q4 verdict with each named anchor's Q3 status where Q3 did not fit it: conditional agreement (CP-R179)."""
    if v != "consistent":
        return v + (", conditional on anchors Q3 did not fit" if flagged and v != "unscorable" else "")
    named = [f"{g} (Q3: {flagged[g[-2]]})" if g[-2] in flagged else g for g in good]
    cond = any(g[-2] in flagged for g in good)
    return ("consistent, conditional on anchors Q3 did not fit: " if cond else "consistent: ") + "; ".join(named)


def q4_verdict_rows(comps: list[Comp], runs: dict, fulls: dict, burke: dict, q3_fail: bool,
                    status: dict | None = None) -> list[dict]:
    """Q4's verdict per period (CP-R159, R160), with the Q3 status of every carried anchor it rests on (CP-R179), and
    the attribution of an unresolved or unscorable one (CP-R168, R185, R188, R189). ``status`` maps each carried U1
    reading to "fit", "unresolved" or "not tested"; by default every one fit."""
    flagged = {rd: s for rd, s in (status or {}).items() if s != "fit"}
    rows, verdict, info = [], {}, {}
    for per in ("McArthur period", "Burke period"):
        cands = [c for c in comps if c.question == "Q4" and c.period == per and c.role == "candidate"]
        if not cands:
            verdict[per] = ("not run: the baseline reconstruction failed; the triangle-based diagnostic survives"
                            if q3_fail else "unscorable")
            rows.append(row("Q4", "verdict", per, verdict[per]))
            continue
        good, limited = [], []
        for c in cands:
            ctrls = [x for x in comps if x.group == c.group and x.role == "control"]
            ds = [discriminate(runs[c.key], runs[x.key], fulls[c.key], fulls[x.key]) for x in ctrls]
            for x, d in zip(ctrls, ds, strict=True):
                rows += disc_rows("Q4", f"{per}: {c.case} | {x.case}", d)
            if fulls[c.key]["grade"] == "consistent":
                (good if all(d["ok"] for d in ds) else limited).append(c.case.split("minus f_R, ")[1])
        v = period_verdict(good, [fulls[c.key]["grade"] for c in cands])
        verdict[per], info[per] = v, (cands, limited)
        rows.append(row("Q4", "verdict", per, verdict_text(v, good, flagged)))
        if flagged:
            rows.append(row("Q4", "verdict, the carried anchors' Q3 status", per,
                            "; ".join(f"U1({rd}) {s}" for rd, s in flagged.items()),
                            note="conditional: the verdict tests U given these anchors; Q3 gave them no passing triangle "
                                 "test, so it is no support for the basalt baseline or the full source chain"))
    for per, v in verdict.items():
        if v == "unscorable":
            rows += unscorable_rows(per, comps, runs, fulls, burke,
                                    verdict.get("McArthur period", "") in ("consistent", "departs"))
        elif v == "unresolved":
            cands, limited = info[per]
            reference = reference_verdict(per, cands, runs, fulls) if per == "Burke period" else None
            cause, evidence = attribution(per, [fulls[c.key] for c in cands], [runs[c.key] for c in cands], limited,
                                          burke, reference)
            rows += [row("Q4", "attribution", per, cause),
                     row("Q4", "attribution, evidence", per, " | ".join(evidence) or "none")]
    return rows


def q3_carry(readers: dict, tab: dict, runs: dict, fulls: dict) -> tuple[list[dict], list[str], dict, bool]:
    """Which U1 readings Q4 takes and each one's Q3 status, "fit", "unresolved" or "not tested" (CP-R156, R167, R179),
    and the ties judged on the nodes both candidates grade."""
    key = {rd: ("Q3", "550-10 Ma", f"triangles minus B, U2(b), U1({rd})") for rd in "bcd"}
    g = {rd: fulls[key[rd]]["grade"] for rd in "bcd"}
    fits = [rd for rd in "bcd" if g[rd] == "consistent"]
    rest = [rd for rd in "bcd" if g[rd] in ("unresolved", "unscorable")]
    status = {rd: "unresolved" if g[rd] == "unresolved" else "not tested" for rd in rest}
    if fits:
        carried, status, note = fits, dict.fromkeys(fits, "fit"), "fit"
    elif rest:
        carried = rest
        note = "flagged: " + "; ".join(f"({rd}) " + ("unresolved" if g[rd] == "unresolved" else
                                                     "not tested, no triangle graded for both readers") for rd in rest)
    else:
        carried, status, note = [], {}, "the baseline reconstruction failed: every candidate is graded and departs"
    rows = [row("Q3", "carried to Q4", "U1", ", ".join(f"({r})" for r in carried) or "none", note=note)]
    for a, b in (("b", "c"), ("b", "d"), ("c", "d")):
        case = f"U1({a}) and U1({b})"
        ages = np.intersect1d(Q3_NODES[fulls[key[a]]["used"]], Q3_NODES[fulls[key[b]]["used"]])
        if not ages.size:
            rows.append(row("Q3", "indistinguishable", case, "unscorable", note="no node both candidates grade"))
            continue
        lim = 2.0 * max(summarise(runs[key[rd]], np.isin(Q3_NODES, ages))["P"] for rd in (a, b))
        d = [rms(b_curve(i, "b", a, BURKE_MODERN, tab)[0](ages) - b_curve(i, "b", b, BURKE_MODERN, tab)[0](ages))
             for i in readers.values()]
        rows.append(row("Q3", "indistinguishable", case, "yes" if all(x <= lim for x in d) else "no",
                        note=f"B differ by RMS {', '.join(f'{x:.3g}' for x in d)} against 2P = {lim:.3g} on "
                             f"{span(ages)}"))
    return rows, carried, status, not carried


def anchor_rows(readers: dict, tab: dict) -> list[dict]:
    """Each anchor's R_riv, and B(0) with the present U it gives, as diagnostics (CP-R173, R174)."""
    rows = []
    for k, i in readers.items():
        for rd in "bd":
            rows += [row("Q3", f"R_riv, U2(b), U1({rd})", k, b_curve(i, "b", rd, BURKE_MODERN, tab)[1]),
                     row("Q4", f"R_riv, U2(b), U1({rd})", k, b_curve(i, "b", rd, MCARTHUR_MODERN, tab)[1])]
        mc0 = centre_today(i)
        rows.append(row("Q4 present", "McArthur's traced 0-Ma centre", k, mc0 if np.isfinite(mc0) else
                        "unavailable: panel a's centre is not read at 0 Ma", "ratio"))
        for u2, m0, label in (("b", MCARTHUR_MODERN, "anchored to McArthur's 0.709175"),
                              ("a", MCARTHUR_MODERN, "anchored to McArthur's 0.709175"),
                              ("b", BURKE_MODERN, "GEOCARB II's baseline kept, anchored to 0.70907")):
            for rd in "bcd":
                b0 = float(b_curve(i, u2, rd, m0, tab)[0](0.0)[0])
                case = f"{k}: U2({u2}), U1({rd}), {label}"
                note = "diagnostic; 0 Ma is excluded from grading by protocol"
                rows += [row("Q4 present", "B(0)", case, b0, "ratio", note),
                         row("Q4 present", "U(0) against McArthur's printed 0.709175", case,
                             float(uplift(b0, MCARTHUR_MODERN)), "", note),
                         row("Q4 present", "U(0) against the reader's traced 0-Ma centre", case,
                             float(uplift(b0, mc0)) if np.isfinite(mc0) else "not available", "", note)]
    return rows


def trace_rows(k: str, meta: list[dict], spread: float | None, n: int) -> list[dict]:
    rows = [row("traces", "McArthur repeat spread", k,
                spread if spread is not None else "no estimate: no overlap age read in both panels", "ratio",
                f"{n} overlap ages read in both panels")]
    for m in meta:
        case = f"{k}: {m['curve']}, panel {m['panel']}"
        rows += [row("traces", "mapping", case, m["form"]),
                 row("traces", "value per px, median |d value/d y|", case, m["value_per_px"]),
                 row("traces", "Ma per px, median |d age/d x|", case, m["ma_per_px"]),
                 row("traces", "stroke width", case, m["stroke"] if m["stroke"] is not None else "not stated", "px",
                     m["stroke_source"]),
                 row("traces", "median vertical allowance, before any repeat spread", case, m["allow_px"], "px"),
                 row("traces", "points used", case, m["points"]),
                 row("traces", "points outside read coverage, not used", case, m["outside"]),
                 row("traces", "points as near one read interval as another, not used", case, m["ambiguous"]),
                 row("traces", "continuous read intervals", case, m["runs"])]
    return rows


def bridge_supplies(literal: Series, bridged: Series, t: float) -> str:
    """Whether a bridge supplies a rate the literal line lacks at t: "as recorded", "once moved ..." (only after a
    movement the floor makes), or "" (CP-R182)."""
    if np.isnan(literal.at(t)[0]) and np.isfinite(bridged.at(t)[0]):
        return "as recorded"
    moved = [m for m in MODES if np.isnan(literal.moved(m).at(t)[0]) and np.isfinite(bridged.moved(m).at(t)[0])]
    return f"once moved {'/'.join(moved)}" if moved else ""


def joins_supplied(literal: dict, bridged: dict) -> dict:
    """Per reader, each 150-Ma rate a bridge supplies and how, recorded or only once moved (CP-R182)."""
    return {k: [(s, how) for s, r in (("Engebretson", "eng"), ("Gaffin", "gaf"))
                if (how := bridge_supplies(literal[k][r], bridged[k][r], 150.0))] for k in bridged}


def q2_rows(readers: dict, item: str = "Q2", literal: dict | None = None) -> list[dict]:
    """The denominators and the 150-Ma join, unavailable where either source is not read there (CP-R164, R177). For
    the sensitivity, ``literal`` holds the literal readers; a join that a bridge supplies says once whether the
    literal join is read, and names each rate the bridge supplies and how (CP-R182, R196)."""
    rows = []
    supplied = {} if literal is None else joins_supplied(literal, readers)
    for k, i in readers.items():
        e, g = i["eng"], i["gaf"]
        rows += [row(item, "Engebretson's youngest drawn age, the denominator's point", k, e.young, "Ma"),
                 row(item, "Engebretson's youngest drawn rate, the denominator", k, denominator(e), "km2/yr"),
                 row(item, "Gaffin's youngest traced age and rate", k, f"{g.young:.4g}; {denominator(g):.4g}",
                     "Ma; km2/yr")]
        e150, g150 = float(en(i, [150.0])[0]), float(gn(i, [150.0])[0])
        if np.isfinite(e150) and np.isfinite(g150):
            got = supplied.get(k, [])
            note = ""
            if got:
                literal_join = ("sensitivity only: the literal join is unavailable"
                                if any(how == "as recorded" for _, how in got) else "the literal join is read as recorded")
                note = f"{literal_join}; a bridge supplies " + " and ".join(f"{s}'s rate {how}" for s, how in got)
            rows += [row(item, "the 150-Ma join, Engebretson / youngest", k, e150, note=note),
                     row(item, "the 150-Ma join, Gaffin / 3.0", k, g150, note=note),
                     row(item, "the 150-Ma join, step (Gaffin minus Engebretson)", k, g150 - e150, note=note)]
        else:
            short = " and ".join(s for s, v in (("Engebretson", e150), ("Gaffin", g150)) if not np.isfinite(v))
            rows.append(row(item, "the 150-Ma join", k, f"unavailable: {short} not read at 150 Ma"))
    return rows


def denominator_rows(readers: dict, n: np.ndarray) -> list[dict]:
    """Engebretson's denominator alone moved up by its allowance: the points fixed at his youngest drawn age, which
    the registered movements carry with the rest of the line, on Q2's Engebretson grid (CP-R175, R181)."""
    rows = []
    for k, i in readers.items():
        s = i["eng"]
        if s.anchor is None:
            continue
        idx = s.anchor[0]
        dy = np.zeros(s.y.shape)
        dy[idx] = -s.allow[idx]
        moved = s.shift(0.0, dy)
        r = s.at(n)
        ok = np.isfinite(r)
        rows.append(row("Q2", "sensitivity: Engebretson's denominator alone moved up by its allowance, RMS change of "
                              "the normalised rate", k, rms(r[ok] / denominator(s) - r[ok] / denominator(moved)),
                        note=f"at {span(n[ok])}; the registered movements carry the denominator with the segment"))
    return rows


def burke_rows(burke: dict) -> list[dict]:
    return [row("Q4", "Burke: whole Ma 510-550 that both readers read", "Burke period", burke["common"].size,
                note=span(burke["common"])),
            row("Q4", "Burke: oldest age both readers read", "Burke period",
                burke["oldest"] if burke["oldest"] is not None else "none", "Ma"),
            row("Q4", "Burke: interior holes", "Burke period", burke["holes"].size, note=span(burke["holes"])),
            row("Q4", "Burke: older blank tail", "Burke period", burke["tail"].size, note=span(burke["tail"]))]


def exclusion_rows(readers: dict, burke: dict, grids: dict) -> list[dict]:
    window = int(sum(a >= 531 for a in burke["common"]))
    rows = [row("exclusions", "nodes", "Q1: 0 Ma, where D and f_G are both 1 by definition", 1),
            row("exclusions", "nodes", "Q3: 570 and 560 Ma, the start window", 2),
            row("exclusions", "nodes", "Q3: 0 Ma, by protocol: U1(c) and U1(d) impose B(0) = m0; U1(b) fixes the "
                                       "present equilibrium at f = 1, not B(0) (CP-R174)", 1),
            row("exclusions", "whole Ma", "Q4: 0 Ma, by protocol, as in Q3", 1),
            row("exclusions", "whole Ma", "Q4 under U2(a): Burke ages in 550-531 Ma, the start window", window),
            row("exclusions", "whole Ma", "Q4: Burke's older blank tail (unscorable)", burke["tail"].size,
                note=span(burke["tail"])),
            row("exclusions", "whole Ma", "Q4: Burke's interior holes (unscorable)", burke["holes"].size,
                note=span(burke["holes"]))]
    for k, i in readers.items():  # the same endpoint q2_grids cuts the grid at (CP-R186)
        young = i["eng"].young
        rows.append(row("exclusions", "nodes", f"Q2: Engebretson nodes younger than {k}'s youngest drawn age",
                        int(np.sum(nodes(0, 150) < young - 1e-9)) if np.isfinite(young) else nodes(0, 150).size,
                        note=f"youngest drawn age {young:.4g} Ma"))
    return [*rows,
            row("Q2", "grid", "Engebretson period: 150 Ma to the youngest node no younger than both readers' youngest "
                              "drawn ages", grids["eng"].size, note=span(grids["eng"])),
            row("Q2", "grid", "Gaffin period, the overlap control: 160 Ma to the oldest node no older than both "
                              "readers' oldest drawn Engebretson ages", grids["overlap"].size,
                note=span(grids["overlap"]) + ("" if grids["overlap"].size else
                                               "; empty, so Engebretson cannot discriminate there"))]


def splice_rows(readers: dict) -> list[dict]:
    rows = []
    for k, i in readers.items():
        mc509, bk509 = float(i["mc"].at(509.0)[0]), float(i["bk"].at(509.0)[0])
        value = (bk509 - mc509 if np.isfinite(bk509) and np.isfinite(mc509) else
                 "not reported: Burke's line is not read at 509 Ma" if not np.isfinite(bk509) else
                 "not reported: McArthur's centre is not read at 509 Ma")
        rows.append(row("Q4", "the 509-Ma splice, Burke minus McArthur", k, value))
    return rows


def inverse_rows(readers: dict, tab: dict, carried: list[str]) -> list[dict]:
    """The R_ocm that COPSE's U implies, and its share inside McArthur's usable band (CP-R170)."""
    U = table_fn(tab, "U")
    t = whole(1, 509)
    rows = []
    for u2 in "ba":
        for rd in carried:
            for k, i in readers.items():
                implied = implied_seawater(b_curve(i, u2, rd, MCARTHUR_MODERN, tab)[0](t), U(t))
                lo, hi, usable = band(i, t)
                sup = np.isfinite(implied)
                eligible = sup & usable
                inside = eligible & (implied >= lo) & (implied <= hi)
                rows.append(row("Q4", "inverse: inside McArthur's band / eligible / indeterminate / unsupported",
                                f"U2({u2}), U1({rd}), {k}", f"{int(inside.sum())} / {int(eligible.sum())} / "
                                f"{int((sup & ~usable).sum())} / {int((~sup).sum())}", note=f"of {t.size} whole Ma"))
    return rows


def bridged_rows(tab: dict, readers: dict, bridged: dict, bmetas: dict, runs: dict, fulls: dict,
                 grids: dict) -> list[dict]:
    """The Q2 sensitivity of Amendment 1 (CP-R169, R178, R182): what it bridged; its results on all graded ages, on
    the ages the literal reading also grades and on the ages it adds, each apart; a label on every row that rests on a
    150-Ma join only a bridge makes; and a check that it leaves every literal residual unchanged."""
    item = "Q2 sensitivity, bridged"
    rows = q2_rows(bridged, item, readers)
    grid = nodes(0, 550)
    for k in READERS:
        for r in ("eng", "gaf"):
            gaps = next((m["gaps"] for m in bmetas[k] if m["curve"] == INPUTS[r]), [])
            rows.append(row(item, "gaps bridged", f"{k}: {INPUTS[r]}", sum(g["bridged"] for g in gaps),
                            note=f"of {len(gaps)} interior gaps"))
            now = np.isfinite(bridged[k][r].at(grid)) & ~np.isfinite(readers[k][r].at(grid))
            for a in grid[now]:
                g = next((g for g in gaps if g["bridged"] and g["from"] <= a <= g["to"]), None)
                rows.append(row(item, "node promoted", f"{k}: {INPUTS[r]}", a, "Ma",
                                "outside every bridged gap" if g is None else
                                f"{g['status']} gap, {g['width_px']:.3g} px between the observations either side"
                                + ("; one native column missing, a vertex-dropout assumption" if g["columns"] else "")))
    label = "; ".join(f"{k}'s {s} {how}" for k, v in joins_supplied(readers, bridged).items() for s, how in v)
    comps = q2(tab, grids)
    bruns = {c.key: run(c, bridged) for c in comps}
    bfulls = {key: summarise(r) for key, r in bruns.items()}
    for c in comps:
        note = f"rests on a 150-Ma join a bridge supplies: {label}" if label and "D1(b)" in c.case else ""
        e, lit = bfulls[c.key], fulls[c.key]["used"]
        rows += ev_rows(e, item, note)
        for name, keep in (("shared", e["used"] & lit), ("added", e["used"] & ~lit)):
            if keep.any():
                rows += ev_rows(summarise(bruns[c.key], keep), f"{item}, {name} ages only", note)
        kept = e["used"] & np.isin(c.ages, fulls[c.key]["lost"])  # read literally, but lost there to a movement
        rows.append(row(item, "added ages the literal reading loses only to a pixel movement", f"{c.period}: {c.case}",
                        int(kept.sum()), note=span(c.ages[kept]) + (f"; {note}" if note else "")))
        same = e["used"] & lit
        change = max((float(np.max(np.abs(bruns[c.key]["base"][k][same] - runs[c.key]["base"][k][same])))
                      if same.any() else 0.0) for k in READERS)
        rows.append(row(item, "largest change on the literal ages", f"{c.period}: {c.case}", change, note=note))
    return rows + identify_rows(comps, bruns, bfulls, item)


def _score(files: dict, tab: dict | None = None, fig2: Path | None = None) -> list[dict]:
    """Every question's comparisons, verdicts and reported values, as rows for OUT."""
    if tab is None:
        from terra_prisca.carbon_cycle import copse2004 as m
        tab = m.forcing_table()
    fig2_d = fig2_fn(fig2, "D") if fig2 is not None and Path(fig2).exists() else None
    fig2_u = fig2_fn(fig2, "U") if fig2 is not None and Path(fig2).exists() else None
    readers, bridged, bmetas, rows = {}, {}, {}, []
    for k in READERS:
        raw, meta = load(files[k])
        readers[k], (spread, n) = inputs(raw)
        braw, bmetas[k] = load(files[k], bridge=True)
        bridged[k] = readers[k] | {r: braw[INPUTS[r]]["-"] for r in ("eng", "gaf") if "-" in braw.get(INPUTS[r], {})}
        rows += trace_rows(k, meta, spread, n)
    burke, grids = burke_support(readers), q2_grids(readers)
    rows += splice_rows(readers) + q2_rows(readers) + burke_rows(burke) + exclusion_rows(readers, burke, grids)
    comps = q1(tab, fig2_d) + q2(tab, grids) + q3(tab)
    runs = {c.key: run(c, readers) for c in comps}
    fulls = {key: summarise(r) for key, r in runs.items()}
    carry, carried, status, q3_fail = q3_carry(readers, tab, runs, fulls)
    rows += carry + anchor_rows(readers, tab)
    comps4 = q4(tab, burke, carried, fig2_u, q3_fail)
    for c in comps4:
        runs[c.key] = run(c, readers)
        fulls[c.key] = summarise(runs[c.key])
    rows += inverse_rows(readers, tab, carried) + denominator_rows(readers, grids["eng"])
    for c in comps + comps4:
        if c.role != "baseline":  # a baseline's support is a fact for the attribution, not a graded comparison
            rows += ev_rows(fulls[c.key])
    rows += identify_rows(comps, runs, fulls) + q4_verdict_rows(comps4, runs, fulls, burke, q3_fail, status)
    return rows + bridged_rows(tab, readers, bridged, bmetas, runs, fulls, grids)


# Seals, the production entry point and the format check (CP-R171, R172).

def sealed_files(trace_dir: Path, seals: dict) -> dict:
    """Both readers' six files as the bytes the scores use, each checked against its posted SHA-256 (CP-R171)."""
    if set(seals) != set(READERS) or any(not isinstance(seals[k], dict) or set(seals[k]) != set(SEALED_FILES)
                                         for k in READERS):
        raise ValueError("SEALS must hold the posted SHA-256 of all three files for both readers")
    out: dict = {}
    for k in READERS:
        out[k] = {}
        for name in SEALED_FILES:
            want = str(seals[k][name]).lower()
            if not re.fullmatch(r"[0-9a-f]{64}", want):
                raise ValueError(f"the seal for {k}/{name} is not a SHA-256 digest")
            data = (Path(trace_dir) / k / name).read_bytes()
            if hashlib.sha256(data).hexdigest() != want:
                raise ValueError(f"{k}/{name} does not match its posted seal")
            out[k][name] = data
    return out


def score(trace_dir: Path = TRACE_DIR, tab: dict | None = None, fig2: Path | None = FIG2_FORCINGS,
          seals: dict | None = None) -> list[dict]:
    """The rows for OUT, built only from bytes that match the posted seals (SEALS, unless ``seals`` is given)."""
    return _score(sealed_files(trace_dir, SEALS if seals is None else seals), tab, fig2)


def score_synthetic(trace_dir: Path, tab: dict | None = None, fig2: Path | None = None) -> list[dict]:
    """The same rows from unsealed synthetic traces, for the tests. It refuses the folder of the sealed sets."""
    if Path(trace_dir).resolve() == TRACE_DIR.resolve():
        raise ValueError("the sealed sets are scored only through score(), against their seals")
    return _score({k: {n: (Path(trace_dir) / k / n).read_bytes() for n in SEALED_FILES} for k in READERS}, tab, fig2)


def identities(entry) -> list[tuple[str, str | None, str, object]]:
    """Every SHA-256 a page's calibration entry declares, as (key path, panel or None for the page, role, value)
    (CP-R180). The role comes from the key path: "pdf" names the source PDF; "pixel" or "decoded" the decoded page
    pixels; any other is another file's digest, such as a crop's, which is neither checked nor refused. A panel's own
    identity sits under the panel's key; one outside every panel applies to all of them."""
    found = []

    def walk(x, path):
        if isinstance(x, dict):
            for k, v in x.items():
                walk(v, (*path, str(k)))
        elif isinstance(x, list):
            for v in x:
                walk(v, path)
        elif any("sha256" in p.lower() for p in path):
            text = ".".join(path).lower()
            role = ("other" if not isinstance(x, str) else "pdf" if "pdf" in text else
                    "pixels" if ("pixel" in text or "decoded" in text) else "other")  # a flag such as true is no digest
            panel = path[0] if path[0] in (*MCARTHUR_PANELS, "-") else None
            found.append((".".join(path), panel, role, x))

    walk(entry if isinstance(entry, dict) else {}, ())
    return found


def identity_problems(page: str, entry, panels: set) -> tuple[Counter, str]:
    """What a page's declared digests get wrong, and which keys identify it (CP-R180): every declared decoded-pixel
    digest must be the manifest's and every declared PDF digest the PDF's, each a 64-digit hex string, and the page,
    or each panel used, must declare its decoded pixels."""
    bad: Counter = Counter()
    ids = identities(entry)
    want = {"pixels": PAGES[page].pixels_sha256, "pdf": PAGES[page].pdf_sha256}
    for _, _, role, value in ids:
        if role == "other":
            continue
        if not (isinstance(value, str) and re.fullmatch(r"[0-9a-fA-F]{64}", value)):
            bad["declared page or PDF digests that are not a 64-digit hex string"] += 1
        elif value.lower() != want[role]:
            bad[f"declared {'decoded-pixel' if role == 'pixels' else 'source-PDF'} digests that are not the "
                f"manifest's"] += 1
    for p in panels:
        if not any(role == "pixels" and panel in (None, p) for _, panel, role, _ in ids):
            bad["pages or panels that declare no decoded-pixel digest"] += 1
    keys = {role: sorted({path for path, _, r, _ in ids if r == role}) for role in ("pixels", "pdf", "other")}
    said = (f"{page}: decoded pixels identified by {', '.join(keys['pixels']) or 'nothing'}; source PDF by "
            f"{', '.join(keys['pdf']) or 'nothing declared'}; {len(keys['other'])} other digests not checked")
    return bad, said


def check_format(reader_dir: Path) -> tuple[list[str], list[str]]:
    """What the scorer cannot use in one reader's three files, and how it reads each curve and panel: mapping form,
    stroke source and counts. Neither discloses a coordinate or a reading (CP-R172)."""
    try:
        files = {n: (Path(reader_dir) / n).read_bytes() for n in SEALED_FILES}
        rows, cov, cal, pcols, ccols = _parse(files)
    except (OSError, ValueError, UnicodeDecodeError) as err:
        return [f"unreadable: {type(err).__name__}"], []
    problems = []
    if pcols != POINT_COLUMNS:
        problems.append("points.csv columns differ from POINT_COLUMNS")
    if ccols != COVERAGE_COLUMNS:
        problems.append("coverage.csv columns differ from COVERAGE_COLUMNS")
    if problems:
        return problems, []
    bad: Counter = Counter()
    with_points, with_reads, groups = set(), set(), {}
    for r in rows:
        curve = r["curve"]
        if curve not in CURVES:
            bad["points with an unknown curve"] += 1
            continue
        fig1 = curve.startswith("mcarthur_fig1")
        if (fig1 and r["panel"] not in MCARTHUR_PANELS) or (not fig1 and r["panel"] != "-"):
            bad["points with a wrong panel label"] += 1
            continue
        if r["flag"] not in FLAGS:
            bad["points with an unknown flag"] += 1
        try:
            x, y, a, v = (float(r[k]) for k in ("x_px", "y_px", "age_Ma", "value"))
        except (TypeError, ValueError):
            bad["points with a non-numeric field"] += 1
            continue
        if not np.all(np.isfinite([x, y, a, v])):
            bad["points with a non-finite field"] += 1
            continue
        w, h = PAGES[CURVES[curve].page].size
        if not (-0.5 <= x < w - 0.5 and -0.5 <= y < h - 0.5):
            bad["points outside their page image"] += 1
        if CURVES[curve].kind == "markers":
            try:
                if float(r["node_Ma"]) not in NODES:
                    bad["markers off the 10-Myr grid"] += 1
            except (TypeError, ValueError):
                bad["markers without a numeric node"] += 1
        elif r["node_Ma"] != "":
            bad["line points with a node"] += 1
        with_points.add((curve, r["panel"]))
    for c in cov:
        curve = c["curve"]
        fig1 = curve.startswith("mcarthur_fig1")
        if curve not in CURVES or c["status"] not in STATUSES or (fig1 and c["panel"] not in MCARTHUR_PANELS) or (
                not fig1 and c["panel"] != "-"):
            bad["coverage rows with an unknown curve, panel or status"] += 1
            continue
        try:
            a, b = float(c["from_Ma"]), float(c["to_Ma"])
        except (TypeError, ValueError):
            bad["coverage rows with a non-numeric age"] += 1
            continue
        if not np.all(np.isfinite([a, b])):
            bad["coverage rows with a non-finite age"] += 1
            continue
        groups.setdefault((curve, c["panel"]), []).append((min(a, b), max(a, b), c["status"]))
        if c["status"] == "read":
            with_reads.add((curve, c["panel"]))
    for iv in groups.values():
        iv.sort()
        if any(abs(p[1] - q[0]) > 1e-6 for p, q in pairwise(iv)):
            bad["curves or panels whose coverage does not tile"] += 1
    expected = {(c, p) for c in CURVES for p in (MCARTHUR_PANELS if c.startswith("mcarthur_fig1") else ("-",))}
    bad["curves or panels with no coverage"] += len(expected - set(groups))
    bad["curves or panels with read coverage but no points"] += len(with_reads - with_points)
    bad["curves or panels with points but no read coverage"] += len(with_points - with_reads)
    pages = cal.get("pages") if isinstance(cal.get("pages"), dict) else cal
    said = []
    for page in sorted({CURVES[c].page for c, _ in with_points}):
        wrong, line = identity_problems(page, pages.get(page), {p for c, p in with_points if CURVES[c].page == page})
        bad += wrong
        said.append(line)
    problems += [f"{n} {what}" for what, n in bad.items() if n]
    if problems:
        return problems, []
    try:
        raw, meta = load(files)
        inputs(raw)
    except FormatError as err:
        return [f"the scorer cannot read the calibration: {err}"], []
    except (KeyError, IndexError, ValueError, TypeError, ZeroDivisionError) as err:
        return [f"the scorer cannot load the files: {type(err).__name__}"], []
    grouped: dict = {}
    for r in rows:
        grouped.setdefault((CURVES[r["curve"]].page, r["panel"]), []).append(r)
    far = 0
    for (page, panel), rs in sorted(grouped.items()):  # CP-R187: a complete mapping is checked as it stands
        pmap = decode_map(cal_entry(cal, page, panel))
        x, y, a, v = (np.array([float(r[k]) for r in rs]) for k in ("x_px", "y_px", "age_Ma", "value"))
        ma, mv = pmap(x, y)
        dadx, _, _, dvdy = pmap.jacobian(x, y)
        ea, ev = (ma - a) / np.abs(dadx), (mv - v) / np.abs(dvdy)
        ticks = pmap.form.startswith("affine with shear")  # offsets derived from the ticks: one common offset
        oa, ov = (float(np.median(ea)), float(np.median(ev))) if ticks else (0.0, 0.0)
        err = max(float(np.max(np.abs(ea - oa))), float(np.max(np.abs(ev - ov))))
        if not (np.all(np.isfinite(ea)) and np.all(np.isfinite(ev))) or not err <= MAP_TOL_PX:
            far += 1
        said.append(f"{page} {panel}: recorded ages and values within {err:.2g} px of the mapping" +
                    (f", after the common tick offset of {oa:+.2g} px in age and {ov:+.2g} px in value" if ticks else
                     ", with no offset"))
    if far:
        problems.append(f"{far} pages or panels whose recorded ages or values depart from the reader's own mapping by "
                        f"more than {MAP_TOL_PX:g} px")
    outside, tied = sum(m["outside"] for m in meta), sum(m["ambiguous"] for m in meta)
    if outside:
        problems.append(f"{outside} points outside read coverage, beyond half a pixel")
    if tied:
        problems.append(f"{tied} points as near one read interval as another")
    described = [f"{m['curve']} {m['panel']}: {m['form']}; stroke {m['stroke_source']}; {m['points']} points in "
                 f"{m['runs']} continuous read intervals" for m in meta]
    return problems, described + said


def write(rows: list[dict], path: Path = OUT) -> Path:
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, ["item", "quantity", "case", "value", "unit", "note"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return path


def main(argv: list[str]) -> int:
    if argv == ["pages"]:
        for pid in PAGES:
            print(pid, extract(pid))
        return 0
    if argv == ["score"]:
        try:
            print("wrote", write(score()))
        except ValueError as err:
            print(err, file=sys.stderr)
            return 1
        return 0
    if len(argv) == 2 and argv[0] == "check":
        problems, described = check_format(Path(argv[1]))
        print("\n".join([*described, "pass" if not problems else "fail:", *problems]))
        return 1 if problems else 0
    print("usage: python -m terra_prisca.carbon_cycle.copse2004_upstream pages|score|check <reader folder>",
          file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
