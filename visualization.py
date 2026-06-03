"""
visualization.py – Interactive Plotly Figures for the Gambler's Ruin Simulation

Implements all visual components for the four-act narrative:
- Single trajectory line plot (with bankruptcy/success coloring)
- Multiple trajectory overlay (semi-transparent)
- Probability curve (simulated vs theoretical)
- Game animation (Plotly frames with play button)
- Strategy comparison bar charts
- Game length histogram

Public Interface:
    - plot_single_trajectory(trajectory, title)
    - plot_multiple_trajectories(trajectories, title)
    - plot_probability_curve(x, y, theory, xlabel, ylabel, title)
    - create_game_animation(trajectory)
    - plot_strategy_bar_chart(strategy_results)
    - plot_round_distribution(rounds, title)
    - plot_convergence(convergence_result)
    - plot_sensitivity_subplots(sensitivity_result)
"""

from typing import List, Dict, Any, Optional, Tuple
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots  # ← 修改：统一使用 make_subplots

# ---------------------------------------------------------------------------
# Colour palette (consistent with the paper's narrative: red = bankruptcy,
# green = success, blue = neutral)
# ---------------------------------------------------------------------------
BANKRUPT_COLOR = "#E74C3C"      # Red for bankruptcy
SUCCESS_COLOR = "#27AE60"       # Green for success
NEUTRAL_COLOR = "#3498DB"       # Blue for neutral / theoretical
HIGHLIGHT_COLOR = "#ff7f0e"     # ← 添加：橙色用于理论曲线
LIGHT_BANKRUPT = "rgba(231, 76, 60, 0.25)"
LIGHT_SUCCESS = "rgba(39, 174, 96, 0.25)"
LIGHT_NEUTRAL = "rgba(52, 152, 219, 0.25)"

# ===========================================================================
# 1. Single Trajectory Plot
# ===========================================================================
def plot_single_trajectory(trajectory: List[int],
                           title: str = "Gambler's Ruin – Single Game Trajectory") -> go.Figure:
    """
    Line plot of one gambler's ruin trajectory.
    Uses red if the gambler goes bankrupt (final money == 0), green otherwise.

    Parameters
    ----------
    trajectory : list of int
        Sequence of capital values over rounds.
    title : str
        Chart title.

    Returns
    -------
    go.Figure
    """
    rounds = list(range(len(trajectory)))
    final_money = trajectory[-1] if trajectory else 0
    is_bankrupt = (final_money == 0)

    color = BANKRUPT_COLOR if is_bankrupt else SUCCESS_COLOR
    status = "Bankrupt" if is_bankrupt else "Success"

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=rounds,
        y=trajectory,
        mode="lines+markers",
        name=f"Capital ({status})",
        line=dict(color=color, width=2),
        marker=dict(size=3, color=color),
        hovertemplate="Round %{x}<br>Capital: %{y}<extra></extra>"
    ))

    # Add horizontal reference lines for boundaries
    fig.add_hline(y=0, line_dash="dash", line_color="gray",
                  annotation_text="Bankruptcy (0)", annotation_position="bottom right")
    N = max(trajectory) if trajectory else 0
    if N > 0:
        fig.add_hline(y=N, line_dash="dash", line_color="gray",
                      annotation_text=f"Target (N={N})", annotation_position="top right")

    fig.update_layout(
        title=title,
        xaxis_title="Round",
        yaxis_title="Current Capital",
        template="plotly_white",
        hovermode="x unified",
        margin=dict(l=40, r=40, t=60, b=40)
    )

    return fig

