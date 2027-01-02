"""The Cronus simulator: lineages as mortal individuals in a planetary metapopulation.

Bradshaw & Brook (2009) sketch, in words, a biosphere whose "individuals" are
species, whose births are speciations, whose deaths are extinctions, whose
subpopulations are biogeographic realms, and whose resource is a fixed energy
supply. The essay prints no equations or model parameters, so every rule here is
our formalisation. The choices and reasons are in models/cronus/pilot.md. This is the historical fixed-step pilot.

Three knobs carry the argument:

c  zero-sum coupling. How strongly a population's share of finite energy governs
   its chance of speciating (up) or dying (down). c = 0 decouples the two: rates
   ignore standing diversity and richness is a random walk. c > 0 is Cronus.
g  biotic feedback on the environment. g > 0 damps environmental excursions
   (Gaia); g < 0 amplifies them (Medea); g = 0 leaves them alone (Cronus).
s  sensitivity of all rates to environmental stress, whatever the diversity.

Nothing here imposes a logistic or a carrying capacity on species number. The
share-dependent hazards supply a restoring force when c is positive.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
from numba import njit

Z_MAX = 3.0  # abiotic limit on stress: energy capture never falls below exp(-Z_MAX**2/2) ~ 1.1 %


@dataclass(frozen=True)
class Params:
    c: float = 0.5            # zero-sum coupling exponent
    g: float = 0.0            # biotic feedback: >0 Gaia, 0 Cronus, <0 Medea (g < -1 is self-destabilising)
    s: float = 0.5            # sensitivity of rates to environmental stress
    lam0: float = 0.10        # speciation rate per population at unit share, per Myr
    mu0: float = 0.10         # extinction rate per population at unit share, per Myr
    K: float = 1000.0         # planetary energy budget, in units of one reference population
    R: int = 4                # biogeographic realms
    m: float = 0.02           # dispersal (new-realm colonisation) rate per population, per Myr
    kappa: float = 0.5        # abiotic decay rate of environmental stress, per Myr
    sig_env: float = 0.15     # diffuse environmental noise, per sqrt(Myr)
    shock_rate: float = 0.02  # external shocks (impacts, flood basalts) per Myr
    shock_mean: float = 0.8   # mean size of an exponential shock, in units of z
    sig_n: float = 0.1        # Red Queen drift in relative abundance, per sqrt(Myr)
    allee: float = 0.0        # energy share below which extinction risk climbs steeply (0 = off)
    k_trend: float = 0.0      # d ln K / dt, per Myr
    turn_trend: float = 0.0   # d ln(turnover) / dt, per Myr (applies to lam0 and mu0 alike)
    init: float = 1.0         # starting diversity, as a fraction of the calibrated equilibrium
    T: float = 485.0          # run length, Myr
    dt: float = 0.25          # time step, Myr

    def with_(self, **kw) -> "Params":
        return replace(self, **kw)


@dataclass
class World:
    params: Params
    t: np.ndarray             # time axis, Myr since start
    richness: np.ndarray      # living lineages
    pops: np.ndarray          # living populations (lineage x realm)
    energy: np.ndarray        # planetary energy capture as a fraction of its unstressed value
    stress: np.ndarray        # signed environmental departure from optimum, averaged over realms
    shocks: np.ndarray        # external shock size at each step (0 = none)
    n_spec: np.ndarray        # speciations per step
    n_ext: np.ndarray         # lineage extinctions per step
    birth: np.ndarray         # lineage birth times
    death: np.ndarray         # lineage death times (inf = alive at the end)
    parent: np.ndarray        # index of the parent lineage (-1 = founder)
    abundance: np.ndarray     # final abundances of living populations
    exploded: bool            # True if richness outgrew the array (unbounded worlds can)
    p_ref: float              # populations in a full, unstressed biosphere (B = 1)

    @property
    def origination(self) -> np.ndarray:
        """Per-lineage speciation rate, per Myr."""
        return self.n_spec / np.maximum(self.richness, 1) / self.params.dt

    @property
    def extinction(self) -> np.ndarray:
        """Per-lineage extinction rate, per Myr."""
        return self.n_ext / np.maximum(self.richness, 1) / self.params.dt


@njit(cache=True)
def _run(seed, c, g, s, lam0, mu0, K, R, m, kappa, sig_env, shock_rate, shock_mean,
         sig_n, allee, k_trend, turn_trend, init, T, dt, burn, max_pop, max_lin):
    np.random.seed(seed)
    nstep = int(round(T / dt))
    nburn = int(round(burn / dt))
    n = np.empty(max_pop)                      # abundance, as a share of unstressed energy
    lin = np.empty(max_pop, np.int64)
    rea = np.empty(max_pop, np.int64)
    birth = np.zeros(max_lin)
    death = np.full(max_lin, np.inf)
    parent = np.full(max_lin, -1, np.int64)
    npop = np.zeros(max_lin, np.int64)
    occ = np.zeros((max_lin, R), np.bool_)     # which realms each lineage occupies

    richness = np.zeros(nstep, np.int64)
    pops = np.zeros(nstep, np.int64)
    energy = np.zeros(nstep)
    stress_out = np.zeros(nstep)
    shocks = np.zeros(nstep)
    n_spec = np.zeros(nstep, np.int64)
    n_ext = np.zeros(nstep, np.int64)

    P = max(R, int(0.5 * K))
    L = P
    alive = P
    for i in range(P):
        n[i] = np.random.exponential(1.0)
        lin[i] = i
        rea[i] = i % R
        npop[i] = 1
        occ[i, i % R] = True

    z = np.zeros(R)
    eps = np.ones(R)
    tot = np.zeros(R)
    sq = np.sqrt(dt)
    exploded = False

    # Calibration: run first with a benign, feedback-free environment. The mean number of
    # populations over its last third is P_ref, the "full biosphere" that scales feedback.
    P_ref = float(P)
    acc = 0.0
    nacc = 0

    for it in range(nburn + nstep):
        step = it - nburn
        burning = step < 0
        t = max(step, 0) * dt
        if step == 0:
            if nacc > 0:
                P_ref = acc / nacc
            j = 0
            for l in range(L):                 # restart the lineage ledger
                npop[l] = 0
                occ[l, :] = False
                death[l] = np.inf
                birth[l] = 0.0
                parent[l] = -1
            relabel = np.full(L, -1, np.int64)
            L = 0
            for i in range(P):
                old = lin[i]
                if relabel[old] == -1:         # each founder lineage survives with chance `init`
                    if init >= 1.0 or np.random.random() < init:
                        relabel[old] = L
                        L += 1
                    else:
                        relabel[old] = -2
                if relabel[old] >= 0:
                    n[j] = n[i]
                    lin[j] = relabel[old]
                    rea[j] = rea[i]
                    npop[lin[j]] += 1
                    occ[lin[j], rea[j]] = True
                    j += 1
            P = j
            alive = L
        Kt = K * np.exp(k_trend * t)
        turn = np.exp(turn_trend * t)
        lam_t = lam0 * turn
        mu_t = mu0 * turn

        # --- environment: abiotic decay, biotic feedback, noise, external shocks
        B = P / (P_ref * Kt / K)
        rate = kappa * (1.0 + g * B)
        common = np.random.normal()
        M = 0.0
        if not burning and np.random.random() < shock_rate * dt:
            M = np.random.exponential(shock_mean)
        sgn = 1.0 if np.random.random() < 0.5 else -1.0
        decay = np.exp(-rate * dt)
        for r in range(R):
            z[r] = z[r] * decay + sig_env * sq * (0.7071 * common + 0.7071 * np.random.normal())
            if M > 0:
                z[r] += sgn * M * np.exp(0.3 * np.random.normal())
            z[r] = min(max(z[r], -Z_MAX), Z_MAX)
            if burning:
                z[r] = 0.0
            eps[r] = np.exp(-0.5 * z[r] * z[r])

        # --- Red Queen: relative abundances drift, then share a fixed total
        tot[:] = 0.0
        for i in range(P):
            n[i] *= np.exp(sig_n * sq * np.random.normal())
            tot[rea[i]] += n[i]
        for i in range(P):
            n[i] *= Kt / R / tot[rea[i]]
        if burning and it >= 2 * nburn // 3:
            acc += P
            nacc += 1

        # --- birth, death, dispersal of populations
        P0 = P
        ns = 0
        ne = 0
        dead = 0
        for i in range(P0):
            r = rea[i]
            crowd = n[i] ** c if c != 0.0 else 1.0
            stress = eps[r] ** s if s != 0.0 else 1.0
            lam = lam_t * stress * crowd
            mu = mu_t / (stress * crowd)
            if allee > 0.0:
                q = allee / (n[i] * eps[r])
                mu *= 1.0 + q * q
            u = np.random.random()             # competing risks: die, speciate or neither
            p_any = 1.0 - np.exp(-(lam + mu) * dt)
            p_die = p_any * mu / (lam + mu) if lam + mu > 0.0 else 0.0
            if u < p_die:
                l = lin[i]
                npop[l] -= 1
                occ[l, r] = False
                if npop[l] == 0:
                    death[l] = t + dt * np.random.random()
                    ne += 1
                    alive -= 1
                lin[i] = -1
                dead += 1
                continue
            if u < p_any:
                if P >= max_pop or L >= max_lin:
                    exploded = True
                    break
                f = np.random.random()
                n[P] = n[i] * f
                n[i] *= 1.0 - f
                lin[P] = L
                rea[P] = r
                birth[L] = t + dt * np.random.random()
                parent[L] = lin[i]
                npop[L] = 1
                occ[L, r] = True
                L += 1
                P += 1
                ns += 1
                alive += 1
            if m > 0.0 and R > 1 and np.random.random() < 1.0 - np.exp(-m * dt):
                to = np.random.randint(R)
                l = lin[i]
                if not occ[l, to]:
                    if P >= max_pop:
                        exploded = True
                        break
                    n[P] = 0.1 * n[i]
                    lin[P] = l
                    rea[P] = to
                    npop[l] += 1
                    occ[l, to] = True
                    P += 1
        if dead > 0:                           # compact the arrays
            j = 0
            for i in range(P):
                if lin[i] >= 0:
                    n[j] = n[i]
                    lin[j] = lin[i]
                    rea[j] = rea[i]
                    j += 1
            P = j

        if exploded:
            break  # incomplete step, the world is flagged
        if burning:
            if P == 0:
                break
            continue
        shocks[step] = M
        richness[step] = alive
        pops[step] = P
        energy[step] = eps.mean()
        stress_out[step] = z.mean()
        n_spec[step] = ns
        n_ext[step] = ne
        if P == 0:
            break  # record the final deaths before stopping

    # Survivors take up the energy freed in the last step, so the books close.
    tot[:] = 0.0
    for i in range(P):
        tot[rea[i]] += n[i]
    for i in range(P):
        n[i] *= Kt / R / tot[rea[i]]

    return (richness, pops, energy, stress_out, shocks, n_spec, n_ext, birth[:L].copy(),
            death[:L].copy(), parent[:L].copy(), n[:P].copy(), exploded, P_ref)


def simulate(params: Params = Params(), seed: int = 0, headroom: float = 8.0) -> World:
    """Run one world. `headroom` caps richness at that multiple of the final K."""
    p = params
    k_end = p.K * max(1.0, np.exp(p.k_trend * p.T))
    max_pop = int(headroom * k_end) + 100
    turn = max(1.0, np.exp(p.turn_trend * p.T))
    burn = float(np.clip(3.0 / (2.0 * p.c * p.lam0), 60.0, 400.0)) if p.c > 0 and p.lam0 > 0 else 0.0
    max_lin = int(4 * k_end * (4 + 2 * p.lam0 * turn * (p.T + burn))) + 1000
    out = _run(seed, p.c, p.g, p.s, p.lam0, p.mu0, p.K, p.R, p.m, p.kappa, p.sig_env,
               p.shock_rate, p.shock_mean, p.sig_n, p.allee, p.k_trend, p.turn_trend,
               p.init, p.T, p.dt, burn, max_pop, max_lin)
    t = np.arange(len(out[0])) * p.dt
    return World(p, t, *out)
