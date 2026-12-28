# First-cover eligibility with dependent polling failures

[Draft 09 §6.4.4](https://www.ietf.org/archive/id/draft-ietf-plants-merkle-tree-certs-09.html#section-6.4.4) fixes the first landmark whose tree size covers the entry. Other active landmarks can coexist. We study one certificate and its fixed required subtree. This is a workload calculation using classical union bounds. Priority for the combined model is unresolved.

## Assumptions

The entry is issued at zero and remains valid to D. The wait U to first cover is uniform on [0,T] and the handshake age H is uniform on [0,D], independently. Publication follows allocation immediately. The server is ready at U. The landmark remains active through D. Every R hours the client polls with an independent uniform initial phase. Each potential poll retrieves the matching validated subtree with marginal probability p conditional on timing. Retention and correct signaling last through the handshake. All other validation conditions are assumed met. Ineligibility means that the relative form cannot be used. Standalone availability is a separate assumption.

## Result

Before publication, eligibility is zero. For a = H − U in [0,D] the unconditional density is w(a) = min(T,D−a)/(TD), by intersecting the allowed interval for U with [0,D−a]. Its integral is the publication probability. Normalizing it would change the denominator.

At age a write a/R = n + f, with n integer and 0 ≤ f < 1. The poll count K is n or n+1 with probabilities 1−f and f. Define three functions of k.

- Lower L(k) equals zero for k=0 and p otherwise.
- Independent I(k) = 1 − (1−p)^k.
- Upper V(k) = min(kp,1).

For each function b the overall probability equals the integral from 0 to D of w(a) times [(1−f)b(n)+f b(n+1)]. eligibility.py integrates these piecewise quadratics exactly for rational inputs.

For k positive, the union contains any single success and has probability at most the sum of the marginals capped at one. One shared Bernoulli outcome attains L for every prefix. To attain V draw one uniform point on the unit circle and let poll j succeed if it falls in [(j−1)p,jp) modulo one. The first k arcs cover min(kp,1). Both constructions work for every count with one joint process each, so integrating preserves sharpness. Capping the expected count instead can overestimate the upper endpoint. At p=0.6 and a/R=1.5 it gives 0.9 instead of 0.8.

## Example and independent derivation

For D=24, T=6, R=4 hours and p=3/5, publication occurs before 7/8 of handshakes. The bounds are 19/40 and 29/40. Independence gives 255851/375000. The 25 percentage point spread comes solely from the dependence structure.

An alternative calculation uses t(j) = P(K ≥ j). Write z = D−(j−1)R and C(x) = max(x,0)^3. Integrating the residual time after publication and first poll phase yields

    t(j) = [C(z) − C(z−T) − C(z−R) + C(z−T−R)] / (6 D T R).

The six nonzero tails are 19/24, 5/8, 11/24, 7/24, 55/432 and 1/54. Summing t(j) times b(j)−b(j−1) independently reproduces all three probabilities. No deployment traces were used. Timing-dependent failures, client eviction, partial updates or server lag require revised assumptions.
