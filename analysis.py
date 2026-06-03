"""
analysis.py – Parameter Sensitivity & Strategy Analysis
========================================================
Provides higher-level experiments by wrapping the simulation engine.

Functions:
  - parameter_sensitivity_analysis(param_grid)
  - strategy_comparison()
  - convergence_analysis(a, N, p, max_n)

Dependencies: simulation.py (monte_carlo_simulation,
               calculate_theoretical_probability,
               calculate_expected_rounds)
"""

from typing import Dict, List, Any, Optional, Tuple, Union
import math

from simulation import (
    monte_carlo_simulation,
    calculate_theoretical_probability,
    calculate_expected_rounds,
    simulate_single_game,
)


# ---------------------------------------------------------------------------
# Strategy presets (as described in the paper)
# ---------------------------------------------------------------------------
PREDEFINED_STRATEGIES = {
    "Conservative": {"label": "Conservative (a=80, N=100, p=0.48)", "a": 80, "N": 100, "p": 0.48},
    "Aggressive":   {"label": "Aggressive (a=20, N=100, p=0.48)",   "a": 20, "N": 100, "p": 0.48},
    "Casino":       {"label": "Casino (a=50, N=100, p=0.45)",       "a": 50, "N": 100, "p": 0.45},
    "Smart":        {"label": "Smart (a=50, N=100, p=0.52)",        "a": 50, "N": 100, "p": 0.52},
}


