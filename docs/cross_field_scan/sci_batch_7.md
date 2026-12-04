# Wide search, batch 7: storage systems, P2P measurement, OS, databases, ML systems

Citations are from memory unless marked. "verified" = a web search this session
found the paper and the claim quoted. Only five items were checked.

Not repeated: Janson, Chazan-Miranker, Mitzenmacher, Feller, Little, M/G/inf,
Even-Dar-Mansour, copysets, erasure codes, regenerating codes.

## Candidates

### C1. Carbonite: re-admit returning replicas (F4, U3). Strong on shape, plausible on numbers
- Source: Chun, Dabek, Haeberlen, Sit, Weatherspoon, Kaashoek, Kubiatowicz,
  Morris, "Efficient Replica Maintenance for Distributed Storage Systems",
  NSDI 2006, pp. 45-58. VERIFIED (title, venue, claims below).
- Result, as the paper states it: the system cannot tell a transient failure
  from a lost disk, so it wastes copies; the fix is to keep counting replicas
  that come back (reintegration). Copying starts out driven by transient
  failures and, as returned replicas accumulate, falls toward the rate of
  permanent failures. On a one-year PlanetLab trace (632 hosts, 21,255
  transient failures, 219 disk failures) it keeps all data and uses about 44%
  more traffic than an oracle that only reacts to permanent failure; Total
  Recall and DHash need nearly twice the oracle's traffic. VERIFIED.
- Why it matters: our F4 "slow forgiveness" (ignore a returned player for
  delay D) is the OPPOSITE policy to Carbonite's, so their trace is a
  published measurement of exactly what our U3 table shows: ignoring returners
  inflates copying. Our delay-0 row (9,873) against delay-200 (19,411) is the
  same effect, about 2x, close to Carbonite's "nearly 2x" for systems that do
  not reintegrate. Unverified reading: the 2x agreement may be chance.
- Form: birth-death chain on "number of copies currently reachable", repair
  rate against permanent-failure rate. Companion analysis: Ramabhadran and
  Pasquale, "Analysis of long-running replicated systems", INFOCOM 2006 (exists,
  VERIFIED as a record; content unverified, from memory it gives durability as
  a function of repair rate and replica count). Also Blake and Rodrigues,
  HotOS 2003, "High availability, scalable storage, dynamic peer networks:
  pick two" (unverified): above a churn level, the repair traffic needed
  exceeds any fixed bandwidth, so no replica count works. That is a threshold
  law; U3's jump at delay 800 (92,237) could be our version of crossing it.
- Test (desk, existing data): in results/onoff_return.jsonl compute copying
  per permanent loss as delay rises; check whether it approaches the
  delay-0 floor when returners are counted at once (it should, by Carbonite).
  Then check whether the delay-800 blow-up coincides with repair demand
  exceeding the per-tick growth allowance, which is the Blake-Rodrigues
  threshold.

### C2. Published repair delays and thresholds (F4, F1). Plausible; mostly parameter evidence
- Ford, Labelle, Popovici, Stokely, Truong, Barroso, Grimes, Quinlan,
  "Availability in Globally Distributed Storage Systems", OSDI 2010
  (unverified). Google measured that most node unavailability events are
  short, a fixed wait (I recall 15 minutes) before re-replicating avoids most
  of them, and correlated bursts (a rack or switch) dominate the loss risk,
  not independent failures. Models it with a Markov chain over cells and fits
  correlated failure bursts.
- Ceph: mon_osd_down_out_interval, default 600 s, VERIFIED, plus
  mon_osd_downout_subtree_limit (default rack: do not auto-mark out a whole
  rack) and mon_osd_min_in_ratio (default 0.75: stop marking out once under
  75% remain), both VERIFIED. HDFS dead-node timeout is 2 x recheck interval
  (5 min) + 10 x heartbeat (3 s) = 630 s (unverified, from memory).
- Why it matters: the two Ceph guards are a ready-made answer to F3/F4: when
  many players vanish at once, STOP compensating (do not start a re-replication
  storm), because the loss is probably a correlated group and will come back.
  Total Recall (Bhagwan et al., NSDI 2004, VERIFIED to exist) likewise picks a
  repair threshold from measured host availability rather than repairing
  eagerly. Total Recall's "lazy repair" wording was not confirmed by the search.