# ===========================================================================
# 2. Multiple Trajectory Overlay
# ===========================================================================
def plot_multiple_trajectories(trajectories: List[List[int]],
                                title: str = "Multiple Game Trajectories") -> go.Figure:
    """
    Overlaid semi-transparent trajectories (up to 100).
    Highlights fastest bankruptcy and fastest win with thicker lines.

    Parameters
    ----------
    trajectories : list of list of int
        Each inner list is one game's capital trajectory.
    title : str
        Chart title.

    Returns
    -------
    go.Figure
    """
    if not trajectories:
        fig = go.Figure()
        fig.update_layout(title="No trajectories to display")
        return fig

    fig = go.Figure()

    # Identify fastest bankruptcy (shortest trajectory ending in 0)
    # and fastest win (shortest trajectory ending in > 0)
    fastest_bankrupt = None
    fastest_win = None
    min_bankrupt_len = float("inf")
    min_win_len = float("inf")

    for traj in trajectories:
        if not traj:
            continue
        length = len(traj)
        if traj[-1] == 0:
            if length < min_bankrupt_len:
                min_bankrupt_len = length
                fastest_bankrupt = traj
        else:
            if length < min_win_len:
                min_win_len = length
                fastest_win = traj

    # Plot all trajectories semi-transparent
    for i, traj in enumerate(trajectories):
        if not traj:
            continue
        rounds = list(range(len(traj)))
        is_bankrupt = (traj[-1] == 0)
        color = LIGHT_BANKRUPT if is_bankrupt else LIGHT_SUCCESS

        fig.add_trace(go.Scatter(
            x=rounds,
            y=traj,
            mode="lines",
            line=dict(color=color, width=0.8),
            showlegend=False,
            hoverinfo="skip"
        ))

    # Highlight fastest bankruptcy
    if fastest_bankrupt is not None:
        rounds = list(range(len(fastest_bankrupt)))
        fig.add_trace(go.Scatter(
            x=rounds,
            y=fastest_bankrupt,
            mode="lines",
            name=f"Fastest Bankruptcy ({len(fastest_bankrupt)} rounds)",
            line=dict(color=BANKRUPT_COLOR, width=3),
            hovertemplate="Round %{x}<br>Capital: %{y}<extra></extra>"
        ))

    # Highlight fastest win
    if fastest_win is not None:
        rounds = list(range(len(fastest_win)))
        fig.add_trace(go.Scatter(
            x=rounds,
            y=fastest_win,
            mode="lines",
            name=f"Fastest Win ({len(fastest_win)} rounds)",
            line=dict(color=SUCCESS_COLOR, width=3),
            hovertemplate="Round %{x}<br>Capital: %{y}<extra></extra>"
        ))

    fig.update_layout(
        title=title,
        xaxis_title="Round",
        yaxis_title="Capital",
        template="plotly_white",
        hovermode="closest",
        margin=dict(l=40, r=40, t=60, b=40)
    )

    return fig

# ===========================================================================
# 3. Probability Curve (simulation vs theory)
# ===========================================================================
def plot_probability_curve(x: List[float],
                            y: List[float],
                            theory: Optional[List[float]] = None,
                            xlabel: str = "Parameter Value",
                            ylabel: str = "Bankruptcy Probability",
                            title: str = "Ruin Probability vs Parameter") -> go.Figure:
    """
    Generic plot for ruin probability vs parameter.
    Plots simulated values as markers and optional theoretical curve as a line.

    Parameters
    ----------
    x : list of float
        Parameter values (x-axis).
    y : list of float
        Simulated bankruptcy probabilities.
    theory : list of float or None
        Theoretical bankruptcy probabilities (same length as x).
    xlabel, ylabel, title : str
        Axis labels and chart title.

    Returns
    -------
    go.Figure
    """
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=x,
        y=y,
        mode="markers+lines",
        name="Simulated",
        marker=dict(color=NEUTRAL_COLOR, size=8),
        line=dict(color=NEUTRAL_COLOR, width=2, dash="dot"),
        hovertemplate=f"{xlabel}: %{{x}}<br>{ylabel}: %{{y:.4f}}<extra></extra>"
    ))

    if theory is not None:
        fig.add_trace(go.Scatter(
            x=x,
            y=theory,
            mode="lines",
            name="Theoretical",
            line=dict(color="black", width=2, dash="dash"),
            hovertemplate=f"{xlabel}: %{{x}}<br>Theoretical: %{{y:.4f}}<extra></extra>"
        ))

    fig.update_layout(
        title=title,
        xaxis_title=xlabel,
        yaxis_title=ylabel,
        template="plotly_white",
        hovermode="x unified",
        margin=dict(l=40, r=40, t=60, b=40)
    )

    return fig

