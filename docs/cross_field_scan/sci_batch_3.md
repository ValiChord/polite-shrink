# Wide search, batch 3: cell and molecular biology, immunology, neuroscience

Citations are from memory unless marked. Five were checked by web search (marked
VERIFIED: exists, authors, venue, year; the search returned abstracts and
summaries, not full texts, so "says what I claim" is checked only at abstract
level). Numbers marked "my arithmetic" were worked out here, not taken from a
source.

Headline: biology's best offering is one idea for U1. A conserved total with
neutral random gain and loss is the standard model in stem-cell, mtDNA and
plasmid biology, and it predicts both the shape and the "more events, more
giant" behaviour. Plasmid copy-number control, the field closest to F1/F2,
gives a clean noise formula but is solved with an instantly visible aggregate,
so it does not touch our staleness problem. Nothing here explains U2, U3 or U6.

## Candidates

### C1. Neutral drift with a conserved total: Moran / Wright-Fisher, mtDNA relaxed replication, stem-cell clone dynamics
- Fields and sources: (a) population genetics: Moran 1958, Proc. Camb. Phil. Soc.
  54, 60 (birth-death with fixed total; one lineage fixes in about N^2 events);
  Kimura 1955 (variance of a frequency grows as p(1-p)(1 - (1-1/N)^t)).
  (b) mitochondrial DNA: Birky, Maruyama and Fuerst 1983, Genetics 103, 513
  (heteroplasmy drift); Chinnery and Samuels 1999, Am. J. Hum. Genet. 64, 1158
  ("relaxed replication": a random copy replicates or is removed regardless of
  type, total held near a set point; the type fraction is a martingale and its
  variance keeps growing). (c) tissue homeostasis: Clayton et al. 2007, Nature
  446, 185 (VERIFIED: exists; clone sizes scale with time, one progenitor type);
  Klein and Simons 2011, Development 138, 3103; Lopez-Garcia et al. 2010,
  Science 330, 822 and Snippert et al. 2010, Cell 143, 134 (intestinal crypts
  drift to one clone). Unverified except Clayton.
- Form: total fixed, each event moves one unit from a random holder to a random
  holder, independent of size. A holder's share is a martingale. Its variance
  grows linearly in the number of events and saturates only when one holder has
  everything. Mid-way, the share distribution is close to exponential.
- Touches: U1 (two regimes from one rule, giants only after many regrowth
  events), U4 and U5 weakly (the event count is the clock).
- In the mathematics, not only words: yes, if regrowth is size-neutral, which is
  the thing to test. The scan's gelation candidate (batch 1 C1) is the
  size-biased version; this is the neutral version.
- My arithmetic: if shares were a random even split of the total (exponential
  sizes), the busiest 10% would hold p(1 + ln(1/p)) = 0.1 x 3.30 = 33%. Real-code
  even runs gave 22, 23, 35, 37%, which bracket 33%. Rule B (18-27%) sits
  between a perfectly even split (about 19% for a uniform spread) and 33%, so B is narrower
  than neutral drift. The sim's 90% and the real 72-74% runs are far past it.
  Caveats: sizes are powers of two and capped at 512; this null ignores them.
- Desk test, no new runs: (1) per run, top-10% share against the number of
  regrowth events; neutral drift predicts share rising with events towards 1,
  variance across runs growing linearly in events. (2) per regrowth event, was
  the regrowing block chosen independent of its size? Fit P(regrow) against
  size^lambda: lambda = 0 neutral, 1 size-proportional (batch 1 C1). (3) Compare
  the final size histogram of the even runs with an exponential of the same mean.
  Run (2) once and it settles which of this and batch 1 C1 is right.
- Confidence: plausible. It is the cheapest explanation of the "even runs sit
  at 33%" observation, and it is the first null that predicts "event count
  drives the giant".

### C2. Plasmid copy-number control: Fano factor 1/(1+g), and why we cannot reuse it directly
- Field and sources: Paulsson and Ehrenberg 2001, Q. Rev. Biophys. 34, 1 "Noise
  in a minimal regulatory network: plasmid copy number control" (VERIFIED:
  exists, ColE1 and R1 inhibitor-dilution control, noise analysis); Paulsson and
  Ehrenberg 1998, J. Mol. Biol. 279, 73 (trade-off between segregational
  stability and burden, unverified); Paulsson 2004, Nature 427, 415 (noise
  limits, unverified).
- Form: copies born at a rate that falls with the current count n, lost at rate
  proportional to n. With log-gain g = -d ln(birth rate)/d ln n at the set
  point, the linear-noise result is variance = mean/(1 + g) (my derivation, in
  line with the paper's general message: no feedback gives Poisson, feedback
  divides the variance by 1 + g). Random partition at division gives a daughter
  with no copy of probability 2^(1-n) for n copies at division, hence the
  evolved rule "replicate to about 2R before halving" and active partition
  (par systems) that pairs copies so each daughter gets one.