- Form: a rule, not a law: compensate only if the fraction missing is below a
  cap; the wait is a quantile of the off-spell distribution.
- Test: add a "storm brake" to the compensation rule (no regrowth while more
  than 25% of players are absent) and see whether the U4 rebound and the
  re-fetch bill in the 40%-storm runs fall. Cheap: one parameter.

### C3. Heavy-tailed sessions and decreasing hazard (F4, U3). Plausible
- Stutzbach and Rejaie, "Understanding churn in peer-to-peer networks", IMC
  2006; Godfrey, Shenker, Stoica, "Minimizing churn in distributed systems",
  SIGCOMM 2006; Schroeder and Gibson, "Disk failures in the real world", FAST
  2007 (all unverified). Measured session lengths in Kademlia/BitTorrent are
  Weibull or log-normal, not exponential, with decreasing hazard: a peer that
  has been up a long time is likely to stay up. Schroeder and Gibson found disk
  replacement times fit Weibull with shape about 0.7-0.8.
- Form: Weibull survival exp(-(t/s)^k), k < 1. Under that, the expected
  cost of an ignored-returner delay grows as a stretched power, not as
  exp(delay / spell). That matches U3's "faster than linear, not
  exp(delay/spell)".
- Test: re-run the on/off simulator with Weibull(k=0.7) or Pareto off-spells
  of the same mean and see whether the delay curve (0, 200, 800) changes shape
  towards the observed ratio (about 2x then 9.5x for rule A). If the
  exponential on/off model gives the observed ratios already, drop this.
- Use: a returning player's trust could scale with how long it was last up
  (Godfrey et al. choose long-lived peers), replacing a fixed delay D.

### C4. RAID rebuild window: loss happens at the instant, not in repair (U6, F3). Plausible
- Form: MTTDL for single-parity RAID is about MTTF^2 / (N (N-1) MTTR): loss
  needs a second failure inside the rebuild window MTTR; with R-fold
  redundancy the rate is a product of R failure terms and R-1 repair windows.
  Elerath and Pecht (DSN 2007, unverified) show latent sector errors add a
  term that exceeds the window term, and Schroeder-Gibson/Pinheiro (Google
  disk study, FAST 2007, unverified) show real failures are correlated and not
  exponential, so the textbook figure is far too optimistic.
- Mapping: U6 says all losses happen on the storm tick and never during
  repair. In the MTTDL form that is the regime MTTR small compared with the
  storm: the window term vanishes and only the "instantaneous shock" term is
  left, which is the burst probability. This is the same conclusion as batch 6
  C3 (ruin theory), arrived at from storage. It is a consistency check, not a
  new law.
- Test: lengthen repair time (limit growth per tick) in the 40%-storm runs and
  confirm that losses start appearing DURING repair once repair time is long
  enough. The crossover repair time is the RAID window. If it never appears,
  U6 is fully explained by the shock alone.

### C5. Repair prioritisation: most-endangered first (F1, F4). Plausible; a rule to try
- HDFS keeps under-replicated blocks in priority queues, with blocks that have
  one replica repaired before blocks that have more (unverified, from the
  NameNode UnderReplicatedBlocks design). Ceph recovery likewise orders by
  degradation. This is repair scheduling, as a scheduling rule rather than a
  code.
- Mapping: when many players see cells below R after a storm, each should
  regrow for the thinnest cell it can reach first, not for all. In rule
  terms: growth chosen by lowest coverage, ties broken by the cell closest to
  home. It also reduces the double-regrow overshoot (U4) because only the
  thinnest cells get fresh holders.
- Test: compare "regrow to nearest deficient cell" with "regrow to thinnest
  cell" on the existing storm scenarios; measure time below R and rebound.

### C6. Phi-accrual and gray failure: replace fixed delays by a suspicion level (F4). Weak to plausible
- Hayashibara, Defago, Yared, Katayama, "The phi accrual failure detector",
  SRDS 2004, pp. 66-78. VERIFIED. Output is a continuous suspicion level,
  phi = -log10 of the chance that a heartbeat is this late, fitted to the
  recent inter-arrival distribution (used in Cassandra and Akka).
- Huang et al., "Gray failure: the Achilles' heel of cloud-scale systems",
  HotOS 2017 (unverified): the failure is "differential observability":
  different observers see different state, so there is no single true
  up/down. Fits F1's stale, different views but only in words.
