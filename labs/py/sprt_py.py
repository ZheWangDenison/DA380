
# labs/py/sprt_py.py
import argparse, numpy as np
import matplotlib.pyplot as plt

def sprt_single(p_true,
                p0=0.5, p1=0.7,
                alpha=0.05, beta=0.10,
                max_n=500,
                seed=123):
    rng = np.random.default_rng(seed)
    A = (1 - beta) / alpha
    B = beta / (1 - alpha)
    logA = np.log(A); logB = np.log(B)
    logLR = 0.0; n = 0; k = 0
    hist_n, hist_loglr = [], []
    while n < max_n:
        x = rng.binomial(1, p_true)
        n += 1; k += x
        logLR += np.log(p1 / p0) if x == 1 else np.log((1 - p1) / (1 - p0))
        hist_n.append(n); hist_loglr.append(logLR)
        if logLR >= logA: decision = "Reject H0 (accept H1)"; break
        if logLR <= logB: decision = "Fail to reject H0"; break
    else:
        decision = "Max N reached (no crossing): default to Fail to reject H0"
    return {"n": n, "k": k, "logLR": logLR, "decision": decision,
            "history": {"n": np.array(hist_n), "logLR": np.array(hist_loglr)},
            "thresholds": {"logA": logA, "logB": logB}}

def sprt_sim(n_sims, p_true,
             p0=0.5, p1=0.7, alpha=0.05, beta=0.10, max_n=500):
    Ns = np.empty(n_sims, dtype=int); rejections = np.empty(n_sims, dtype=bool)
    for s in range(n_sims):
        out = sprt_single(p_true, p0, p1, alpha, beta, max_n, seed=1+s)
        Ns[s] = out["n"]; rejections[s] = ("Reject H0" in out["decision"])
    return {"mean_N": Ns.mean(), "median_N": np.median(Ns),
            "prop_reject": rejections.mean(), "Ns": Ns}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true")
    args = ap.parse_args()

    if args.demo:
        out = sprt_single(0.7, seed=42)
        print(out["decision"], "at n =", out["n"])
        plt.figure()
        plt.plot(out["history"]["n"], out["history"]["logLR"], linewidth=2)
        plt.axhline(out["thresholds"]["logA"], linestyle="--")
        plt.axhline(out["thresholds"]["logB"], linestyle="--")
        plt.xlabel("n (number of flips)"); plt.ylabel("log LR (H1/H0)")
        plt.title("SPRT running logLR with thresholds"); plt.grid(True); plt.show()
