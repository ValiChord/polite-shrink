# OpenAI maths collection screened against F1-F5 and U1-U6

Screened: all 373 result families in github.com/openai/math (collection as of October 2026; the numbering skips 045, 061, 070, 123, 163, so 373 families, 001-378). Screen date 2026-12-04.
Method: read every one-paragraph summary twice. Pass 1 asked whether the result, stripped of subject, bounds something shaped like F1-F5. Pass 2 wrote down the mathematical form of each result (distribution, threshold, exponent, constant, inequality, dynamics) and asked whether it could produce U1-U6. Shortlisted families got their full abstracts read (input 2). Only the abstracts were read, not the PDFs, so "none" means "nothing in the abstract matches", not "the proof has nothing". PDF paths below are relative to the repo root of github.com/openai/math.

Headline: a clean near-nothing. No family produces our numbers. Three weak-to-plausible leads, none of which is an explanation yet; each is a cheap test on data we already have. Most of the collection (about 90%) is pure algebra, geometry, operator algebra, topology, logic, which has no distribution, threshold or dynamics that could touch a storage ring.

## Candidates

### C1. 175 Talagrand's expectation thresholds (and 176 second Kahn-Kalai conjecture)
- Form: for an "increasing" property of a random subset (here: the killed set contains all holders of some cell, i.e. contains a minimal holder set), the true threshold probability p_c is within a universal constant of the fractional expectation threshold q_f (175, "same covering budget"). 176 gives the sharper graph form: threshold <= C * p_E * (1 + log2 h), where p_E is the lowest density at which every sub-piece still has first-moment count >= 1/2.
- Touches: F3 and U2. Our F3 is exactly "a random subset of players contains one of a family of minimal sets". U2 found that the count of distinct minimal holder sets predicts loss (r = 0.96) and that Janson brackets it. The expectation threshold is the generalisation of that: it asks for the first-moment bound over every sub-family, not just the whole.
- Test (desk-checkable): for layouts F and D (N = 200, R = 5), take the list of minimal holder sets (we already have it). Compute the fractional expectation threshold q_f by a small LP: minimise the total weight on weighted sets that cover the holder-set family, then find the kill fraction at which sum over sets of (1-q)^(|set|) style first moments for every sub-family stay below 1/2. Check whether q_f ranks D and F the same way as the measured 5.5% vs 0.9% loss at 40% kill, and whether q_f explains the gap better than the plain distinct-set count. With R = 5 the log factor in 176 is about 1.6, so the paper cannot give a sharper bound than "within a small factor"; its use is as a better predictor than the raw count (it can see clustering, where many sets share players).
- PDFs: preprints/Integral-and-fractional-expectation-thresholds-are-equivalent-September-23-2026/paper.pdf ; preprints/The-second-Kahn-Kalai-conjecture-September-24-2026/paper.pdf
- Confidence: plausible, as a predictor not as an explanation. It does not say why rule F produces more distinct holder sets, which was the open half of U2. The real mathematics matches F3 (same object: increasing property, minimal sets, random subset), but the constants are far too loose to give a number.

### C2. 011 Prime-factor statistics of p-1 (Poisson-Dirichlet PD(1))
- Form: a fixed total split into ordered parts whose shares follow PD(1). Key facts: largest share has mean about 0.624 (Dickman), second about 0.21, third about 0.09, and the largest share is very variable run to run (sometimes about 0.9, sometimes about 0.3). This is the same law as random-permutation cycle lengths and Ewens-type stick-breaking.
- Touches: U1. We see "busiest 10% hold 90% in one run, 22% in another", a total held that stays near N_cells x R, and block sizes in powers of two. PD(theta) is the standard law for "fixed total shared out among parts by multiplicative random splitting", and its one-giant versus even-split variability is built in.
- Test: from the simulator (many seeds) and the real-code runs, compute each run's ordered shares of total cells held (not of players). Compare the mean of the largest, second, third share, and the run-to-run spread of the largest share, with PD(theta) for theta fitted by one parameter (theta = 1 is the paper's case; theta below 1 is more giant-prone). Also compare with the plain alternative of a Zipf/power law. If the share vector is PD-like for one theta across N and R, the pile-up is the generic shape of this kind of split, not a bug of rule A.
- PDF: preprints/The-Poisson-Dirichlet-Law-for-Prime-Predecessors-September-24-2026/paper.pdf
- Confidence: weak. The match is the form of the distribution, not any mechanism: nothing in the paper applies to doubling/halving blocks. The check is cheap and the answer ("it is or is not PD-like") is useful either way. Note U1 is capped by a ring of 512 cells, so tail shares will be distorted by the cap.

