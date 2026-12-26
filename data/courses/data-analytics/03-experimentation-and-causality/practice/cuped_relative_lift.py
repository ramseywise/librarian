# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy"]
# ///
"""CUPED with a relative lift: a delta-method variance, checked by simulation.

The estimate is (adjusted treatment mean - adjusted control mean) / unadjusted control mean. Its variance is

    Var(L_hat) ~= [ Var(Y_t - theta X_t) / n_t + Var(r Y_c - theta X_c) / n_c ] / mu_c^2,   r = mu_t / mu_c

Derivation. Let N = adjusted difference of means, D = unadjusted control mean, L = mu_t/mu_c - 1, r = 1 + L,
U = Y - theta X. The delta method for a ratio, with theta held fixed, gives

    Var(N/D) ~= [ Var(N) + L^2 Var(D) - 2 L Cov(N, D) ] / mu_c^2

with Var(N) = Var(U_t)/n_t + Var(U_c)/n_c, Var(D) = Var(Y_c)/n_c and
Cov(N, D) = -Cov(U_c, Y_c)/n_c = -[Var(Y_c) - theta Cov(X_c, Y_c)]/n_c. The control-arm terms add up to
(1+L)^2 Var(Y_c) + theta^2 Var(X_c) - 2 theta (1+L) Cov(X_c, Y_c) = Var(r Y_c - theta X_c), which gives the line
above. The formula ignores that theta is estimated; the simulation checks that this costs nothing visible.

The script runs many simulated experiments with a known true
relative lift and counts how often the nominal 95% interval covers it, for three variance formulas:

1. unadjusted ratio (theta = 0);
2. CUPED with the covariance terms carried through the ratio;
3. CUPED with the covariance terms dropped (adjusted absolute SE divided by the control mean).

Run from this folder with: uv run cuped_relative_lift.py
"""
import numpy as np

SEED = 253
N = 2_000          # users per arm
SIMS = 10_000      # simulated experiments
TRUE_LIFT = 0.10   # true relative lift: mu_t / mu_c - 1
Z95 = 1.959964

rng = np.random.default_rng(SEED)


def draw_arm(n: int, lift: float) -> tuple[np.ndarray, np.ndarray]:
    """Pre-period activity x and this month's activity y. Treatment scales the stable part of y only."""
    taste = rng.gamma(0.6, 1 / 0.6, n)                     # stable difference between users, mean 1
    x = rng.poisson(3.0 * taste) + rng.normal(0, 1, n)     # last month, untouched by the treatment
    y = 3.0 * taste * (1 + lift) + rng.normal(0, 3.0, n)   # control mean 3.0
    return x, y


def estimate(xc, yc, xt, yt, adjust: bool, keep_cov: bool = True) -> tuple[float, float]:
    """Relative lift and its standard error. theta is one pooled within-arm slope."""
    n_c, n_t = len(yc), len(yt)
    if adjust:
        sxy = ((xc - xc.mean()) * (yc - yc.mean())).sum() + ((xt - xt.mean()) * (yt - yt.mean())).sum()
        sxx = ((xc - xc.mean()) ** 2).sum() + ((xt - xt.mean()) ** 2).sum()
        theta = sxy / sxx
    else:
        theta = 0.0
    mu_c, mu_t = yc.mean(), yt.mean()
    delta = (mu_t - mu_c) - theta * (xt.mean() - xc.mean())
    lift = delta / mu_c                                    # divide by the UNADJUSTED control mean
    r = mu_t / mu_c
    var_t = np.var(yt - theta * xt, ddof=1) / n_t
    if keep_cov:
        var_c = np.var(r * yc - theta * xc, ddof=1) / n_c  # carries Cov(delta, control mean)
    else:
        var_c = np.var(yc - theta * xc, ddof=1) / n_c      # treats the control mean as a constant
    return lift, np.sqrt((var_t + var_c) / mu_c**2)


# %% 1. One experiment, unadjusted beside adjusted
xc, yc = draw_arm(N, 0.0)
xt, yt = draw_arm(N, TRUE_LIFT)
print(f"1. One experiment, {N:,} users per arm, true relative lift {TRUE_LIFT:+.1%}")
print(f"   corr(pre, post) in control = {np.corrcoef(xc, yc)[0, 1]:.3f}")
for name, adj in [("unadjusted", False), ("CUPED", True)]:
    est, se = estimate(xc, yc, xt, yt, adjust=adj)
    print(f"   {name:<10} lift {est:+.1%}  SE {se:.2%}  95% CI [{est - Z95 * se:+.1%}, {est + Z95 * se:+.1%}]")

# %% 2. Coverage over many experiments
methods = {
    "unadjusted ratio": dict(adjust=False),
    "CUPED, covariance carried": dict(adjust=True),
    "CUPED, covariance dropped": dict(adjust=True, keep_cov=False),
}
est = {m: np.empty(SIMS) for m in methods}
se = {m: np.empty(SIMS) for m in methods}
for i in range(SIMS):
    xc, yc = draw_arm(N, 0.0)
    xt, yt = draw_arm(N, TRUE_LIFT)
    for m, kw in methods.items():
        est[m][i], se[m][i] = estimate(xc, yc, xt, yt, **kw)

print(f"\n2. {SIMS:,} experiments, {N:,} users per arm, true relative lift {TRUE_LIFT:+.1%}, nominal 95% interval")
print(f"   {'method':<27} {'mean est':>9} {'sd of est':>10} {'mean SE':>8} {'coverage':>9}")
cover = {}
for m in methods:
    cover[m] = np.mean(np.abs(est[m] - TRUE_LIFT) <= Z95 * se[m])
    print(f"   {m:<27} {est[m].mean():>9.2%} {est[m].std():>10.2%} {se[m].mean():>8.2%} {cover[m]:>9.1%}")
ratio = est["CUPED, covariance carried"].var() / est["unadjusted ratio"].var()
print(f"   variance of the estimate, CUPED / unadjusted: {ratio:.3f}")
print(f"   Monte Carlo error on a coverage figure: +/-{1.96 * np.sqrt(0.95 * 0.05 / SIMS):.1%}")

assert abs(cover["CUPED, covariance carried"] - 0.95) < 0.01   # the derived variance holds its nominal level
assert abs(cover["unadjusted ratio"] - 0.95) < 0.01
assert cover["CUPED, covariance dropped"] < 0.945              # dropping the covariance terms undercovers
