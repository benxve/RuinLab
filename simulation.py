"""
simulation.py – Core Monte Carlo Engine for Gambler's Ruin Problem

Implements the mathematical models and simulation algorithms for the
Gambler's Ruin problem as described in the paper:
"赌徒破产问题：高阶叙事性交互模拟完整设计方案"

Functions:
- simulate_single_game: Simulates one gambler's ruin trajectory
- monte_carlo_simulation: Runs many independent games, aggregates statistics
- calculate_theoretical_probability: Computes exact ruin probability from classical formula
- calculate_expected_rounds: Computes expected number of rounds
"""

import random
import math
import numpy as np
from typing import Tuple, List, Dict, Optional

# ---------------------------------------------------------------------------
# 1. Single Game Simulation
# ---------------------------------------------------------------------------

def simulate_single_game(a: int, N: int, p: float) -> Tuple[bool, int, List[int]]:
    """
    Simulate one gambler's ruin trajectory.

    The gambler starts with 'a' units of money, plays a sequence of independent
    rounds against an opponent. Each round: win +1 with probability p, lose -1
    with probability q = 1-p. The game ends when the gambler reaches either 0
    (bankruptcy) or N (target/success).

    Parameters
    ----------
    a : int
        Initial capital of the gambler (1 <= a <= N-1).
    N : int
        Total capital in the game (gambler's target).
    p : float
        Probability of winning a single round (0 < p < 1).

    Returns
    -------
    is_bankrupt : bool
        True if the gambler went bankrupt (reached 0), False if reached N.
    num_rounds : int
        Total number of rounds played.
    trajectory : List[int]
        Sequence of capital values over time, including the starting value.
    """
    current_money = a
    trajectory = [a]
    num_rounds = 0
    safety_threshold = 100000  # safety threshold from paper

    while 0 < current_money < N:
        if random.random() < p:
            current_money += 1
        else:
            current_money -= 1
        trajectory.append(current_money)
        num_rounds += 1

        # Safety break to prevent infinite loops
        if num_rounds > safety_threshold:
            break

    is_bankrupt = (current_money == 0)
    return is_bankrupt, num_rounds, trajectory

# ---------------------------------------------------------------------------
# 2. Theoretical Probability
# ---------------------------------------------------------------------------

def calculate_theoretical_probability(a: int, N: int, p: float) -> float:
    """
    Compute the exact ruin probability using the classical Gambler's Ruin formula.

    For a fair game (p = 0.5):
        P(ruin) = 1 - a/N

    For an unfair game (p != 0.5):
        Let q = 1 - p, r = q/p
        P(ruin) = (r^a - r^N) / (1 - r^N)

    Enhanced numeric stability: uses logarithms to avoid overflow for extreme r
    values, as described in the paper.

    Parameters
    ----------
    a : int
        Initial capital.
    N : int
        Total capital.
    p : float
        Win probability.

    Returns
    -------
    float
        Theoretical probability of ruin.
    """
    # Edge cases
    if a <= 0:
        return 1.0
    if a >= N:
        return 0.0
    if p <= 0.0:
        return 1.0
    if p >= 1.0:
        return 0.0

    # Fair game: p = 0.5
    if abs(p - 0.5) < 1e-6:
        return 1.0 - a / N

    q = 1.0 - p
    r = q / p

    # Numerical stability: if r is very close to 1, treat as fair game
    if abs(r - 1.0) < 1e-10:
        return 1.0 - a / N

    # ✅ FIX: Calculate log_r early, before any usage
    log_r = math.log(r)

    # Use logarithms to avoid overflow for extreme r values
    # P(ruin) = (r^a - r^N) / (1 - r^N)
    try:
        # Standard computation with overflow protection
        if abs(log_r * N) > 700:  # exp(700) is near overflow limit
            # Use log-space computation
            log_r_a = log_r * a
            log_r_N = log_r * N

            # For r > 1: both terms explode, but ratio converges
            if r > 1.0:
                # P = (r^a - r^N) / (1 - r^N) = (r^(a-N) - 1) / (r^(-N) - 1)
                # As N large and r > 1: r^(-N) -> 0, so P ≈ 1 - r^(a-N)
                if a < N:
                    exp_term = math.exp(log_r * (a - N))
                    return 1.0 - exp_term
                else:
                    return 0.0
            else:  # r < 1
                # For r < 1: r^a and r^N both approach 0
                # P = (r^a - r^N) / (1 - r^N) ≈ (r^a - 0) / (1 - 0) = r^a
                if a < N:
                    exp_term_a = math.exp(log_r_a)
                    exp_term_N = math.exp(log_r_N)
                    if abs(exp_term_N - 1.0) < 1e-15:
                        return 1.0 - a / N
                    return (exp_term_a - exp_term_N) / (1.0 - exp_term_N)
                else:
                    return 0.0

        # Normal computation (no overflow risk)
        r_a = r ** a
        r_N = r ** N
        return (r_a - r_N) / (1.0 - r_N)

    except (OverflowError, ValueError):
        # Fallback: use log-space approximation
        if r > 1.0 and a < N:
            return 1.0 - math.exp(log_r * (a - N))
        elif r < 1.0:
            return math.exp(log_r * a)
        else:
            return 1.0 - a / N