### C3. 238 Thorp shuffle (Theta(log N) mixing for N = 2^d) with 227 SK dynamics (cutoff on log n scale)
- Form: a process on N = 2^d items that mixes in Theta(log N) rounds, sharply (cutoff), with a positive-fraction-of-items-outside-the-observed-lists condition. 227 gives the same log-n cutoff for rate-one-clock heat-bath updates at high temperature, and a switch to n^(2/3) at the critical point.
- Touches: U5 (time to settle; we only have N = 50) and a little of U4 (settle is not monotone). Our ring is 2^k cells and players act on independent rate-one clocks, which is the same ingredient as the cutoff results.
- Test: run the simulator at N = 12, 25, 50, 100, 200, 400 with the same R and ring, and fit settle time against log N versus a power of N. Log N with a sharp (cutoff-like) drop would put us in the "fast" class; a power below 1 would fit the critical class. Needs no paper to run.
- PDFs: preprints/Optimal-order-mixing-of-the-Thorp-shuffle-September-26-2026/paper.pdf ; preprints/Cutoff-throughout-the-high-temperature-Sherrington-Kirkpatrick-phase-September-24-2026/paper.pdf
- Confidence: weak. Any coordinate-wise randomised process tends to settle in log N; this is a base-rate expectation, not a specific match. The scaling test is worth running because we have no scaling data at all.

### Side note, not from the collection
U3 (rule A, re-fetch cost): ratios 1.97 at 13.5% ignored and 9.34 at 48.5% ignored. ln(ratio)/fraction is 5.0 and 4.6, so roughly cost ~ exp(about 4.8 x ignored fraction) fits rule A to about 10%. Rule B (2340 to 4418 to 51755) does not fit one exponential (4.7 then 6.4). No family in the collection gives such a law; this is just a quick fit to try on more delay points. Checked by hand arithmetic only, not by fitting.

## Near misses (10)

