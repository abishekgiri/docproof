# Reading a crop as evidence

Start with the paired sheet from [the replay](../research/phase2a1.md). Read across the energy, lab and switching rows. The first gains an integral. The second clips a tiny exponent. The last loses a whole continuation. Zoom in before deciding whether marks belong together.

## Three rectangles answer different questions

1. **What was printed?** A font reserves an advance and line height even for a small glyph. Ink can fill much less of that envelope or extend beyond it. A separate render of the authored expression shows which pixels are nonwhite at one DPI. It can include paths without any Unicode record. That is our new reference.
2. **What did we find?** A detector estimates membership. Combining the minima and maxima of member boxes encloses them all. An unrelated glyph inside that rectangle remains inside even with zero padding. Two centered boxes of equal width and heights 7 and 10 have IoU .70. This misses .75 even if the difference is entirely blank.
3. **What did we save?** A rectangular slice of the unannotated bitmap, including context. In Pillow, the right and bottom edges are exclusive. The lab crop [152,662,304,702] has width 152 and height 40. Rotation can turn a top limit into a horizontal neighbor. Transform before choosing device margins.

In adaptive.py, request uses the median font size times DPI/72 as a scale. Width and height grow the initial side allowances up to font-relative ceilings. Multiline groups get extra vertical room. constrain checks a neighbor's gap. Three pixels of space permit two pixels of padding while leaving a guard. Reductions apply independently. For energy p1-c5, requested left/top/right/bottom [8,10,8,10] became [3,10,8,4]. Smaller alphanumeric neighbors may be scripts, so they do not shrink the margins. That still cannot recover a disconnected exponent beyond the requested rectangle.

A neighbor warning counts intersections with records outside inferred membership. A missing exponent can itself trigger the warning. A number incorrectly absorbed into membership can evade it. Compare with separate number labels, exterior ink, visual review and complete containment. Excess area alone counts harmless white paper. A component is retained only when its entire sentinel rectangle is inside. A missed formula loses every sentinel. The experiment cannot test unlabelled parts individually.

## Why one-to-one matching matters

Imagine predictions on the left and references on the right. Connect a pair only if it clears the IoU threshold. This is a bipartite graph. Matching chooses edges without reusing an endpoint. One long detection cannot earn credit for two distinct equations.

In test_match_priorities_and_limits the first prediction fits one reference perfectly and another with IoU 6/14. A second prediction can reach only the first with 6/14. At threshold .4, maximizing overlap alone prefers 1 to 12/14. Maximizing count first finds both.

The original table stored a state for each subset of references. At 30 references there are over a billion possible masks. scripts/assignment.py builds at most 100 × 200 possible edges. NetworkX uses a cubic-time general matching algorithm. It first maximizes count. For the secondary objective each finite binary64 score is an integer multiple of 2 to the power −1074. Convert to that common unit without rounding and multiply by (m+1) to the power n, for m references and n predictions. The lower n digits in base m+1 hold one preference per prediction. Zero means unmatched and m−j rewards an earlier reference. No digit can carry into the overlap score. Earlier predictions dominate later digits, resolving exact ties. Large integer arithmetic has a cost. The old implementation adds floats, so near-tie rounding can differ.

## What can we conclude?

Seeing a failure and adapting the algorithm makes that example development data. Splitting by family protects against copying a page with slightly different numbers. It cannot remove the shared author's assumptions. Three related panels drive nine critical failures here. Dropping a whole family changes the measured rate. Treat a small test as a diagnostic. Independent validation needs other authors, fonts, layouts and rights-cleared native files with adjudicated annotations.

Detection answers where. Recognition asks what symbols and grouping appear there. Verification asks whether the candidate faithfully represents the source. A crop can be complete while recognition fails. A perfect recognizer cannot reconstruct omitted evidence reliably. Study coordinate transforms, typography, graph optimization, paired comparisons and clustered uncertainty before reading model leaderboards.