- Touches: F1, F2, F3 (shape). Why it is not a match: the plasmid's aggregate
  (free inhibitor concentration) is a well-mixed, instantly shared signal. The
  stale-view delay L, the whole difficulty in F1/F5, is absent. With a delay in
  the loop the gain g is capped by roughly g x delay x rate < pi/2 (already known
  to us, Wright/Hutchinson), so 1/(1+g) becomes the price list, not a fix.
- In the mathematics or words: mathematics for the noise formula, words for the
  mapping.
- Desk test: measure the variance of coverage per cell at steady state against
  mean and compare with mean/(1+g) for the empirical g of the leave rule
  (slope of leave probability against copies at the set point); if rule A's
  variance exceeds the Poisson value (g = 0) the loop is amplifying, which is
  the F5 signature. Also check whether "double before halve" (hold 2R where a
  halving is about to happen) is what the stable runs already do.
- Confidence: weak to plausible (a useful measuring stick, no new law).

### C3. Adder / sizer / timer: the slope of next size on current size (cell-size control)
- Field and sources: Amir 2014, Phys. Rev. Lett. 112, 208102 (VERIFIED: exists,
  "incremental" model halfway between timer and critical-size); Taheri-Araghi et
  al. 2015, Curr. Biol. 25, 385 (confirmed in E. coli; unverified here);
  Ho and Amir 2015, Front. Microbiol.
- Form: birth size of generation n+1 = a x (birth size n) + noise, in log or
  linear terms. Sizer a = 0, adder a = 1/2, timer a = 1 (size not corrected at
  all). Stationary variance = sigma^2/(1 - a^2); it diverges as a goes to 1.
- Touches: U1 (rule A versus rule B, even versus giant), F5 (a is the strength
  of the corrective feedback on one's own size).
- In the mathematics or words: mathematics (an AR(1) form, same family as Kesten
  in batch 1 C2), but it adds a single measurable number a per rule.
- Desk test: from per-player histories of block size, regress log2(size after
  the next change) on log2(size before). Prediction: rule B has a clearly below
  1 (adder or sizer like), rule A (default) has a near 1 (timer like, no memory
  of how big I already am). Giant runs are the ones with a closest to 1.
- Confidence: plausible as a diagnostic, weak as an explanation.

### C4. The random completion problem in DNA replication: last-gap time and rising firing rate
- Field and sources: Hyrien, Marheineke and Goldar 2003, BioEssays 25, 116
  "Paradoxes of eukaryotic DNA replication: MCM proteins and the random
  completion problem" (VERIFIED: exists; the MCM-excess "paradox" and backup
  origins are described in later papers citing it); Goldar et al. 2008, PLoS ONE
  3, e2919 (universal origin-activation profile, unverified); Yang, Rhind and
  Bechhoefer 2010, Mol. Syst. Biol. 6, 404; Bechhoefer and Rhind 2012, Trends
  Genet. 28, 374 (unverified).
- Form: origins fire at random with no coordinator; the genome must finish in a
  bounded time. With a constant firing rate the longest unfinished stretch has a
  heavy tail (the KJMA form of batch 2 C5). Cells beat this by making the firing
  rate rise with time through S phase (I(t) increasing), and by licensing about
  ten times more origins than ever fire; the surplus ("dormant") origins fire
  only when a nearby fork has stalled. The cell uses a one-way token (a licensed
  origin fires at most once per cycle, and relicensing is blocked until the next
  G1) to get "once and only once" with no leader.
- Touches: U5 (time to settle and run-to-run spread), F1 (backup holders that
  act only when the neighbour has failed), F2 (consume-a-token exactly-once, which
  is a known mutual-exclusion pattern).
- In the mathematics or words: mathematics for the rising-rate fix (hazard
  needs to increase to bound the last-gap time); words for the token and
  dormant-origin mapping.
- Desk test: after a storm, plot the per-cell time to reach R. If a constant
  repair rate gives a long tail, test a repair rate that increases with time a
  cell has stayed below R ("patient then impatient", close to V7 floor and
  ceiling already in the project). Dormant-origin rule to test: extra holders
  step in only for a cell whose neighbour holder was seen to vanish.
- Confidence: weak (overlaps batch 2 C5 and the known token pattern).

### C5. Subtractive versus multiplicative normalisation of a conserved total (synaptic constraints)
- Field and sources: Miller and MacKay 1994, Neural Computation 6, 100 "The role
  of constraints in Hebbian learning" (VERIFIED: exists; subtractive enforcement
  drives nearly all weights to bounds, multiplicative converges to the principal
  eigenvector with graded weights); Turrigiano et al. 1998, Nature 391, 892
  (synaptic scaling, multiplicative; unverified).
- Form: when a growth rule feeds on itself and a total is held fixed, the way the
  excess is removed decides the end state: remove the same amount from everyone
  (subtractive) and the result is saturated winners and losers; remove a
  proportional share (multiplicative) and the result is graded.
- Touches: U1 (two regimes, rule A giant, rule B even; the difference between A
  and B is exactly "how the excess is removed").
- In the mathematics or words: mathematics for the linear-rule theorem; our rules
  are thresholded and discrete, so only the direction of the result carries over.