1. 186 Friedgut-Kalai sharp thresholds (width O(1/(log n)^2)): looked like "how sharp is loss versus kill fraction", but needs a property invariant under all player permutations; our layouts are not symmetric.
2. 229 reconstruction thresholds d*lambda^2 > 1 on trees: a clean threshold, but about broadcasting a label down a tree, nothing we have is a noisy copy along tree edges.
3. 236 factor-of-IID threshold tanh(beta) <= (d-1)^(-1/2): same Kesten-Stigum style bound; about whether a state can be produced without any root, which is superficially F2 (no leader) but the object is a spin field, not a decision.
4. 111 one-sample matroid prophet inequalities: online choice with at most j items accepted and no coordination; failed because it is about expected value under a random order, not about safety (never more than j) plus liveness.
5. 092 covering density Theta(n log n): a covering result, but for convex bodies in high dimension with no stale views; our covering is trivial on a 1-D dyadic ring.
6. 148 entropy-rate dimension formula dim = min(1, h/chi): a two-regime min formula (looked like U1's two regimes) but it describes the dimension of a measure, not a split of a total.
7. 188 random triangle removal leaves about n^(3/2)/(2*sqrt(2)) edges: a random greedy process with a sharp terminal leave; could resemble "greedy leave" but our process is not a one-way removal.
8. 149 permanence of weakly reversible mass-action systems: bounded absorbing set for interacting rates (F5 flavour); no delay, and it gives bounds, not the overshoot size.
9. 143 Hilbert's 16th problem (bounded limit cycles, quintic Lienard has at most two): looked like F5 cycles; the system is planar ODE with no delay, ours is a delay system, so the bound does not carry.
10. 239 singularity rate of symmetric random sign matrices (p^2 + (1-p)^2)^n, "agreeing rows attain it": a probability that decays with a pairing structure (looked like U2's pairs of identical holder sets); the exponent is for a determinant vanishing, not a hitting-set probability.

## Coverage (all 373)

Fields: NT number theory, AG algebraic geometry, AN analysis, GM geometry (convex/discrete/metric), TCS theory of computing, PR probability, SP statistical physics, DY dynamics/ergodic, CB combinatorics, AL algebra, OA operator algebras, TP topology/homotopy, DG differential geometry, PD PDE, QP quantum/maths physics, LG logic, GT group theory, BA Banach spaces.
Format: NNN | field | form | tag.

001 | AG | rational algebraic cycles | none
002 | NT | exact formula for L-value (BSD) | none
003 | NT | zero-free half-plane Re s > 7/8 | none
004 | LG | undecidability over Q | none
005 | NT | irrationality of a constant | none
006 | NT | densities 1/2, 1/2; mean rank 1/2 | none
007 | NT | correlation bound O(X/(log X)^c) | none
008 | AL | free Lie algebra, generators in odd weights | none
009 | AL | field reconstruction from K-theory | none
010 | NT | modularity of 2-adic representations | none
011 | NT/PR | Poisson-Dirichlet PD(1) law for shares of a log total | P2:U1 (candidate C2)
012 | NT/PR | independence of largest prime factors, density 1/2 | P2:U1 (near C2, same Dickman law; no extra form)
013 | NT | additive indecomposability | none
014 | AG | geometric Langlands equivalences | none
015 | NT/DY | torus-packet equidistribution | none
016 | AG | finiteness of atypical subvarieties | none
017 | NT | irrationality exponent exactly 2 | none
018 | AL | normal subgroup structure | none
019 | AG | sections correspond to rational points | none
020 | NT | squarefree-value density (Euler product) | none
021 | NT | Jacobsthal bound Ck^2 | none
022 | NT | Diophantine approximation, divergence implies a.e. | none
023 | NT | cubic Gauss sum first moment X^(5/6)/log X | none
024 | NT | count of totients, V(cx)/V(x) to c | none
025 | NT | Egyptian fractions O(log log b) terms | none
026 | NT | positive proportion of large prime gaps | none
027 | AG | Zariski-dense integral points | none
028 | NT | bounded components of Gaussian-prime graph | none
029 | NT | primes with given primitive root, c x/(log x)^2 | none
030 | AG | modularity of elliptic curves | none
031 | AL | Galois-group homomorphism rigidity | none
032 | AG | Hodge conjecture for CM abelian varieties | none
033 | AG | Iitaka subadditivity inequality | none
034 | AG | log abundance | none
035 | AG | threefold abundance char p | none
036 | AG | semiampleness, minimal models | none
037 | AG | volume gap 2(n-1)^n | none
038 | AG | Fujita freeness at m >= n+1 | none
039 | AG | Nagata inequality; Seshadri constants | none
040 | AG | Bloch conjecture on zero-cycles | none
041 | AG | SYZ, projective base | none
042 | AG | Oka property classification | none
043 | AG | P = W identity of filtrations | none
044 | AG | Hikita correspondence | none
046 | AG | Shafarevich counterexamples | none
047 | AG | Zariski cancellation counterexample | none
048 | AG | Lipman-Zariski counterexample | none
049 | AG | stable-coordinate counterexample | none
050 | AG | Griffiths positivity counterexample | none
051 | AG | canonical ampleness | none
052 | AG | tangent splittings | none
053 | AG | Pixton relations counterexample | none
054 | AG | irrational cubic fourfolds | none
055 | AG | Bridgeland stability | none
056 | AG | MMP termination fourfolds | none
057 | AG | abelianity of fundamental groups | none
058 | AG | semialgebraic universal covers | none
059 | AG | Zariski multiplicity counterexample | none
060 | AG | spherical shell conjecture | none
062 | DG | LeBrun-Salamon classification | none
063 | AG | Mukai inequality rho(iota-1) <= n | none
064 | AG | topological triviality of mu-constant families | none
065 | AG | Virasoro constraints | none
066 | AG | bounded complements | none
067 | AG | Campana-Peternell dim 6 | none
068 | AG | anticanonical nonvanishing | none
069 | AG | quantum geometric Langlands | none
071 | AN | circle-domain uniformization | none
072 | AN | integral means spectrum B(t) = |t|-1 | none
073 | AN/GM | distance set positive measure above d/2 | none
074 | AN | Kakeya maximal bound delta^(-eps) | none
075 | AN | a.e. Fourier convergence in L log L | none
076 | AN | ultraflat sign polynomials, merit factor unbounded | none
077 | AN | Fourier restriction p > 3 | none
078 | AN | Bochner-Riesz range | none
079 | AN | local smoothing, Kakeya | none
080 | AN | Schrodinger convergence H^(n/(2(n+1))) | none
081 | AN | Riesz transform, rectifiability | none
082 | AN | variation bounds for triangular Hilbert transform | none
083 | AN | Hilbert transform along Lipschitz fields | none
084 | AN | Erdos similarity for geometric sequences | none
085 | AN | gradient bound for disk maximal function | none
086 | AN | trilinear Hilbert transform L^3 bound | none
087 | GM | Mahler volume-product extremisers | none
088 | GM | projection body inequalities | none
089 | TCS/GM | L1 embeddings of planar graphs | none
090 | GM/SP | triangular lattice minimises energy | none
091 | GM | Brunn-Minkowski, B-conjecture | none
092 | GM | covering density Theta(n log n) | none (near miss 5)
093 | PR | dimension-free log-Sobolev | none
094 | TCS/GM | dimension reduction n^o(1) in L_p | none
095 | TCS/AL | hyperbolicity cones, no SDP lift | none
096 | TCS | Gaussian propeller bound 9/(8 pi) | none
097 | GM | Steinitz sign bound C*sqrt(d) | none
098 | BA/GM | doubling set, no bi-Lipschitz embedding | none
099 | TCS | edit-distance distortion exp(sqrt(log d log log d)) | none
100 | GM | cylinder covering below half area | none
101 | GM | isotropic constant extremised by simplex | none
102 | TCS | Unique Games hardness | none
103 | TCS | L = RL = BPL | none
104 | TCS | quasi-polynomial games | none
105 | TCS | 2-to-1 games | none
106 | TCS | hardness of colouring | none
107 | TCS | matrix mult. exponent 9/4 | none
108 | TCS | permanent-determinant n^3 bound | none
109 | TCS | integer multiplication n (log n)^(1-k) | none
110 | TCS | k-server O(log^2 k) | none
111 | TCS/PR | one-sample prophet inequality, matroid | none (near miss 4)
112 | TCS | depth-3 circuit lower bound | none
113 | TCS/CB | perfect-matching counting FPRAS | none
114 | TCS/CB | polymatroid bases FPRAS | none
115 | TCS/CB | contingency-table sampling | none
116 | TCS | identity testing | none
117 | TCS | sparsest cut gap sqrt(log n) | none
118 | TCS | bin packing gap | none
119 | TCS/PR | Courtade-Kumar, one coordinate best | none
120 | TCS | almost-linear matching | none
121 | TCS | edit distance approximation | none
122 | TCS/PR | trace reconstruction n^(Omega(log log n)) | none
124 | TCS | 3-machine unit scheduling | none
125 | TCS | k-median 1 + 2/e | none
126 | TCS | SDP lift of matching polytope | none
127 | TCS | average sensitivity 8d sqrt(n) | none
128 | TCS | superstring factor 2 | none
129 | TCS | two-way automata state cost | none
130 | TCS | DFT below n log n | none
131 | TCS/PR | switch-chain mixing O(n^8) | none
132 | TCS | sensitivity vs block sensitivity | none
133 | TCS | Weisfeiler-Leman complexity | none
134 | TCS | generalised star height <= 3 | none
135 | TCS | depth-5 circuit bound | none
136 | TCS | PCP for PPAD | none
137 | TCS | one-tape simulation T^(2/5) space | none
138 | TCS | subset sum 2^(0.49n) | none
139 | TCS/PR | log-concave sampling, d^eps queries | none
140 | TCS | memory-sample tradeoff | none
141 | TCS | reals in counting hierarchy | none
142 | TCS | deterministic factorisation | none
143 | DY | bounded limit cycles per degree | none (near miss 9)
144 | DY | simple Lebesgue spectrum | none
145 | DY | mixing implies multiple mixing | none
146 | DY | positive entropy, standard map | none
147 | DY | Birkhoff billiards | none
148 | DY/PR | dim = min(1, h/chi) | none (near miss 6)
149 | DY | permanence, bounded absorbing set | none (near miss 8)
150 | DY | weak mixing, triangle billiards | none
151 | DY | entropy conjecture counterexample | none
152 | DY | zero-entropy, no smooth model | none
153 | PR/NT | Bernoulli convolutions, singularity | none
154 | DY | pointwise multiple averages | none
155 | CB | aperiodic tiling in Z^3 | none
156 | GM/CB | Borsuk fails in dim 9 | none
157 | CB | Hadwiger counterexample | none
158 | CB/GM | plane chromatic number >= 6 | none
159 | CB | Erdos reciprocal sums, quasi-polynomial Szemeredi | none
160 | CB | van der Waerden lower growth | none
161 | CB | Sidorenko counterexample | none
162 | CB | Ryser counterexample | none
164 | CB | Hindman sums and products | none
165 | CB | crossing numbers of complete graphs | none
166 | GM | distinct distances n^(2/d) | none
167 | GM | pinned distances, unit distances n^(4/3-d) | none
168 | AL/CB | combinatorial invariance of KL polynomials | none
169 | CB | elementary positivity | none
170 | CB | Ramsey exponent t^(s-1)/(log t)^(s-2) | none
171 | CB | hypercube Ramsey Theta(2^n) | none
172 | CB/GM | Euclidean Ramsey classification | none
173 | CB | second neighbourhood | none
174 | CB | thin spanning trees, C/k of each cut | none
175 | CB/PR | expectation threshold = true threshold up to constant | P1:F3, P2:U2 (candidate C1)
176 | CB/PR | threshold <= C p_E (1 + log h) | P1:F3, P2:U2 (candidate C1)
177 | CB | bounded-degree coboundary expanders | none
178 | CB | Ramanujan graphs, all eigenvalues in 2 sqrt(d-1) | none
179 | CB | circulant Hadamard only orders 1, 4 | none
180 | CB | Hamiltonian cycles, Barnette | none
181 | CB | cycle decomposition Cn pieces | none
182 | NT/CB | difference sets power saving | none
183 | GM/CB | halving lines n^(4/3-e) | none
184 | CB | colouring with forbidden subgraph Delta/log Delta | none
185 | CB | infinite matroid counterexamples | none
186 | CB/PR | sharp threshold width C/(log n)^2 | none (near miss 1)
187 | CB | Maker-Breaker, 21 moves | none
188 | CB/PR | random triangle removal leave n^(3/2)/(2 sqrt 2) | none (near miss 7)
189 | CB | cycle-clique Ramsey (m-1)(n-1)+1 | none
190 | CB | no polynomial removal | none
191 | GM | Heilbronn n^(-2+c) | none
192 | TCS | Fourier vs degree counterexample | none
193 | AL | Serre multiplicity positivity | none
194 | AL | Lech multiplicity inequality | none
195 | AL | no Cohen-Macaulay modules | none
196 | AL | zero-divisor counterexample | none
197 | AL | non-directly-finite group algebra | none
198 | AL | finitistic dimension | none
199 | AL | Auslander-Reiten counterexamples | none
200 | AL | lex-plus-powers | none
201 | AL | Kurosh division ring | none
202 | AL | Alperin weight (counting identity) | none
203 | AL | Donovan finiteness | none
204 | AL | tensor saturation | none
205 | AL | Saxl tensor squares | none
206 | AL/LG | finite lattice representation | none
207 | OA/AL | Bass conjecture | none
208 | AL | symmetric tensor categories | none
209 | AL | Gersten counterexample | none
210 | AL | Foulkes, stabilisation b >= a(a-1) | none
211 | SP/PR | planar maps phase transition at q = 4 | none (threshold at q = 4; no link)
212 | PR | no bigeodesics, limit shape | none
213 | PR | no infinite cluster at p_c | none
214 | PR | p_c < p_u, nonamenable | none
215 | SP | O(3), O(4) gap m ~ sqrt(beta) e^(-pi beta) | none
216 | SP | XY correlations r^(-1/4) (log r)^(1/8), BKT | none
217 | SP | SK variance n^(1/3) | none
218 | SP | Ising universality, SLE3 | none
219 | PR | GOE bulk statistics, random regular graphs | none (a Montgomery-Dyson-type law, but for graph eigenvalues, no eigenvalue in our data)
220 | PR | zero-one law, ballistic walks | none
221 | SP | Mezard-Parisi formula | none
222 | SP | perceptron free energy, jamming | none
223 | SP | SLE kappa from q | none
224 | SP | Cardy formula, Voronoi percolation | none
225 | SP | GFF, six-vertex variance 1/arcsin(c/2) | none
226 | SP | double dimer to CLE4 | none
227 | SP/PR | cutoff at log n, critical n^(2/3) | P2:U5 (candidate C3)
228 | SP | first-order transition for radial potentials | none
229 | PR | reconstruction threshold d lambda^2 > 1 | none (near miss 2)
230 | PR | SLE Hausdorff gauge | none
231 | PR | uniform spanning forest factor of iid | none
232 | PR | Gaussian free field limits | none
233 | SP | Ashkin-Teller limit | none
234 | SP | pressure of invariant spin glasses | none
235 | PR | random SAT threshold, variance Theta(n) | none
236 | PR | factor-of-iid threshold tanh b <= (d-1)^(-1/2) | none (near miss 3)
237 | PR | SAW diameter n^(3/4) | none
238 | PR | Thorp shuffle Theta(log N), N = 2^d | P2:U5 (candidate C3)
239 | PR | singular matrix prob. (p^2+(1-p)^2)^n | none (near miss 10)
240 | LG | eventual categoricity | none
241 | LG | rigidity of Turing degrees | none
242 | LG | Diophantine single-fold | none
243 | LG/TCS | choiceless polynomial time | none
244 | LG | partition principle vs choice | none
245 | LG | weak implies strong normalisation | none
246 | GT | Cannon conjecture | none
247 | GT | finitely presented Burnside | none
248 | GT | Thompson F nonamenable | none
249 | GT | Eilenberg-Ganea counterexample | none
250 | GT | Boone-Higman | none
251 | GT | amenability and unitarisability | none
252 | GT | non-residually-finite hyperbolic group | none
253 | GT | simple amenable group | none
254 | GT | Artin K(pi,1) | none
255 | GT | quasi-isometric rigidity | none
256 | GT | equations over groups | none
257 | GT | hyperbolic group not CAT(0) | none
258 | GT | one-relator groups | none
259 | GT/DY | fixed price counterexample | none
260 | DG/QP | Penrose inequalities | none
261 | QP/PR | Anderson localisation, 2-D pure point | none
262 | AN/QP | Lieb-Thirring sharp constants | none
263 | QP | ionisation bound Z + CM | none
264 | DG | strong cosmic censorship | none
265 | QP | area law, tensor networks | none
266 | QP | exactly 3 mutually unbiased bases in dim 6 | none
267 | QP | Bose-Einstein condensation | none
268 | QP | spin-one Haldane gap | none
269 | QP | Laughlin gap | none
270 | QP | BFSS bound states | none
271 | QP | Bloch T^(3/2) law | none
272 | QP/TCS | entanglement without secret key | none
273 | QP | entropy photon-number inequality | none
274 | QP/TCS | parity not in QAC0 | none
275 | QP/TCS | QMA-hardness of Coulomb energy | none
276 | QP | amplitude-damping capacity | none
277 | QP/TCS | threshold repetition, exp decay | none
278 | QP | Kohn-Sham representability | none
279 | QP/TCS | exact quantum factoring | none
280 | QP/OA | vertex algebras and conformal nets | none
281 | QP/SP | QAOA reaches SK optimum | none
282 | QP | scale implies conformal symmetry | none
283 | QP/TCS | unitary synthesis | none
284 | TCS | randomised vs quantum queries, quartic | none
285 | OA | Baum-Connes counterexamples | none
286 | OA | lattice von Neumann algebra rigidity | none
287 | OA | free group factors isomorphic | none
288 | OA | Kadison similarity | none
289 | OA | Kadison-Kastler stability | none
290 | OA | bicentralizer | none
291 | OA | Toms-Winter | none
292 | OA | Kirchberg embedding failure | none
293 | OA | invariant subspaces | none
294 | OA | quasitrace counterexample | none
295 | OA | Hochschild cohomology vanishing | none
296 | OA | generator problem | none
297 | OA | Naimark problem counterexample | none
298 | OA | free entropy | none
299 | OA | Jiang-Su stability criterion | none
300 | OA | paving O(eps^-2) blocks | none
301 | OA | trace cones | none
302 | OA/DY | radius of comparison = half mean dimension | none
303 | OA | pure infiniteness | none
304 | TP | Hilbert-Smith | none
305 | TP | disk embedding fails | none
306 | TP | cosmetic surgery | none
307 | TP/OA | coarse assembly failure | none
308 | TP | Smith-Toda complexes | none
309 | TP | Kervaire invariant at p = 3 | none
310 | TP | Quillen conjecture | none
311 | TP | Hovey-Strickland, n+2 ideals | none
312 | TP | homotopy hypothesis | none
313 | TP | finite generation of K(n)-local sphere | none
314 | TP | chromatic fixed-point loss | none
315 | TP/DG | Singer conjecture | none
316 | TP | Curtis conjecture | none
317 | TP | Thomason model structures | none
318 | TP | chromatic splitting failure | none
319 | TP | finite generation counterexample | none
320 | TP | nonhomeomorphic aspherical 4-manifolds | none
321 | TP | D(2) counterexample | none
322 | BA | Tingley problem | none
323 | BA/LG | separable quotient independence | none
324 | BA | Lipschitz vs linear isomorphism | none
325 | OA/AN | Crouzeix constant 2 | none
326 | BA | cotype conjecture | none
327 | BA | Markov type, superreflexivity | none
328 | BA | fixed points, reflexive spaces | none
329 | BA/GM | metric entropy duality fails | none
330 | BA | Lipschitz-free approximation property | none
331 | BA | midpoint convexity distortion | none
332 | BA/TCS | Markov cotype of l1 | none
333 | DG | isometric immersions into R^4 | none
334 | DG | no local isometric immersion | none
335 | DG | integral scalar curvature bound | none
336 | DG | Urysohn width, scalar curvature | none
337 | DG | Cartan-Hadamard isoperimetry | none
338 | DG | Yau uniformisation | none
339 | DG/DY | Katok entropy rigidity | none
340 | DG | nearby Lagrangian counterexample | none
341 | DG | hypersymplectic deformation | none
342 | DG | tamed implies compatible | none
343 | DG/GM | symplectic ball packing, sum R_i^n < R^n | none (a packing constraint of the form "sum of sizes^n < total, and pairs fit"; no packing of aligned blocks)
344 | DG | metric Blaschke | none
345 | DG/DY | infinitely many closed geodesics | none
346 | AN/DG | singular set dimension m-1 | none
347 | DG | fixed-point bounds counterexample | none
348 | DG | Einstein 4-manifolds classification | none
349 | DG | Solomon-Yau volume | none
350 | DG/PD | nodal length C sqrt(lambda) | none
351 | DG/PD | Ricci flow extension | none
352 | DG/PD | Calabi flow singularity | none
353 | DG/PD | affine Bernstein dim <= 9 | none
354 | DG | isoperimetric profile, transitions at 4 pi/81, 1/pi | none
355 | DG/PD | tangent flow uniqueness | none
356 | DG | RCD and Alexandrov curvature | none
357 | DG | bi-Lipschitz charts at regular RCD points | none
358 | DG | no conjugate points without nonpositive curvature | none
359 | DG | negative Kahler curvature | none
360 | PD/DG | optimal transport regularity, MTW | none
361 | DG | harmonic function dimension counterexample | none
362 | PD | Vlasov-Maxwell global smoothness | none
363 | PD | Boltzmann nonuniqueness | none
364 | PD/PR | Boltzmann limit and fluctuations | none
365 | PD | Calderon-type recovery | none
366 | PD/GM | Mumford-Shah regularity | none
367 | PD | one-phase Bernoulli critical dim 7 | none
368 | PD/AN | Ball-Evans approximation | none
369 | PD | hot spots conjecture | none
370 | PD | Lane-Emden non-existence threshold | none
371 | PD | stable blowup of Schrodinger | none
372 | PD | elasticity uniqueness | none
373 | PD/GM | Coulomb Monge non-attainment | none
374 | PD/GM | Brenier map stability exponent 1/3 | none
375 | PD | De Giorgi dim 8 | none
376 | PD/TCS | universal computation in Navier-Stokes | none
377 | PD | infinity-harmonic C^(1,a) regularity | none
378 | TCS | counting k-SAT in 2^(n/(log n)^(1/2)) | none

## Lead C1 tested (2026-12-04): expectation_threshold_check.py, results/expectation_threshold.log

40 layouts (4 rules x 10 seeds, N = 200, storm40 world), 2,000 random 40%
kills each. Rank correlation with measured loss: first moment mu(0.4)
+0.962; Talagrand fractional cover cost at 0.4 +0.964 (same); fractional
expectation threshold q_f +0.801 (worse); group count +0.724. Verdict:
the expectation threshold does not predict our losses better than the
simple first moment we already use. Side observation: Fly's minimal holder
groups overlap much more than the others' (cover 0.099 vs mu 0.147; q_f 0.71
vs first-moment threshold 0.51): its many groups share a few common
holders. Bears on U2 but does not explain why Fly builds them.
