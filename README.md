# 赌徒破产问题：高阶叙事性交互模拟完整设计方案

## Gambler's Ruin – Interactive Narrative Simulation

A complete, interactive Streamlit application that explores the **Gambler's Ruin** problem through mathematical modeling, Monte Carlo simulation, and a four-act visual narrative. Built with **Python**, **Streamlit**, **Plotly**, and **NumPy**.

---

## Table of Contents

- [Overview](#overview)
- [The Gambler's Ruin Problem](#the-gamblers-ruin-problem)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Usage](#usage)
- [Four-Act Narrative](#four-act-narrative)
- [Modules](#modules)
- [Mathematical Background](#mathematical-background)
- [Validation \& Testing](#validation--testing)
- [Performance Notes](#performance-notes)
- [License](#license)

---

## Overview

This project brings the classical **Gambler's Ruin** probability problem to life through an interactive, browser-based simulation. Users can:

- Run single gambler's ruin trajectories and watch them animated round-by-round
- Run thousands of Monte Carlo simulations to see the law of large numbers in action
- Explore how the ruin probability changes with the gambler's initial capital, target capital, and win probability
- Compare predefined strategies (Conservative, Aggressive, Casino, Smart) in a showdown
- Observe the convergence of simulated averages to theoretical predictions

The entire experience is structured as a **four-act narrative**, progressively introducing users to the deterministic world of a single game, the stochastic world of many games, the sensitivity of outcomes to parameters, and finally strategic decision-making.

---

## The Gambler's Ruin Problem

> A gambler starts with `a` dollars and repeatedly bets $1 on a game where they win with probability `p` and lose with probability `q = 1 - p`. The gambler stops when they either go broke (reach 0) or reach their target of `N` dollars. What is the probability of ruin?

**Classical result** (for `p ≠ 0.5`):

```
P(ruin) = (r^a - r^N) / (1 - r^N)
```
where `r = q / p`.

For a **fair game** (`p = 0.5`):

```
P(ruin) = 1 - a/N
```

---

## Project Structure

```
gamblers_ruin_simulation/
├── README.md              # This file – documentation and usage instructions
├── requirements.txt       # Dependency list (pip install -r requirements.txt)
├── simulation.py          # Core Monte Carlo engine and mathematical formulas
├── analysis.py            # Parameter sensitivity and strategy analysis
├── visualization.py       # Plotly chart and animation builders
└── app.py                 # Streamlit interactive application (main entry point)
```

---

## Installation

### Prerequisites

- **Python** 3.8 or higher
- **pip** (Python package installer)
- A modern web browser with WebGL support (Chrome, Firefox, Edge, Safari)

### Setup

```bash
# 1. Clone or download the project
cd gamblers_ruin_simulation

# 2. (Optional but recommended) Create a virtual environment
python -m venv venv
source venv/bin/activate      # Linux/macOS
venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt
```

**Dependencies**:

| Package    | Minimum Version | Purpose                          |
|------------|-----------------|----------------------------------|
| streamlit  | 1.15.0          | Web application framework        |
| plotly     | 5.10.0          | Interactive charts & animations  |
| numpy      | 1.22.0          | Numerical computations           |

---

## Usage

Launch the Streamlit application:

```bash
cd gamblers_ruin_simulation
streamlit run app.py
```

This will start a local web server (usually at `http://localhost:8501`) and open the application in your default browser.

### Quick Start Guide

1. **Adjust parameters** in the left sidebar:
   - **Initial Capital (a)**: Starting money for the gambler (default: 50)
   - **Target Capital (N)**: Goal amount to stop playing (default: 100)
   - **Win Probability (p)**: Chance of winning each bet (default: 0.50)
   - **Number of Simulations**: How many games to run for aggregate statistics (default: 1000)

2. **Explore the four acts** via the tabs at the top:
   - **Act 1 – Understanding**: Click "Start One Game" to see a single trajectory
   - **Act 2 – Exploration**: Click "Run Simulation" to overlay many trajectories and see aggregate statistics
   - **Act 3 – Parameter Sensitivity**: Explore how ruin probability changes with each parameter
   - **Act 4 – Strategy Showdown**: Compare preset strategies side by side

---

## Four-Act Narrative

### Act 1 – Understanding: The Single Game

Experience one gambler's fate. Watch an animated trajectory of the gambler's capital round-by-round. The line turns **red** if the gambler goes bankrupt (capital = 0) or **green** if they reach their target (capital = N). Displays the final outcome, number of rounds played, and a static overview of the entire game.

### Act 2 – Exploration: The Power of Many

Step into the world of probability. Run many independent games and overlay their trajectories (semi-transparent for visibility). See the law of large numbers at work as the observed bankruptcy rate converges to the theoretical prediction. Includes:
- Overlay of up to 100 trajectories
- Aggregate statistics (bankruptcy rate, average rounds, theoretical probability)
- Game-length histogram
- Convergence plot showing how accuracy improves with more simulations

### Act 3 – Parameter Sensitivity: Tuning the Knobs

Explore the parameter space. Three synchronized subplots show how the ruin probability changes with:
- **Win probability (p)** from 0.3 to 0.7
- **Initial capital (a)** from 10 to 90
- **Target capital (N)** from 100 to 1000

Simulated data points are plotted alongside theoretical curves for direct comparison.

### Act 4 – Strategy Showdown: Choosing Wisely

Compare predefined strategies in a head-to-head showdown:
- **Conservative**: Start with 80, target 100, win probability 0.48
- **Aggressive**: Start with 20, target 100, win probability 0.48
- **Casino**: Start with 50, target 100, win probability 0.45
- **Smart**: Start with 50, target 100, win probability 0.52

Bar charts compare bankruptcy rates and average game lengths. A summary table ranks strategies by ruin probability.

---

## Modules

### `simulation.py` – Core Monte Carlo Engine

The mathematical foundation of the project.

| Function | Description |
|----------|-------------|
| `simulate_single_game(a, N, p)` | Runs one gambler's ruin trajectory; returns (bankrupt?, rounds, trajectory) |
| `monte_carlo_simulation(a, N, p, n_simulations)` | Runs many independent games, aggregates statistics; returns dict with bankruptcy rate, avg rounds, trajectories, theoretical values |
| `calculate_theoretical_probability(a, N, p)` | Exact ruin probability from classical formula with enhanced numerical stability (log-space computation) |
| `calculate_expected_rounds(a, N, p)` | Expected game length for both fair and unfair games |
| `find_extreme_trajectories(trajectories)` | Identifies fastest bankruptcy and fastest win from a trajectory list |

### `analysis.py` – Parameter Sensitivity & Strategy Analysis

Higher-level experiments built on the simulation engine.

| Function | Description |
|----------|-------------|
| `parameter_sensitivity_analysis(...)` | Sweep one parameter (p, a, or N) while fixing others; returns simulated and theoretical bankruptcy rates |
| `strategy_comparison(n_simulations, strategies)` | Compare predefined or custom strategies; returns bankruptcy rates, average rounds, and trajectories |
| `convergence_analysis(a, N, p, max_n)` | Show simulated convergence to theoretical value over increasing simulation counts |
| `run_full_analysis(a, N, p, n_simulations)` | Convenience wrapper running all three analysis types |

### `visualization.py` – Interactive Plotly Figures

All visual components for the four-act narrative.

| Function | Description |
|----------|-------------|
| `plot_single_trajectory(trajectory)` | Line plot of one game; red = bankruptcy, green = success |
| `plot_multiple_trajectories(trajectories)` | Overlay of semi-transparent trajectories with fastest-win/bankruptcy highlights |
| `plot_probability_curve(x, y, theory, ...)` | Generic ruin-probability-vs-parameter plot with optional theoretical curve |
| `create_game_animation(trajectory)` | Plotly animation with frames and play button for round-by-round capital progression |
| `plot_strategy_bar_chart(strategy_results)` | Side-by-side bar chart comparing bankruptcy rates and rounds for strategies |
| `plot_round_distribution(rounds)` | Histogram of game lengths |
| `plot_convergence(convergence_result)` | Convergence plot with 95% confidence bands |
| `plot_sensitivity_subplots(sensitivity_result)` | 1×3 subplot grid for p, a, and N sensitivity |

### `app.py` – Streamlit Application

The main entry point that integrates all modules into a cohesive interactive experience. Uses `st.session_state` to persist simulation results across reruns and `st.tabs` to organize the four-act narrative.

---

## Mathematical Background

### Ruin Probability

For a gambler starting with `a` dollars, targeting `N` dollars, winning each $1 bet with probability `p`:

**If p = 0.5 (fair game):**
```
P(ruin) = 1 - a/N
```

**If p ≠ 0.5:**
```
P(ruin) = (r^a - r^N) / (1 - r^N)
```
where `r = q/p = (1-p)/p`.

### Expected Game Duration

**If p = 0.5:**
```
E[rounds] = a × (N - a)
```

**If p ≠ 0.5:**
```
E[rounds] = a/(q-p) - N/(q-p) × (1 - r^a)/(1 - r^N)
```

### Numerical Stability

For extreme values of `r` (when `p` is very close to 0 or 1), the direct formula can overflow. The implementation uses logarithmic computation and conditional approximations to maintain accuracy.

---

## Validation & Testing

### Unit Tests (embedded in `simulation.py`)

Run the embedded test suite:

```bash
python simulation.py
```

This validates:
- Theoretical ruin probability for known cases (`p=0.5` → 50%, `p=0.6` → <50%, `p=0.4` → >50%)
- Expected rounds calculations
- Edge cases: `a=1`, `a=N-1`, `N=a+1`
- Numerical stability: `p` very close to 0.5 (e.g., 0.500001) should not crash
- Convergence: Monte Carlo results approach theoretical values within expected confidence intervals

### Manual Verification

After launching the app (`streamlit run app.py`), verify:

1. **Act 1**: Trajectory animation plays smoothly; final outcome matches expectations
2. **Act 2**: For `p=0.5, a=50, N=100`, bankruptcy rate ≈ 50% with 10,000 simulations
3. **Act 3**: Sensitivity curves match theoretical formulas exactly
4. **Act 4**: Strategy rankings are consistent (Smart < Conservative < Aggressive < Casino for ruin probability)

---

## Performance Notes

- **Simulation speed**: 10,000 games complete in < 1 second on modern CPUs
- **Memory**: Trajectory storage is capped at 100 trajectories to prevent UI lag
- **Animation**: Uses Plotly frames; frame duration set to ~200ms for dramatic effect. For very long games (>10,000 rounds), animation frame count is limited to maintain performance
- **Caching**: The application uses `st.session_state` to persist results, avoiding recomputation on slider changes until buttons are clicked again
- **Browser**: A modern browser with WebGL support is recommended for smooth animations (Chrome, Firefox, Edge, Safari all supported)

---

## License

This project is an educational implementation of the classical Gambler's Ruin problem. Feel free to use, modify, and distribute it for learning purposes.

---

## References

- Feller, W. (1968). *An Introduction to Probability Theory and Its Applications*, Vol. 1, 3rd Edition. Wiley.
- Ross, S. M. (2014). *Introduction to Probability Models*, 11th Edition. Academic Press.
- Streamlit Documentation: https://docs.streamlit.io
- Plotly Python Documentation: https://plotly.com/python/

---

*Built as an interactive educational tool for exploring probability theory through simulation and visualization.*