- Mapping: F (delay to notice) and D (delay to forgive) could both be one
  tunable level of surprise against that player's own history, not a
  fixed number. Only the idea transfers; the formula (a normal fit to
  heartbeat gaps) does not describe a two-state chain.
- Test: replace D with "forgive when the returner has been back longer than
  a quantile of its own past on-spells" and see U3 cost at delay 200/800.

## Near misses

- Dynamo / Cassandra hinted handoff, sloppy quorums (DeCandia et al., SOSP
  2007): hints are held for a limited window (Cassandra default 3 hours,
  unverified) then dropped and left to repair. An engineering datum for D; no
  formula.
- TinyLFU / W-TinyLFU cache admission (Einziger, Friedman, Manes, 2017): admit
  a candidate only if its frequency beats the victim's, with counters halved
  periodically. Halving is a neat aging trick but nothing in F1-F5 is a
  frequency count.
- LOCKSS (Maniatis et al., SOSP 2003 / TOCS 2005): rate-limited polls and a
  refractory period after a vote; that is dead time again (already covered by
  Feller) and the defence is against adversaries, not churn.
- BitTorrent swarm availability and bundling (Menasche, Rocha, Li, Towsley,
  Venkataramani, CoNEXT 2009; unverified): unavailability is a busy-period
  question of an M/G/inf queue. Already covered by the M/G/inf and Little
  checks.
- Rarest-first piece selection (Cohen 2003): "most endangered first", folded
  into C5.
- Lottery and stride scheduling (Waldspurger and Weihl 1994): proportional-
  share by tickets; no leaving decision, no stale picture.
- Work stealing (Blumofe and Leiserson 1999): a thief steals from a random
  victim; the stale-state herd question is Mitzenmacher again.
- Thundering herd / retry jitter (exponential backoff with jitter, AWS
  Architecture Blog 2015): randomised delay is the damped-leaving rule again.
- Federated learning with intermittent clients (McMahan 2017; MIFA, Gu et al.
  2021, unverified): reuse a missing client's last update. Same flavour as
  Carbonite's reuse of returners but no coverage condition.
- Stragglers and backup workers in synchronous SGD (Chen et al. 2016) and
  elastic training: wait for the first N-b of N; no per-cell safety floor.
- Regenerating codes and erasure repair bandwidth: skipped by instruction.
- Software reliability growth models (Goel-Okumoto, Musa): non-homogeneous
  Poisson with decaying intensity; looks like U4's shrinking rebounds but
  there is nothing for the failure rate to decay against here.
- Information theory of storage under churn (Dimakis et al. 2010 cut-set
  bound): that is the regenerating codes result.
- Hierarchical placement (Ceph CRUSH failure domains, HDFS rack awareness):
  F3's correlated groups, same as copyset-type work already known.
- RAID declustering (Holland and Gibson 1992): spreads the rebuild load to
  shorten the window; touches C4's window, no new maths.

## Coverage list

- RAID rebuild windows, MTTDL: C4
- Ceph CRUSH, placement groups, down-out interval and guards: C2
- HDFS rack placement, dead-node timeout, replication priority queues: C2, C5
- Dynamo/Cassandra hinted handoff, sloppy quorums: near miss
- Re-replication storm and delay before repair (Google, Ceph, HDFS): C2
- Repair scheduling for erasure-coded stores: C5 (codes skipped)
- BitTorrent availability, rarest-first, seed departure: near miss
- Kademlia/BitTorrent session-length distributions: C3
- Total Recall: C2 (exists; lazy repair claim unconfirmed)
- Carbonite: C1 (verified)
- LOCKSS digital preservation: near miss
- CDN and cache admission (TinyLFU): near miss
- Lottery/stride scheduling, work stealing: near misses, nothing
- Stale-load balancing, thundering herd: near misses (covered by Mitzenmacher)
- Lease-based membership: nothing new beyond C6 (lease length is D)
- Phi-accrual and gray failure: C6
- Federated learning, stragglers, elastic training: near misses, nothing
- Information theory of storage with churn: nothing beyond the known codes
- Software reliability growth models: near miss

## Best next step

Run C1's check on the existing onoff_return.jsonl (no new simulation), then
try the C2 storm brake and C5 thinnest-first rules, which are one-parameter
changes. C3 is a one-line change to the off-spell generator.