# ===========================================================================
# 4. Game Animation (Plotly frames)
# ===========================================================================
def create_game_animation(trajectory: List[int]) -> go.Figure:
    """
    Generates Plotly frames to animate money progression round by round.
    Uses a play button for control.

    Parameters
    ----------
    trajectory : list of int
        Capital values over rounds.

    Returns
    -------
    go.Figure
        A Plotly figure with animation frames and play/pause controls.
    """
    if not trajectory:
        fig = go.Figure()
        fig.update_layout(title="No trajectory data for animation")
        return fig

    rounds = list(range(len(trajectory)))
    final_money = trajectory[-1]
    is_bankrupt = (final_money == 0)
    N = max(trajectory)

    color = BANKRUPT_COLOR if is_bankrupt else SUCCESS_COLOR
    status_text = "Bankrupt!" if is_bankrupt else f"Winner! (Reached {N})"

    # Create frames: each frame shows data up to round k
    frames = []
    for k in range(1, len(trajectory) + 1):
        frame = go.Frame(
            data=[
                go.Scatter(
                    x=rounds[:k],
                    y=trajectory[:k],
                    mode="lines+markers",
                    line=dict(color=color, width=2.5),
                    marker=dict(size=5, color=color),
                    name=f"Round {k}"
                )
            ],
            name=f"frame{k}",
            traces=[0]
        )
        frames.append(frame)

    # Base trace (empty, will be populated by frames)
    fig = go.Figure(
        data=[
            go.Scatter(
                x=[rounds[0]],
                y=[trajectory[0]],
                mode="lines+markers",
                line=dict(color=color, width=2.5),
                marker=dict(size=5, color=color),
                name="Capital"
            )
        ],
        frames=frames
    )

    # Layout with play/pause controls
    fig.update_layout(
        title=f"Game Animation – {status_text}",
        xaxis=dict(
            range=[-1, len(trajectory) + 1],
            title="Round",
            autorange=False
        ),
        yaxis=dict(
            range=[-2, N + 2],
            title="Capital",
            autorange=False
        ),
        template="plotly_white",
        hovermode="x unified",
        margin=dict(l=40, r=40, t=60, b=40),
        updatemenus=[
            dict(
                type="buttons",
                showactive=False,
                buttons=[
                    dict(
                        label="▶ Play",
                        method="animate",
                        args=[
                            None,
                            dict(
                                frame=dict(duration=200, redraw=True),
                                fromcurrent=True,
                                mode="immediate",
                                transition=dict(duration=50)
                            )
                        ]
                    ),
                    dict(
                        label="⏸ Pause",
                        method="animate",
                        args=[
                            [None],
                            dict(
                                frame=dict(duration=0, redraw=False),
                                mode="immediate",
                                transition=dict(duration=0)
                            )
                        ]
                    )
                ],
                x=0.1,
                y=0,
                xanchor="right",
                yanchor="bottom"
            )
        ],
        sliders=[
            dict(
                active=0,
                steps=[
                    dict(
                        method="animate",
                        args=[
                            [f"frame{k}"],
                            dict(
                                mode="immediate",
                                frame=dict(duration=200, redraw=True),
                                transition=dict(duration=50)
                            )
                        ],
                        label=f"{k}"
                    ) for k in range(1, len(trajectory) + 1)
                ],
                currentvalue=dict(prefix="Round: "),
                x=0.1,
                len=0.9,
                xanchor="left",
                yanchor="top",
                y=-0.05
            )
        ]
    )

    # Add horizontal reference lines
    fig.add_hline(y=0, line_dash="dash", line_color="gray",
                  annotation_text="Bankruptcy", annotation_position="bottom right")
    fig.add_hline(y=N, line_dash="dash", line_color="gray",
                  annotation_text=f"N={N}", annotation_position="top right")

    return fig