# ---------------------------------------------------------------------------
# 1. Parameter Sensitivity Analysis
# ---------------------------------------------------------------------------
def parameter_sensitivity_analysis(
    p_range: Optional[Tuple[float, float, float]] = None,
    a_range: Optional[Tuple[int, int, int]] = None,
    N_range: Optional[Tuple[int, int, int]] = None,
    base_a: int = 50,
    base_N: int = 100,
    base_p: float = 0.5,
    n_simulations: int = 2000,
    vary_param: str = "p",
) -> Dict[str, Any]:
    """
    Sweep one parameter while fixing the others, computing theoretical and
    simulated bankruptcy rates at each point.

    Parameters
    ----------
    p_range : (start, stop, num_points)  e.g. (0.3, 0.7, 20)
    a_range : (start, stop, num_points)  e.g. (10, 90, 17)
    N_range : (start, stop, num_points)  e.g. (100, 1000, 19)
    base_a, base_N, base_p : fixed values when sweeping another parameter.
    n_simulations : int – number of Monte Carlo runs per grid point.
    vary_param : str – which parameter to vary ("p", "a", "N").

    Returns
    -------
    dict with keys:
        "x_values"          : list of the varied parameter values (alias for param_values)
        "y_simulated"       : list of simulated bankruptcy rates (alias for simulated_rates)
        "y_theoretical"     : list of theoretical bankruptcy probabilities (alias for theoretical_rates)
        "param_values"      : list of the varied parameter values
        "simulated_rates"   : list of simulated bankruptcy rates
        "theoretical_rates" : list of theoretical bankruptcy probabilities
        "avg_rounds_list"   : list of average round lengths per point
        "vary_param"        : name of the varied parameter
        "fixed_params"      : dict of the fixed parameter values
    """
    if vary_param == "p":
        if p_range is None:
            start, stop, n_pts = 0.3, 0.7, 21
        else:
            start, stop, n_pts = p_range
        param_values = _linspace(start, stop, n_pts)
        simulated_rates: List[float] = []
        theoretical_rates: List[float] = []
        avg_rounds_list: List[float] = []

        for p_val in param_values:
            res = monte_carlo_simulation(base_a, base_N, p_val, n_simulations)
            simulated_rates.append(res["bankruptcy_rate"])
            theoretical_rates.append(res["theoretical_prob"])
            avg_rounds_list.append(res["avg_rounds"])

        return {
            # New keys for app.py compatibility
            "x_values": param_values,
            "y_simulated": simulated_rates,
            "y_theoretical": theoretical_rates,
            # Original keys for backward compatibility
            "param_values": param_values,
            "simulated_rates": simulated_rates,
            "theoretical_rates": theoretical_rates,
            "avg_rounds_list": avg_rounds_list,
            "vary_param": "p",
            "fixed_params": {"a": base_a, "N": base_N},
        }

    elif vary_param == "a":
        if a_range is None:
            start, stop, n_pts = 10, 90, 17
        else:
            start, stop, n_pts = a_range
        # Integer steps
        param_values = list(range(start, stop + 1, max(1, (stop - start) // max(1, n_pts - 1))))
        # Ensure we don't exceed the range
        param_values = [v for v in param_values if v < base_N]
        simulated_rates = []
        theoretical_rates = []
        avg_rounds_list = []

        for a_val in param_values:
            res = monte_carlo_simulation(a_val, base_N, base_p, n_simulations)
            simulated_rates.append(res["bankruptcy_rate"])
            theoretical_rates.append(res["theoretical_prob"])
            avg_rounds_list.append(res["avg_rounds"])

        return {
            # New keys for app.py compatibility
            "x_values": param_values,
            "y_simulated": simulated_rates,
            "y_theoretical": theoretical_rates,
            # Original keys for backward compatibility
            "param_values": param_values,
            "simulated_rates": simulated_rates,
            "theoretical_rates": theoretical_rates,
            "avg_rounds_list": avg_rounds_list,
            "vary_param": "a",
            "fixed_params": {"N": base_N, "p": base_p},
        }

    elif vary_param == "N":
        if N_range is None:
            start, stop, n_pts = 100, 1000, 19
        else:
            start, stop, n_pts = N_range
        param_values = list(range(start, stop + 1, max(1, (stop - start) // max(1, n_pts - 1))))
        simulated_rates = []
        theoretical_rates = []
        avg_rounds_list = []

        for N_val in param_values:
            # Ensure a < N
            a_use = min(base_a, N_val - 1)
            res = monte_carlo_simulation(a_use, N_val, base_p, n_simulations)
            simulated_rates.append(res["bankruptcy_rate"])
            theoretical_rates.append(res["theoretical_prob"])
            avg_rounds_list.append(res["avg_rounds"])

        return {
            # New keys for app.py compatibility
            "x_values": param_values,
            "y_simulated": simulated_rates,
            "y_theoretical": theoretical_rates,
            # Original keys for backward compatibility
            "param_values": param_values,
            "simulated_rates": simulated_rates,
            "theoretical_rates": theoretical_rates,
            "avg_rounds_list": avg_rounds_list,
            "vary_param": "N",
            "fixed_params": {"a": base_a, "p": base_p},
        }

    else:
        raise ValueError(f"Unknown vary_param: {vary_param}. Use 'p', 'a', or 'N'.")

# ---------------------------------------------------------------------------
# 2. Strategy Comparison
# ---------------------------------------------------------------------------
def strategy_comparison(
    n_simulations: int = 5000,
    strategies: Optional[Dict[str, Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """
    Compare predefined strategies (or custom ones) side by side.

    Parameters
    ----------
    n_simulations : int – number of Monte Carlo runs per strategy.
    strategies : dict or None – if None, uses PREDEFINED_STRATEGIES.
                 Format: {name: {"a": int, "N": int, "p": float, "label": str}}

    Returns
    -------
    dict with keys:
        "results" : list of dicts, each containing:
            "name", "label", "bankruptcy_rate", "avg_rounds",
            "theoretical_prob", "expected_rounds"
    """
    if strategies is None:
        strategies = PREDEFINED_STRATEGIES

    results: List[Dict[str, Any]] = []

    for name, cfg in strategies.items():
        a_val = cfg["a"]
        N_val = cfg["N"]
        p_val = cfg["p"]
        label = cfg.get("label", name)

        sim_res = monte_carlo_simulation(a_val, N_val, p_val, n_simulations)
        theo_prob = sim_res["theoretical_prob"]
        theo_rounds = calculate_expected_rounds(a_val, N_val, p_val)

        results.append({
            "name": name,
            "label": label,
            "a": a_val,
            "N": N_val,
            "p": p_val,
            "bankruptcy_rate": sim_res["bankruptcy_rate"],
            "avg_rounds": sim_res["avg_rounds"],
            "theoretical_prob": theo_prob,
            "expected_rounds": theo_rounds,
            "trajectories": sim_res.get("all_trajectories", []),
        })

    return {"results": results}


# ---------------------------------------------------------------------------
# 3. Convergence Analysis
# ---------------------------------------------------------------------------
def convergence_analysis(
    a: int = 50,
    N: int = 100,
    p: float = 0.5,
    max_n: int = 20000,
    num_points: int = 20,
) -> Dict[str, Any]:
    """
    Run simulations with increasing n to show convergence to the theoretical
    bankruptcy probability.

    Parameters
    ----------
    a, N, p : int, int, float – game parameters.
    max_n : int – maximum number of simulations to test.
    num_points : int – number of data points on the convergence curve.

    Returns
    -------
    dict with keys:
        "n_values"          : list of simulation counts
        "simulated_rates"   : bankruptcy rate at each n
        "theoretical_prob"  : the target theoretical value
        "a", "N", "p"       : the fixed parameters
    """
    # Generate logarithmically spaced n values
    n_values = _logspace_int(10, max_n, num_points)
    simulated_rates: List[float] = []
    theoretical_prob = calculate_theoretical_probability(a, N, p)

    for n_sims in n_values:
        res = monte_carlo_simulation(a, N, p, n_sims)
        simulated_rates.append(res["bankruptcy_rate"])

    return {
        "n_values": n_values,
        "simulated_rates": simulated_rates,
        "theoretical_prob": theoretical_prob,
        "a": a,
        "N": N,
        "p": p,
    }


# ---------------------------------------------------------------------------
# Helper utilities
# ---------------------------------------------------------------------------
def _linspace(start: float, stop: float, num: int) -> List[float]:
    """Simple linspace replacement to avoid numpy dependency in helpers."""
    if num <= 1:
        return [start]
    step = (stop - start) / (num - 1)
    return [start + i * step for i in range(num)]


def _logspace_int(start: int, stop: int, num: int) -> List[int]:
    """Generate logarithmically spaced integer values."""
    import math
    if num <= 1:
        return [start]
    log_start = math.log10(start)
    log_stop = math.log10(stop)
    step = (log_stop - log_start) / (num - 1)
    values = [int(round(10 ** (log_start + i * step))) for i in range(num)]
    # Ensure uniqueness and sorted order
    unique = sorted(set(values))
    # Pad if we lost values due to rounding
    while len(unique) < num and unique[-1] < stop:
        unique.append(unique[-1] * 2 if unique[-1] * 2 <= stop else stop)
    return unique[:num]


# ---------------------------------------------------------------------------
# 4. Additional analysis helpers
# ---------------------------------------------------------------------------
def run_full_analysis(a: int = 50, N: int = 100, p: float = 0.5,
                      n_simulations: int = 2000) -> Dict[str, Any]:
    """
    Convenience wrapper that runs all three analysis types and returns a
    combined dict for downstream use (e.g., in app.py).

    Returns
    -------
    dict with keys:
        "sensitivity_p"   : result of sensitivity on p
        "sensitivity_a"   : result of sensitivity on a
        "sensitivity_N"   : result of sensitivity on N
        "strategy_comp"   : result of strategy comparison
        "convergence"     : result of convergence analysis
    """
    sens_p = parameter_sensitivity_analysis(
        vary_param="p", base_a=a, base_N=N, n_simulations=n_simulations
    )
    sens_a = parameter_sensitivity_analysis(
        vary_param="a", base_N=N, base_p=p, n_simulations=n_simulations
    )
    sens_N = parameter_sensitivity_analysis(
        vary_param="N", base_a=a, base_p=p, n_simulations=n_simulations
    )
    strat_comp = strategy_comparison(n_simulations=n_simulations)
    conv = convergence_analysis(a=a, N=N, p=p, max_n=n_simulations)

    return {
        "sensitivity_p": sens_p,
        "sensitivity_a": sens_a,
        "sensitivity_N": sens_N,
        "strategy_comp": strat_comp,
        "convergence": conv,
    }


# ---------------------------------------------------------------------------
# Embedded tests (execute with: python analysis.py)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("Running analysis.py tests …\n")

    # 1. Sensitivity – p
    print("1. Sensitivity (vary p) …")
    s_p = parameter_sensitivity_analysis(vary_param="p", base_a=50, base_N=100,
                                         p_range=(0.3, 0.7, 11), n_simulations=500)
    print(f"   param_values      : {[round(v, 2) for v in s_p['param_values'][:5]]} …")
    print(f"   simulated_rates   : {[round(v, 3) for v in s_p['simulated_rates'][:5]]} …")
    print(f"   theoretical_rates : {[round(v, 3) for v in s_p['theoretical_rates'][:5]]} …")
    assert len(s_p["param_values"]) == 11
    assert len(s_p["simulated_rates"]) == 11
    assert all(0 <= r <= 1 for r in s_p["simulated_rates"])

    # 2. Sensitivity – a
    print("\n2. Sensitivity (vary a) …")
    s_a = parameter_sensitivity_analysis(vary_param="a", base_N=100, base_p=0.5,
                                         a_range=(10, 90, 9), n_simulations=500)
    print(f"   param_values      : {s_a['param_values'][:5]} …")
    assert len(s_a["param_values"]) >= 5  # may be trimmed if a >= N
    assert all(0 <= r <= 1 for r in s_a["simulated_rates"])

    # 3. Sensitivity – N
    print("\n3. Sensitivity (vary N) …")
    s_N = parameter_sensitivity_analysis(vary_param="N", base_a=50, base_p=0.5,
                                         N_range=(100, 500, 9), n_simulations=500)
    print(f"   param_values      : {s_N['param_values'][:5]} …")
    assert len(s_N["param_values"]) >= 5
    assert all(0 <= r <= 1 for r in s_N["simulated_rates"])

    # 4. Strategy comparison
    print("\n4. Strategy comparison …")
    sc = strategy_comparison(n_simulations=500)
    for r in sc["results"]:
        print(f"   {r['name']:15s}  ruin={r['bankruptcy_rate']:.3f}  "
              f"theo={r['theoretical_prob']:.3f}  rounds={r['avg_rounds']:.0f}")
    assert len(sc["results"]) == len(PREDEFINED_STRATEGIES)

    # 5. Convergence
    print("\n5. Convergence analysis …")
    conv = convergence_analysis(a=50, N=100, p=0.5, max_n=2000, num_points=8)
    print(f"   n_values        : {conv['n_values']}")
    print(f"   simulated_rates : {[round(x, 3) for x in conv['simulated_rates']]}")
    print(f"   theoretical_prob: {conv['theoretical_prob']:.3f}")
    assert len(conv["n_values"]) == len(conv["simulated_rates"])

    # 6. Full analysis wrapper
    print("\n6. Full analysis wrapper …")
    full = run_full_analysis(a=50, N=100, p=0.5, n_simulations=300)
    assert "sensitivity_p" in full
    assert "strategy_comp" in full
    assert "convergence" in full

    print("\n✅ All analysis tests passed.")
