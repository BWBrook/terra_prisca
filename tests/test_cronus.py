"""Checks against results that are known independently of the simulator."""
import numpy as np
import pytest

from terra_prisca.cronus import fossil, theory
from terra_prisca.cronus.model import Params, simulate

QUIET = dict(shock_rate=0.0, sig_env=0.0, g=0.0)


def test_same_seed_same_world():
    a, b = simulate(Params(T=60), 7), simulate(Params(T=60), 7)
    assert np.array_equal(a.richness, b.richness) and np.array_equal(a.birth, b.birth)


def test_ledger_balances():
    w = simulate(Params(T=100), 3)
    assert np.isinf(w.death).sum() == w.richness[-1]
    assert np.all(w.death >= w.birth)
    founders = (w.parent == -1).sum()
    assert founders + w.n_spec.sum() - w.n_ext.sum() == w.richness[-1]


def test_energy_is_conserved():
    p = Params(T=50, k_trend=0.002)
    w = simulate(p, 1)
    assert w.abundance.sum() == pytest.approx(p.K * np.exp(p.k_trend * (p.T - p.dt)), rel=1e-9)


def test_decoupled_world_is_a_birth_death_process():
    p = Params(c=0, s=0, m=0, K=1000, T=50, lam0=0.1, mu0=0.1, **QUIET)
    n = np.array([simulate(p, i).richness[-1] for i in range(400)])
    var = 500 * 2 * 0.1 * 50
    assert abs(n.mean() - 500) < 4 * np.sqrt(var / 400)
    assert n.var() == pytest.approx(var, rel=0.25)


def test_coupled_world_recovers_at_the_predicted_pace():
    p = Params(c=0.5, s=0, m=0, R=1, K=3000, lam0=0.1, mu0=0.1, T=60, init=0.3, **QUIET)
    runs = [simulate(p, i) for i in range(8)]
    eq = simulate(p.with_(init=1.0, T=200), 99)
    turnover = eq.n_spec.sum() / eq.richness.sum() / p.dt
    x = np.mean([np.log(w.richness / w.p_ref) for w in runs], axis=0)
    pred = theory.recovery_curve(x[0], p.c, turnover, runs[0].t)
    assert np.sqrt(np.mean((x - pred) ** 2)) < 0.06


def test_life_destabilises_its_environment_only_below_g_crit():
    p = Params(shock_rate=0.0, sig_env=0.05, kappa=0.5, T=300)
    calm = simulate(p.with_(g=-0.7), 5).energy[400:].mean()
    wild = simulate(p.with_(g=-1.8), 5).energy[400:].mean()
    assert calm > 0.95 and wild < 0.9


def test_rates_by_hand():
    # A spans bins 0-2, B 0-1, C 1-2, D bin 1 only; bins last 2 Myr
    first, last = np.array([0, 0, 1, 1]), np.array([2, 1, 2, 1])
    N, p, q = fossil.rates(first, last, np.array([0.0, 2.0, 4.0, 6.0]))
    assert list(N) == [0, 2, 2]
    assert q[1] == pytest.approx(-np.log(1.5 / 2.5) / 2)
    assert p[1] == pytest.approx(-np.log(1.5 / 2.5) / 2)


def test_perfect_sampling_returns_true_ranges():
    edges = np.arange(0, 101, 5.0)
    w = simulate(Params(T=100), 2)
    f, l = fossil.sample_record(w.birth, w.death, edges, 1e6, 0, 0, np.random.default_rng(0))
    pf, pl = fossil.perfect_record(w.birth, w.death, edges)
    assert np.array_equal(f, pf) and np.array_equal(l, pl)
    assert np.array_equal(f, np.minimum((w.birth // 5).astype(int), 19))
    assert (l == 20).sum() == w.richness[-1]


def test_pilot_records_the_terminal_extinction():
    p = Params(c=0, K=4, R=1, m=0, T=3, dt=0.5, lam0=0, mu0=1e5, **QUIET)
    w = simulate(p, seed=12)
    assert not w.exploded and w.richness.sum() == 0
    assert w.n_ext[0] == w.n_ext.sum() == len(w.death) == 2
    assert np.all(w.death < p.dt)
    assert w.energy[0] == 1