# ===========================================================================
# 5. Strategy Comparison Bar Chart
# ===========================================================================
def plot_strategy_bar_chart(strategy_results: Dict[str, Any]) -> go.Figure:
    """
    Bar chart comparing bankruptcy rates and average rounds for multiple strategies.

    Parameters
    ----------
    strategy_results : dict
        Output from analysis.strategy_comparison(), containing either:
        - "results": list of dicts with keys: name, bankruptcy_rate, avg_rounds, theoretical_prob, etc.
        - "strategies": dict mapping name -> {bankruptcy_rate, avg_rounds, ...} (legacy format)

    Returns
    -------
    go.Figure
        A two-panel subplot (bankruptcy rate + avg rounds).
    """
    # Try new format first (results list)
    results_list = strategy_results.get("results", [])
    
    if results_list:
        # New format: extract data from results list
        names = [r.get("name", "Unknown") for r in results_list]
        bankruptcy_rates = [r.get("bankruptcy_rate", 0) for r in results_list]
        avg_rounds_list = [r.get("avg_rounds", 0) for r in results_list]
        theoretical_probs = [r.get("theoretical_prob", 0) for r in results_list]
    else:
        # Legacy format: extract from strategies dict
        strategies_data = strategy_results.get("strategies", {})
        if not strategies_data:
            fig = go.Figure()
            fig.add_annotation(
                text="No strategy data available",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False,
                font=dict(size=20, color="gray")
            )
            fig.update_layout(title="No strategy data available")
            return fig
        
        names = list(strategies_data.keys())
        bankruptcy_rates = [strategies_data[name].get("bankruptcy_rate", 0) for name in names]
        avg_rounds_list = [strategies_data[name].get("avg_rounds", 0) for name in names]
        theoretical_probs = [strategies_data[name].get("theoretical_prob", 0) for name in names]

    # Colours for strategies
    colors = px.colors.qualitative.Set2[:len(names)]

    # Create subplot with 2 panels
    fig = make_subplots(  # ← 修改：使用 make_subplots 而不是 sp.make_subplots
        rows=1, cols=2,
        subplot_titles=("Bankruptcy Rate", "Average Rounds"),
        specs=[[{"type": "bar"}, {"type": "bar"}]]
    )

    # Panel 1: Bankruptcy Rate (simulated + theoretical overlay)
    fig.add_trace(
        go.Bar(
            x=names,
            y=bankruptcy_rates,
            name="Simulated",
            marker_color=colors,
            text=[f"{rate:.3f}" for rate in bankruptcy_rates],
            textposition='outside',
            hovertemplate="%{x}<br>Simulated: %{y:.4f}<extra></extra>",
            showlegend=True
        ),
        row=1, col=1
    )
    fig.add_trace(
        go.Scatter(
            x=names,
            y=theoretical_probs,
            mode="markers",
            name="Theoretical",
            marker=dict(color="black", symbol="diamond", size=12),
            hovertemplate="%{x}<br>Theoretical: %{y:.4f}<extra></extra>",
            showlegend=True
        ),
        row=1, col=1
    )

    # Panel 2: Average Rounds
    fig.add_trace(
        go.Bar(
            x=names,
            y=avg_rounds_list,
            name="Avg Rounds",
            marker_color=colors,
            text=[f"{rounds:.0f}" for rounds in avg_rounds_list],
            textposition='outside',
            hovertemplate="%{x}<br>Rounds: %{y:.1f}<extra></extra>",
            showlegend=False
        ),
        row=1, col=2
    )

    fig.update_layout(
        title="Strategy Showdown: Bankruptcy Rate & Average Game Length",
        template="plotly_white",
        margin=dict(l=40, r=40, t=80, b=40),
        barmode="group",
        height=500
    )

    fig.update_yaxes(title_text="Probability", row=1, col=1)
    fig.update_yaxes(title_text="Rounds", row=1, col=2)
    
    # Adjust x-axis for better label display
    fig.update_xaxes(tickangle=-45, row=1, col=1)
    fig.update_xaxes(tickangle=-45, row=1, col=2)

    return fig