# ---------------------------------------------------------------------------
# 3. Expected Number of Rounds
# ---------------------------------------------------------------------------

def calculate_expected_rounds(a: int, N: int, p: float) -> float:
    """
    Calculate the expected number of rounds until the game ends.

    For a fair game (p = 0.5):
        E[rounds] = a * (N - a)

    For an unfair game (p != 0.5):
        Let q = 1 - p, r = q/p
        E[rounds] = a/(q-p) - N/(q-p) * (1 - r^a)/(1 - r^N)

    Parameters
    ----------
    a : int
        Initial capital.
    N : int
        Total capital.
    p : float
        Win probability.

    Returns
    -------
    float
        Expected number of rounds.
    """
    if a <= 0 or a >= N:
        return 0.0

    # Fair game
    if abs(p - 0.5) < 1e-6:
        return float(a * (N - a))

    q = 1.0 - p
    r = q / p
    diff = q - p  # = 1 - 2p

    # Numerical stability: if r is very close to 1
    if abs(r - 1.0) < 1e-10:
        return float(a * (N - a))

    try:
        r_a = r ** a
        r_N = r ** N
        return a / diff - N / diff * (1.0 - r_a) / (1.0 - r_N)
    except (OverflowError, ValueError):
        # Fallback for extreme values
        log_r = math.log(r) if r > 0 else 0
        if r > 1.0 and a < N:
            # For large r > 1: (1 - r^a)/(1 - r^N) ≈ r^(a-N)
            return a / diff - N / diff * math.exp(log_r * (a - N))
        elif r < 1.0:
            # For r < 1: (1 - r^a)/(1 - r^N) ≈ (1 - r^a)/1 ≈ 1 - r^a
            r_a = math.exp(log_r * a) if r > 0 else 0
            return a / diff - N / diff * (1.0 - r_a)
        else:
            return float(a * (N - a))

# ---------------------------------------------------------------------------
# 4. Monte Carlo Simulation
# ---------------------------------------------------------------------------