- Desk test: in the logs, when surplus is shed, is the amount shed per player
  independent of its size (subtractive-like) or proportional to it
  (multiplicative-like)? Halving is proportional by construction, but the choice
  of WHO sheds (one random leaver, versus all holders above R) may act as the
  subtractive part. Compare A and B on this one number.
- Confidence: weak.

## Near misses (one line each)

- Desponds, Mora and Walczak 2016, PNAS 113, 274 (clone sizes of immune
  repertoires: power law from fluctuating fitness with a floor): same form as
  Kesten and Levy-Solomon in batch 1 C2, no new numbers; unverified.
- Competition for a shared consumed resource (T-cell homeostatic proliferation
  filling an empty niche; IL-7 sharing; De Boer and Perelson; Freitas and Rocha
  2000): one shared limiting resource gives one winner (Tilman R-star), same
  criterion as Lotka-Volterra and batch 1 C1; the empty-niche refill after loss is
  the shape of our post-storm regrowth but gives no formula.
- Spindle checkpoint (Mad2, any unattached kinetochore vetoes anaphase; Collin et
  al. 2013 Nat. Cell Biol. 15, 1378, rheostat not switch): a one-vote veto
  signal; mutual-exclusion pattern, already known.
- Origin licensing alone (CDK-high blocks relicensing, geminin/Cdt1): a token
  consumed on use gives exactly-once without a leader, but needs the tokens
  handed out in advance; known token and mutual-exclusion family.
- Negative autoregulation (Becskei and Serrano 2000, Nature 405, 590; Rosenfeld,
  Elowitz and Alon 2002, J. Mol. Biol. 323, 785): self-limiting feedback cuts
  noise and rise time; same as the 1/(1+g) of C2.
- Incoherent feed-forward loop, fold-change detection (Goentoro et al. 2009,
  Mol. Cell 36, 894) and perfect adaptation (Ma et al. 2009, Cell 138, 760: only
  integral-feedback or IFFL topologies adapt): the "respond once to a persistent
  stale signal, then stop" shape; same as the integral-feedback and
  Smith-predictor ideas already in batch 2 C3.
- Quorum sensing synchronisation with delay (Danino et al. 2010, Nature 463,
  326): delayed shared aggregate gives oscillation; F5 family, known.
- Notch-Delta lateral inhibition (Collier et al. 1996; Afek et al. 2011 on the
  fly): at-most-one per neighbourhood, already known.
- Persisters and bet hedging (Balaban et al. 2004, Science 305, 1622; Kussell
  and Leibler 2005, Science 309, 2075): switching rate should match the
  environment's change rate; dormant share is a/(a+b), which is the two-state
  chain of F4, and the optimal-memory-length result is standard filtering of a
  telegraph signal; no new law for U3.
- Kelly / proportional diversification across correlated groups: optimises
  growth, not the chance of total loss; not F3.
- Place-cell remapping, sparse and coarse coding (Hinton et al. 1986): coverage
  by overlapping fields, no stale views.
- Homeostatic plasticity timescale problem (Zenke and Gerstner 2017): slow
  negative feedback cannot stop fast positive feedback; F5 family, no formula.
- Proteostasis and ribosome allocation (Scott et al. 2010, Science 330, 1099;
  growth laws): resource allocation fractions, no counterpart.
- Neuron death and redundancy; degeneracy (Edelman and Gally 2001): words only.

## Coverage list

- Plasmid copy-number control (ColE1, R1, par, partition, Paulsson): C2.
- Organelle and mtDNA copy number, heteroplasmy drift: C1.
- DNA replication origin licensing, once-and-only-once, rereplication: C4 and
  near miss (token pattern).
- Chromosome segregation and the spindle checkpoint: near miss (veto signal).
- Ribosome and protein homeostasis: near miss, nothing.
- Quorum sensing: near miss (delayed oscillation).
- Gene-regulatory motifs (autoregulation, IFFL, adaptation): near misses.
- Cell-size control (adder, sizer, timer): C3.
- Stem-cell niche, tissue homeostasis, clone-size distributions: C1 (U1).
- Bacterial persistence and bet hedging: near misses.
- Immunology (clonal selection, repertoire, homeostatic proliferation): near
  misses (Desponds, niche competition).
- Neuroscience (synaptic scaling, normalisation, winner-take-all, sparse
  coding, redundancy, place cells): C5 and near misses.
- Added: Moran and Wright-Fisher drift as used in genetics: C1.
- Added: signal transduction adaptation (Ma et al. 2009): near miss.
- Not looked at: developmental patterning (morphogen gradients), circadian
  clocks, metabolic control theory, cytoskeletal length control.

## Best next step

One log pass covers C1, C3 and C5: for each regrowth event record the regrowing
player and its size, and keep per-player size histories. Fit regrow-probability
against size (neutral or size-biased), compute the top-10% share against event
count, and regress next size on current size per rule. If lambda is near 0 and
shares match the exponential, U1 is neutral drift and the rules to change are
the ones that let one block keep winning.