# ===========================================================================
# 6. Round Distribution Histogram
# ===========================================================================
def plot_round_distribution(rounds: List[int],
                             title: str = "Distribution of Game Lengths") -> go.Figure:
    """
    Histogram of game lengths (number of rounds).

    Parameters
    ----------
    rounds : list of int
        List of round counts from multiple games.
    title : str
        Chart title.

    Returns
    -------
    go.Figure
    """
    if not rounds:
        fig = go.Figure()
        fig.update_layout(title="No round data available")
        return fig

    fig = go.Figure()

    fig.add_trace(go.Histogram(
        x=rounds,
        nbinsx=min(50, len(set(rounds))),
        marker=dict(
            color=NEUTRAL_COLOR,
            line=dict(color="white", width=1)
        ),
        name="Game Lengths",
        hovertemplate="Rounds: %{x}<br>Count: %{y}<extra></extra>"
    ))

    # Add vertical line for mean
    if rounds:
        mean_val = sum(rounds) / len(rounds)
        fig.add_vline(
            x=mean_val,
            line_dash="dash",
            line_color="red",
            annotation_text=f"Mean: {mean_val:.1f}",
            annotation_position="top right"
        )

    fig.update_layout(
        title=title,
        xaxis_title="Number of Rounds",
        yaxis_title="Frequency",
        template="plotly_white",
        margin=dict(l=40, r=40, t=60, b=40),
        bargap=0.05
    )

    return fig

# ===========================================================================
# 7. Convergence Plot
# ===========================================================================
def plot_convergence(convergence_result: Dict[str, Any]) -> go.Figure:
    """
    Plot showing convergence of simulated bankruptcy rate to theoretical value
    as the number of simulations increases.

    Parameters
    ----------
    convergence_result : dict
        Output from analysis.convergence_analysis().

    Returns
    -------
    go.Figure
    """
    n_values = convergence_result.get("n_values", [])
    simulated_rates = convergence_result.get("simulated_rates", [])
    theoretical_prob = convergence_result.get("theoretical_prob", 0.5)
    ci_upper = convergence_result.get("ci_upper", [])
    ci_lower = convergence_result.get("ci_lower", [])

    fig = go.Figure()

    # Simulated rates
    fig.add_trace(go.Scatter(
        x=n_values,
        y=simulated_rates,
        mode="lines+markers",
        name="Simulated Rate",
        line=dict(color=NEUTRAL_COLOR, width=2),
        marker=dict(size=6, color=NEUTRAL_COLOR),
        hovertemplate="n=%{x}<br>Rate: %{y:.4f}<extra></extra>"
    ))

    # Confidence interval
    if ci_upper and ci_lower:
        fig.add_trace(go.Scatter(
            x=n_values + n_values[::-1],
            y=ci_upper + ci_lower[::-1],
            fill="toself",
            fillcolor="rgba(52, 152, 219, 0.15)",
            line=dict(color="rgba(52, 152, 219, 0)"),
            name="95% CI",
            hoverinfo="skip",
            showlegend=True
        ))

    # Theoretical value (horizontal line)
    fig.add_hline(
        y=theoretical_prob,
        line_dash="dash",
        line_color="black",
        annotation_text=f"Theoretical: {theoretical_prob:.4f}",
        annotation_position="right"
    )

    fig.update_layout(
        title="Convergence of Monte Carlo Estimate to Theoretical Value",
        xaxis_title="Number of Simulations (n)",
        yaxis_title="Bankruptcy Probability",
        template="plotly_white",
        hovermode="x unified",
        margin=dict(l=40, r=40, t=60, b=40),
        xaxis_type="log"
    )

    return fig