def monte_carlo_simulation(
    a: int,
    N: int,
    p: float,
    n_simulations: int = 10000
) -> Dict:
    """
    Run many independent gambler's ruin simulations and aggregate statistics.

    Parameters
    ----------
    a : int
        Initial capital.
    N : int
        Total capital.
    p : float
        Win probability.
    n_simulations : int
        Number of independent game simulations to run.

    Returns
    -------
    dict
        Dictionary containing:
        - bankruptcy_rate: float
        - success_rate: float
        - avg_rounds: float
        - std_rounds: float
        - min_rounds: int
        - max_rounds: int
        - all_trajectories: List[List[int]] (up to 100 trajectories)
        - round_distribution: List[int] (list of all game lengths)
        - theoretical_prob: float
        - theoretical_expected_rounds: float
        - bankrupt_count: int
        - success_count: int
    """
    bankrupt_count = 0
    total_rounds = 0
    round_list = []
    all_trajectories = []
    max_trajectories_to_store = 100

    # Pre-compute theoretical values
    theoretical_prob = calculate_theoretical_probability(a, N, p)
    theoretical_expected_rounds = calculate_expected_rounds(a, N, p)

    for i in range(n_simulations):
        is_bankrupt, num_rounds, trajectory = simulate_single_game(a, N, p)

        if is_bankrupt:
            bankrupt_count += 1

        total_rounds += num_rounds
        round_list.append(num_rounds)

        # Store up to max_trajectories_to_store trajectories for visualization
        if len(all_trajectories) < max_trajectories_to_store:
            all_trajectories.append(trajectory)

    success_count = n_simulations - bankrupt_count
    bankruptcy_rate = bankrupt_count / n_simulations if n_simulations > 0 else 0.0
    avg_rounds = total_rounds / n_simulations if n_simulations > 0 else 0.0

    # Standard deviation of rounds
    if n_simulations > 1:
        variance = sum((r - avg_rounds) ** 2 for r in round_list) / (n_simulations - 1)
        std_rounds = math.sqrt(variance)
    else:
        std_rounds = 0.0

    return {
        'bankruptcy_rate': bankruptcy_rate,
        'success_rate': 1.0 - bankruptcy_rate,
        'avg_rounds': avg_rounds,
        'std_rounds': std_rounds,
        'min_rounds': min(round_list) if round_list else 0,
        'max_rounds': max(round_list) if round_list else 0,
        'all_trajectories': all_trajectories,
        'round_distribution': round_list,
        'theoretical_prob': theoretical_prob,
        'theoretical_expected_rounds': theoretical_expected_rounds,
        'bankrupt_count': bankrupt_count,
        'success_count': success_count,
        'n_simulations': n_simulations,
        'parameters': {'a': a, 'N': N, 'p': p}
    }

# ---------------------------------------------------------------------------
# 5. Utility: Find extreme trajectories
# ---------------------------------------------------------------------------

def find_extreme_trajectories(trajectories: List[List[int]]) -> Dict:
    """
    Find the fastest bankruptcy and fastest win trajectories from a list.

    Parameters
    ----------
    trajectories : List[List[int]]
        List of trajectories.

    Returns
    -------
    dict with keys 'fastest_bankruptcy', 'fastest_win' containing the
    trajectory and its length, or None if not found.
    """
    fastest_bankruptcy = None
    fastest_win = None
    min_bankruptcy_len = float('inf')
    min_win_len = float('inf')

    for traj in trajectories:
        if len(traj) == 0:
            continue
        final_state = traj[-1]
        length = len(traj) - 1  # number of rounds (trajectory includes start)

        if final_state == 0:  # bankruptcy
            if length < min_bankruptcy_len:
                min_bankruptcy_len = length
                fastest_bankruptcy = {'trajectory': traj, 'rounds': length}
        else:  # win (reached N)
            if length < min_win_len:
                min_win_len = length
                fastest_win = {'trajectory': traj, 'rounds': length}

    return {
        'fastest_bankruptcy': fastest_bankruptcy,
        'fastest_win': fastest_win
    }

# ---------------------------------------------------------------------------
# 6. Self-Tests (embedded as per paper recommendation)
# ---------------------------------------------------------------------------

