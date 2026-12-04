# Batch 6: MSC 81, 82, 83, 85, 86, 90, 91, 92, 93, 94

81 quantum theory: nothing.
83 relativity and gravitation: nothing.
85 astronomy and astrophysics: nothing.
86 geophysics: nothing.
90 operations research: nothing new (delayed-feedback online learning, Weinberger-Ordentlich 2002 and Quanrud-Khashabi 2015, is a step-size-versus-delay bound of the same kind as the known delay stability results).
93 systems and control: nothing (event-triggered and deadband control are design recipes, not theorems that fit F1-F5; consensus is excluded).
94 information theory: nothing (Capetanakis tree algorithms and Aloha stability need a shared clock and instant ternary feedback; F2 has neither; they fit only the j=1 case and I would not bet on them).
92 biology: nothing beyond Afek et al. (Bonabeau response thresholds and quorum sensing are models with simulations, not theorems; persister switching, Kussell-Leibler 2005, is a different question from F4).

## Candidate 1. Damped concurrent migration in congestion games

Branch: 91 (with 68-adjacent flavour). Result: Even-Dar and Mansour, "Fast convergence of selfish rerouting", SODA 2005, and Berenbrink, Friedetzky, Goldberg, Goldberg, Hu, Martin, "Distributed selfish load balancing", SODA 2006 (SICOMP 2007). I am confident of the papers, not of the exact round bounds.
Statement: many players move at the same moment on the same stale snapshot. If each mover moves with probability proportional to the relative gain (about (load - average)/load, scaled by 1 over the elasticity of the cost function), the expected potential drops every round, no resource is overshot, and convergence takes polylog(n) rounds. Undamped "everyone with a gain moves" oscillates. Also, plain asynchronous best response always converges (Rosenthal potential).
Fingerprint: F5, and F2 in its relaxed form.
Mapping: a cell with coverage c > R is a resource with excess c-R. The c holders are the simultaneous movers. A holder that leaves with probability (c-R)/c makes the expected leave count exactly the excess, instead of c-R+1 players all leaving together. The 1/elasticity cap is the rule for how hard a stale picture may be trusted. Here the elasticity is how much one leaver changes the others' view, which is 1 per cell.
Prediction: in an F1 simulator with delay L, replace "leave if I see at least R+1 copies" with "leave with probability min(1, (c-R)/c * 1/(1+L*rate))", where rate is the per-step action rate. Expect the time below R and the number of cells that hit R-2 to fall sharply. Expect the total length to rise only slightly, and the effect to grow with L. Also check the ratio of stall time to overshoot as the damping factor goes from 0 to 1, since the theorem says there is a threshold.
Strongest reason it is false: it is only the standard randomised-backoff idea in game-theory dress. Mitzenmacher's herding result is already known, and for F2 a randomised rule can give P(more than j leave) of about 1/2, so it never gives the hard "never more than j" guarantee. It helps F1 and F5, not F2.

## Candidate 2. Period-2 theorem for synchronous threshold networks

Branch: 82 / 92 (neural and Ising threshold dynamics; also filed under 68Q80). Result: Goles and Olivos 1981, "Periodic behaviour of generalized threshold functions", Discrete Math 30; also Goles-Martinez, "Neural and Automata Networks" (1990). Citation details are from memory.
Statement: a network of threshold units with symmetric interaction weights (any sign) has only fixed points and 2-cycles under fully parallel update. Under sequential update it has only fixed points. Both follow from an explicit Lyapunov (energy) function, and the result carries over to a bounded delay with a known period bound (I am unsure of the exact delay statement).
Fingerprint: F5, and F1 (stale views = parallel update).
Mapping: two players are coupled when their blocks overlap. The coupling is symmetric and negative, since each one's presence tells the other it may leave. "Leave when I see at least R+1" is a threshold unit. Parallel update on a one-step-old picture is the synchronous case. The "all grow, then all shrink" oscillation is the 2-cycle predicted. Random sequential updates are the asynchronous case, and for it the theorem gives a monotone energy and a fixed point.
Prediction: with L=1 and all players acting at once, the simulator should show exactly period-2 oscillation (never longer) on any overlap pattern. With random single-player updates it should reach a fixed point. For larger L expect cycles of period dividing about L+1. The energy function suggests a fix: updating only a random independent set of players per round (no two overlapping) removes the oscillation. Test it as "only players whose home cells are at least one block length apart may act in a given round".
Strongest reason it is false: F1 has multi-level block sizes, a coverage requirement R greater than 1, vanishing players, and a rule that is not a pure symmetric threshold (the grow rule is triggered by low coverage, which adds a second threshold). So the energy argument may fail. The theorem is also close to something already known, since F5 is "synchronous delayed feedback oscillates". What it adds is the exact period bound and an independent-set update fix.