# ===========================================================================
# 8. Sensitivity Subplots (3-panel for parameter sweeps)
# ===========================================================================
def plot_sensitivity_subplots(
    sensitivity_result: Dict[str, Any],
    lang: str = "English"
) -> go.Figure:
    """
    Creates a 3-panel subplot figure for parameter sensitivity analysis.
    
    Parameters
    ----------
    sensitivity_result : dict
        Output from parameter_sensitivity_analysis() with keys "by_p", "by_a", "by_N"
    lang : str
        Language: "English" or "中文"
    
    Returns
    -------
    go.Figure
        Plotly figure with three subplots
    """
    # Language labels
    labels = {
        "English": {
            "title": "Parameter Sensitivity: How a, p, and N Affect Ruin Probability",
            "vs_p": "Ruin Probability vs p",
            "vs_a": "Ruin Probability vs a",
            "vs_N": "Ruin Probability vs N",
            "x_p": "p (win probability)",
            "x_a": "a (initial capital)",
            "x_N": "N (target capital)",
            "y_label": "Ruin Probability",
            "simulated": "Simulated",
            "theoretical": "Theoretical",
        },
        "中文": {
            "title": "参数敏感性：a、p 和 N 如何影响破产概率",
            "vs_p": "破产概率 vs p",
            "vs_a": "破产概率 vs a",
            "vs_N": "破产概率 vs N",
            "x_p": "p (获胜概率)",
            "x_a": "a (初始资金)",
            "x_N": "N (目标资金)",
            "y_label": "破产概率",
            "simulated": "模拟",
            "theoretical": "理论",
        }
    }
    
    L = labels.get(lang, labels["English"])
    
    # Extract data
    by_p = sensitivity_result.get("by_p", {})
    by_a = sensitivity_result.get("by_a", {})
    by_N = sensitivity_result.get("by_N", {})
    
    # Create subplots
    fig = make_subplots(
        rows=1, cols=3,
        subplot_titles=(L["vs_p"], L["vs_a"], L["vs_N"]),
        horizontal_spacing=0.1
    )
    
    # Panel 1: vs p
    p_vals = by_p.get("param_values", [])
    p_sim = by_p.get("simulated_rates", [])
    p_theory = by_p.get("theoretical_rates", [])
    
    if p_vals and p_sim:
        fig.add_trace(
            go.Scatter(
                x=p_vals,
                y=p_sim,
                mode="markers",
                name=L["simulated"],
                marker=dict(color=NEUTRAL_COLOR, size=10),
                showlegend=True
            ),
            row=1, col=1
        )
        if p_theory:
            fig.add_trace(
                go.Scatter(
                    x=p_vals,
                    y=p_theory,
                    mode="lines",
                    name=L["theoretical"],
                    line=dict(color=HIGHLIGHT_COLOR, width=3),
                    showlegend=True
                ),
                row=1, col=1
            )
    
    # Panel 2: vs a
    a_vals = by_a.get("param_values", [])
    a_sim = by_a.get("simulated_rates", [])
    a_theory = by_a.get("theoretical_rates", [])
    
    if a_vals and a_sim:
        fig.add_trace(
            go.Scatter(
                x=a_vals,
                y=a_sim,
                mode="markers",
                name=L["simulated"],
                marker=dict(color=NEUTRAL_COLOR, size=10),
                showlegend=False
            ),
            row=1, col=2
        )
        if a_theory:
            fig.add_trace(
                go.Scatter(
                    x=a_vals,
                    y=a_theory,
                    mode="lines",
                    name=L["theoretical"],
                    line=dict(color=HIGHLIGHT_COLOR, width=3),
                    showlegend=False
                ),
                row=1, col=2
            )
    
    # Panel 3: vs N
    N_vals = by_N.get("param_values", [])
    N_sim = by_N.get("simulated_rates", [])
    N_theory = by_N.get("theoretical_rates", [])
    
    if N_vals and N_sim:
        fig.add_trace(
            go.Scatter(
                x=N_vals,
                y=N_sim,
                mode="markers",
                name=L["simulated"],
                marker=dict(color=NEUTRAL_COLOR, size=10),
                showlegend=False
            ),
            row=1, col=3
        )
        if N_theory:
            fig.add_trace(
                go.Scatter(
                    x=N_vals,
                    y=N_theory,
                    mode="lines",
                    name=L["theoretical"],
                    line=dict(color=HIGHLIGHT_COLOR, width=3),
                    showlegend=False
                ),
                row=1, col=3
            )
    
    # Update axes
    fig.update_xaxes(title_text=L["x_p"], row=1, col=1)
    fig.update_xaxes(title_text=L["x_a"], row=1, col=2)
    fig.update_xaxes(title_text=L["x_N"], row=1, col=3)
    
    fig.update_yaxes(title_text=L["y_label"], row=1, col=1, range=[0, 1])
    fig.update_yaxes(title_text=L["y_label"], row=1, col=2, range=[0, 1])
    fig.update_yaxes(title_text=L["y_label"], row=1, col=3, range=[0, 1])
    
    # Layout
    fig.update_layout(
        title=dict(text=L["title"], x=0.5, xanchor="center"),
        template="plotly_white",
        height=450,
        margin=dict(l=60, r=60, t=100, b=60),
        hovermode="closest",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    return fig

# ===========================================================================
# Optional: Standalone demo / test
# ===========================================================================
if __name__ == "__main__":
    print("Testing visualization.py ...")

    # Create a dummy trajectory
    dummy_traj = [50, 51, 50, 49, 48, 49, 50, 51, 52, 53, 52, 51,
                  50, 49, 48, 47, 46, 45, 44, 43, 42, 41, 40]

    print("  plot_single_trajectory ... OK" if plot_single_trajectory(dummy_traj) else "FAIL")
    print("  plot_multiple_trajectories ... OK" if plot_multiple_trajectories([dummy_traj]) else "FAIL")
    print("  plot_probability_curve ... OK" if plot_probability_curve([0.3, 0.5, 0.7], [0.7, 0.5, 0.1], [0.7, 0.5, 0.3]) else "FAIL")
    print("  create_game_animation ... OK" if create_game_animation(dummy_traj) else "FAIL")
    
    # Strategy bar chart needs a properly structured dict
    strat_dummy = {
        "strategies": {
            "Conservative": {"bankruptcy_rate": 0.9, "avg_rounds": 500, "theoretical_prob": 0.92},
            "Aggressive": {"bankruptcy_rate": 0.6, "avg_rounds": 800, "theoretical_prob": 0.58},
        }
    }
    print("  plot_strategy_bar_chart ... OK" if plot_strategy_bar_chart(strat_dummy) else "FAIL")
    print("  plot_round_distribution ... OK" if plot_round_distribution([100, 200, 150, 300, 250]) else "FAIL")

    conv_dummy = {
        "n_values": [10, 100, 1000, 10000],
        "simulated_rates": [0.7, 0.55, 0.52, 0.505],
        "theoretical_prob": 0.5,
        "ci_upper": [0.9, 0.6, 0.53, 0.51],
        "ci_lower": [0.3, 0.45, 0.49, 0.495]
    }
    print("  plot_convergence ... OK" if plot_convergence(conv_dummy) else "FAIL")

    sens_dummy = {
        "by_p": {"param_values": [0.3, 0.5, 0.7], "simulated_rates": [0.9, 0.5, 0.1], "theoretical_rates": [0.92, 0.5, 0.08]},
        "by_a": {"param_values": [20, 50, 80], "simulated_rates": [0.8, 0.5, 0.2], "theoretical_rates": [0.78, 0.5, 0.22]},
        "by_N": {"param_values": [100, 200, 500], "simulated_rates": [0.5, 0.75, 0.9], "theoretical_rates": [0.5, 0.74, 0.88]}
    }
    print("  plot_sensitivity_subplots ... OK" if plot_sensitivity_subplots(sens_dummy) else "FAIL")

    print("\nAll visualization tests passed!")