def run_tests():
    """Run validation tests for the simulation module."""
    print("Running simulation.py tests...")

    # Test 1: Theoretical probability for fair game
    p_fair = calculate_theoretical_probability(50, 100, 0.5)
    assert abs(p_fair - 0.5) < 1e-10, f"Fair game test failed: {p_fair}"
    print(f"  Test 1 PASS: Fair game p=0.5, a=50, N=100 -> {p_fair:.6f}")

    # Test 2: Theoretical probability for p > 0.5 (should be < 0.5)
    p_high = calculate_theoretical_probability(50, 100, 0.6)
    assert p_high < 0.5, f"p=0.6 test failed: {p_high}"
    print(f"  Test 2 PASS: p=0.6, a=50, N=100 -> {p_high:.6f} (should be << 0.5)")

    # Test 3: Theoretical probability for p < 0.5 (should be > 0.5)
    p_low = calculate_theoretical_probability(50, 100, 0.4)
    assert p_low > 0.5, f"p=0.4 test failed: {p_low}"
    print(f"  Test 3 PASS: p=0.4, a=50, N=100 -> {p_low:.6f} (should be > 0.5)")

    # Test 4: Edge case a=1
    p_edge1 = calculate_theoretical_probability(1, 100, 0.5)
    expected_edge1 = 1.0 - 1.0 / 100.0  # 0.99
    assert abs(p_edge1 - expected_edge1) < 1e-10, f"Edge case a=1 failed: {p_edge1}"
    print(f"  Test 4 PASS: a=1, N=100, p=0.5 -> {p_edge1:.6f}")

    # Test 5: Edge case a = N-1
    p_edge2 = calculate_theoretical_probability(99, 100, 0.5)
    expected_edge2 = 1.0 - 99.0 / 100.0  # 0.01
    assert abs(p_edge2 - expected_edge2) < 1e-10, f"Edge case a=N-1 failed: {p_edge2}"
    print(f"  Test 5 PASS: a=99, N=100, p=0.5 -> {p_edge2:.6f}")

    # Test 6: Numerical stability near p=0.5
    p_stable = calculate_theoretical_probability(50, 100, 0.500001)
    assert 0 < p_stable < 1, f"Numerical stability test failed: {p_stable}"
    print(f"  Test 6 PASS: p=0.500001 numerical stability -> {p_stable:.6f}")

    # Test 7: Expected rounds for fair game
    e_rounds_fair = calculate_expected_rounds(50, 100, 0.5)
    expected_e_fair = 50 * 50  # 2500
    assert abs(e_rounds_fair - expected_e_fair) < 1e-10, f"Expected rounds fair test failed: {e_rounds_fair}"
    print(f"  Test 7 PASS: Expected rounds fair p=0.5 -> {e_rounds_fair:.1f}")

    # Test 8: Expected rounds for unfair game
    e_rounds_unfair = calculate_expected_rounds(50, 100, 0.6)
    assert e_rounds_unfair > 0, f"Expected rounds unfair test failed: {e_rounds_unfair}"
    print(f"  Test 8 PASS: Expected rounds unfair p=0.6 -> {e_rounds_unfair:.1f}")

    # Test 9: Simulate single game
    is_bankrupt, n_rounds, trajectory = simulate_single_game(50, 100, 0.5)
    assert len(trajectory) == n_rounds + 1, f"Trajectory length mismatch: {len(trajectory)} != {n_rounds + 1}"
    assert trajectory[0] == 50, f"Starting money incorrect: {trajectory[0]}"
    assert trajectory[-1] in (0, 100), f"Game didn't end properly: final={trajectory[-1]}"
    print(f"  Test 9 PASS: Single game simulation -> {n_rounds} rounds, bankrupt={is_bankrupt}")

    # Test 10: Monte Carlo convergence (small test)
    result = monte_carlo_simulation(50, 100, 0.5, n_simulations=5000)
    error = abs(result['bankruptcy_rate'] - 0.5)
    # 3 sigma confidence interval: 3 * sqrt(p*(1-p)/n) ≈ 3 * sqrt(0.25/5000) ≈ 0.021
    max_error = 3 * math.sqrt(0.5 * 0.5 / 5000)
    assert error < max_error, f"MC convergence failed: error={error:.4f}, max={max_error:.4f}"
    print(f"  Test 10 PASS: MC convergence -> rate={result['bankruptcy_rate']:.4f}, error={error:.4f}")

    # Test 11: Theoretical probability extremes
    p_extreme_high = calculate_theoretical_probability(50, 100, 0.9)
    assert 0 <= p_extreme_high <= 1, f"Extreme p=0.9 failed: {p_extreme_high}"
    print(f"  Test 11 PASS: p=0.9 -> {p_extreme_high:.8f}")

    p_extreme_low = calculate_theoretical_probability(50, 100, 0.1)
    assert 0 <= p_extreme_low <= 1, f"Extreme p=0.1 failed: {p_extreme_low}"
    print(f"  Test 12 PASS: p=0.1 -> {p_extreme_low:.8f}")

    print("\nAll tests passed!")

if __name__ == "__main__":
    run_tests()