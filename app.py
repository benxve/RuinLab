"""
Gambler's Ruin Interactive Simulation
A Streamlit application exploring the Gambler's Ruin problem through
Monte Carlo simulation and theoretical analysis.
"""

import streamlit as st
import numpy as np
import plotly.graph_objects as go
import sys
import os

# ---------------------------------------------------------------------------
# Ensure local modules are importable
# ---------------------------------------------------------------------------
_current_dir = os.path.dirname(os.path.abspath(__file__))
if _current_dir not in sys.path:
    sys.path.insert(0, _current_dir)

# ✅ 修正导入 - 只导入存在的函数
from simulation import (
    simulate_single_game, 
    monte_carlo_simulation, 
    calculate_theoretical_probability,
    calculate_expected_rounds
)
from analysis import (
    parameter_sensitivity_analysis, 
    strategy_comparison,
    convergence_analysis,
    PREDEFINED_STRATEGIES
)
from visualization import (
    plot_single_trajectory,
    plot_sensitivity_subplots,
    create_game_animation,
    plot_multiple_trajectories,
    plot_round_distribution,
    plot_convergence,
    plot_strategy_bar_chart
)

# ---------------------------------------------------------------------------
# Page Configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Gambler's Ruin Simulation",
    page_icon="🎲",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------------------------
# Language Configuration
# ---------------------------------------------------------------------------
LANGUAGES = {
    "English": {
        "title": "🎲 Gambler's Ruin – Interactive Simulation",
        "subtitle": "An interactive narrative simulation combining mathematical modelling, Monte Carlo simulation, and four-act visual storytelling.",
        "sidebar_title": "🎲 Gambler's Ruin",
        "params_header": "Simulation Parameters",
        "initial_capital": "Initial Capital (a)",
        "initial_capital_help": "The gambler's starting amount of money.",
        "target_capital": "Target Capital (N)",
        "target_capital_help": "The goal amount – gambling stops when capital reaches 0 or N.",
        "win_probability": "Win Probability (p)",
        "win_probability_help": "Probability of winning each individual bet.",
        "num_simulations": "Number of Simulations",
        "num_simulations_help": "Number of independent games to simulate for aggregate statistics.",
        "theoretical_ref": "Theoretical Reference",
        "ruin_prob": "Ruin Probability",
        "expected_rounds": "Expected Rounds",
        "footer_caption": "Based on the classical Gambler's Ruin problem. Simulation uses Monte Carlo methods with parameterisable settings.",
        
        # Act titles
        "act1_tab": "🎬 Act 1 – Understanding",
        "act1_header": "Act 1: Understanding the Game",
        "act1_desc": "Watch a **single gambler's ruin game** unfold round by round. Each round, the gambler either wins +1 or loses –1 according to the chosen win probability *p*. The game ends when the capital hits 0 (bankruptcy) or reaches the target *N* (success).",
        "act1_button": "🎲 Start One Game",
        
        "act2_tab": "📊 Act 2 – Exploration",
        "act2_header": "Act 2: Exploring Uncertainty",
        "act2_desc": "Run **many independent games** to see the distribution of outcomes. Individual trajectories appear as faint lines; the fastest bankruptcy and fastest win are highlighted. Observe how the empirical ruin rate converges toward the theoretical prediction as sample size grows.",
        "act2_button": "🔄 Re‑simulate",
        "act2_slider": "Simulation Count for Act 2",
        
        "act3_tab": "🔬 Act 3 – Parameter Sensitivity",
        "act3_header": "Act 3: Parameter Sensitivity",
        "act3_desc": "Explore how the **bankruptcy probability** changes as you vary key parameters. The orange line shows the theoretical prediction; blue markers show Monte Carlo estimates. Adjust the sidebar sliders to re‑compute sensitivity around different operating points.",
        "act3_vary": "Vary Parameter",
        "act3_button": "🔍 Run Sensitivity Analysis",
        "act3_table_header": "Sensitivity Analysis Summary",
        "act3_table_param": "Parameter",
        "act3_table_value": "Value",
        "act3_table_sim_ruin": "Sim. Ruin",
        "act3_table_theory": "Theory",
        "act3_table_diff": "Diff",
        
        "act4_tab": "⚔️ Act 4 – Strategy Showdown",
        "act4_header": "Act 4: Strategy Showdown",
        "act4_desc": "Compare different **gambling strategies** side by side. Each strategy is defined by a combination of initial capital *a*, target *N*, and win probability *p*. Which approach gives you the best chance of walking away a winner?",
        "act4_select_header": "Select Strategies",
        "act4_select_label": "Choose strategies to compare",
        "act4_select_help": "Select one or more predefined strategies.",
        "act4_custom_header": "Or define a custom strategy:",
        "act4_custom_a": "Custom a",
        "act4_custom_N": "Custom N",
        "act4_custom_p": "Custom p",
        "act4_custom_name": "Strategy Name",
        "act4_sims_label": "Simulations per strategy",
        "act4_button": "⚔️ Run Showdown",
        "act4_warning": "Please select at least one strategy or define a custom strategy.",
        "act4_charts_header": "Comparison Charts",
        "act4_table_header": "Summary Table",
        "act4_best_strategy": "🏆 **Best strategy: {name}** (bankruptcy rate = {rate:.4f})",
        "act4_info": "Click **Run Showdown** to compare strategies.",
        
        # Footer
        "footer": "Gambler's Ruin Interactive Simulation · Built with Streamlit & Plotly · Based on classical probability theory and Monte Carlo methods.",
    },
    "中文": {
        "title": "🎲 赌徒破产问题 – 交互式模拟",
        "subtitle": "结合数学建模、蒙特卡洛模拟和四幕视觉叙事的交互式模拟。",
        "sidebar_title": "🎲 赌徒破产",
        "params_header": "模拟参数",
        "initial_capital": "初始资金 (a)",
        "initial_capital_help": "赌徒的起始资金。",
        "target_capital": "目标资金 (N)",
        "target_capital_help": "目标金额 – 当资金达到 0 或 N 时停止赌博。",
        "win_probability": "获胜概率 (p)",
        "win_probability_help": "每次下注获胜的概率。",
        "num_simulations": "模拟次数",
        "num_simulations_help": "用于统计的独立游戏数量。",
        "theoretical_ref": "理论参考",
        "ruin_prob": "破产概率",
        "expected_rounds": "期望回合数",
        "footer_caption": "基于经典赌徒破产问题。使用蒙特卡洛方法进行模拟。",
        
        "act1_tab": "🎬 第一幕 – 理解",
        "act1_header": "第一幕：理解游戏",
        "act1_desc": "观看**单局赌徒破产游戏**的逐回合展开。每回合,赌徒根据获胜概率 *p* 赢得 +1 或输掉 –1。当资金达到 0(破产)或目标 *N*(成功)时游戏结束。",
        "act1_button": "🎲 开始一局游戏",
        
        "act2_tab": "📊 第二幕 – 探索",
        "act2_header": "第二幕:探索不确定性",
        "act2_desc": "运行**多局独立游戏**以查看结果分布。单个轨迹显示为淡线;最快破产和最快获胜会被突出显示。观察经验破产率如何随样本量增长而收敛到理论预测。",
        "act2_button": "🔄 重新模拟",
        "act2_slider": "第二幕模拟次数",
        
        "act3_tab": "🔬 第三幕 – 参数敏感性",
        "act3_header": "第三幕:参数敏感性",
        "act3_desc": "探索**破产概率**如何随关键参数变化。橙色线显示理论预测;蓝色标记显示蒙特卡洛估计。调整侧边栏滑块以重新计算不同操作点周围的敏感性。",
        "act3_vary": "变化参数",
        "act3_button": "🔍 运行敏感性分析",
        "act3_table_header": "敏感性分析摘要",
        "act3_table_param": "参数",
        "act3_table_value": "值",
        "act3_table_sim_ruin": "模拟破产率",
        "act3_table_theory": "理论值",
        "act3_table_diff": "差异",
        
        "act4_tab": "⚔️ 第四幕 – 策略对决",
        "act4_header": "第四幕:策略对决",
        "act4_desc": "并排比较不同的**赌博策略**。每个策略由初始资金 *a*、目标 *N* 和获胜概率 *p* 的组合定义。哪种方法能让你最有可能成为赢家?",
        "act4_select_header": "选择策略",
        "act4_select_label": "选择要比较的策略",
        "act4_select_help": "选择一个或多个预定义策略。",
        "act4_custom_header": "或定义自定义策略:",
        "act4_custom_a": "自定义 a",
        "act4_custom_N": "自定义 N",
        "act4_custom_p": "自定义 p",
        "act4_custom_name": "策略名称",
        "act4_sims_label": "每个策略的模拟次数",
        "act4_button": "⚔️ 运行对决",
        "act4_warning": "请至少选择一个策略或定义自定义策略。",
        "act4_charts_header": "对比图表",
        "act4_table_header": "汇总表",
        "act4_best_strategy": "🏆 **最佳策略: {name}** (破产率 = {rate:.4f})",
        "act4_info": "点击**运行对决**以比较策略。",
        
        "footer": "赌徒破产交互式模拟 · 使用 Streamlit 和 Plotly 构建 · 基于经典概率论和蒙特卡洛方法。",
    }
}


# ===========================================================================
# Session State Initialization
# ===========================================================================
if "act1_trajectory" not in st.session_state:
    st.session_state.act1_trajectory = None
if "act1_stats" not in st.session_state:
    st.session_state.act1_stats = None
if "act2_results" not in st.session_state:
    st.session_state.act2_results = None
if "act4_results" not in st.session_state:
    st.session_state.act4_results = None
    
# ---------------------------------------------------------------------------
# Session state initialization
# ---------------------------------------------------------------------------
DEFAULTS = {
    "language": "English",
    "act1_trajectory": None,
    "act1_stats": None,
    "act2_results": None,
    "act4_results": None,
}

for key, default in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = default
        
# ---------------------------------------------------------------------------
# Sidebar – Language Selector & Global Controls
# ---------------------------------------------------------------------------
with st.sidebar:
    # 语言选择器
    selected_language = st.selectbox(
        "🌐 Language / 语言",
        options=["English", "中文"],
        index=["English", "中文"].index(st.session_state.get("language", "English")),
        key="language_selector"
    )
    
    st.session_state.language = selected_language
    st.markdown("---")

# Get current language texts
lang = LANGUAGES[st.session_state.language]

# Sidebar parameters
with st.sidebar:
    st.title(lang["sidebar_title"])
    st.markdown("---")
    st.header(lang["params_header"])
    
    a = st.slider(
        lang["initial_capital"],
        min_value=1,
        max_value=99,
        value=50,
        step=1,
        help=lang["initial_capital_help"],
    )
    
    N = st.slider(
        lang["target_capital"],
        min_value=max(2, a + 1),
        max_value=200,
        value=100,
        step=1,
        help=lang["target_capital_help"],
    )
    
    p = st.slider(
        lang["win_probability"],
        min_value=0.01,
        max_value=0.99,
        value=0.49,
        step=0.01,
        help=lang["win_probability_help"],
    )
    
    n_sims = st.slider(
        lang["num_simulations"],
        min_value=10,
        max_value=10000,
        value=500,
        step=100,
        help=lang["num_simulations_help"],
    )
    
    # Theoretical reference
    theo_prob = calculate_theoretical_probability(a, N, p)
    exp_rounds = calculate_expected_rounds(a, N, p)
    
    st.markdown("---")
    st.header(lang["theoretical_ref"])
    st.metric(lang["ruin_prob"], f"{theo_prob:.4f}")
    st.metric(lang["expected_rounds"], f"{exp_rounds:.1f}")
    
    st.markdown("---")
    st.caption(lang["footer_caption"])

# ---------------------------------------------------------------------------
# Main Title
# ---------------------------------------------------------------------------
st.title(lang["title"])
st.markdown(f"**{lang['subtitle']}**")
st.markdown("---")

# ---------------------------------------------------------------------------
# Act Selection via Tabs
# ---------------------------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs([
    lang["act1_tab"],
    lang["act2_tab"],
    lang["act3_tab"],
    lang["act4_tab"],
])


# ===========================================================================
# ACT 1 – Understanding (Single Game Simulation)
# ===========================================================================
# ===========================================================================
# ACT 1 – Understanding (Single Game Simulation)
# ===========================================================================
with tab1:
    st.header(lang["act1_header"])
    st.markdown(lang["act1_desc"])

    col1a, col1b = st.columns([2, 1])

    with col1a:
        if st.button(lang["act1_button"], key="btn_act1", use_container_width=True):
            with st.spinner("Simulating game…"):
                is_bankrupt, num_rounds, trajectory = simulate_single_game(a, N, p)
                st.session_state.act1_trajectory = trajectory
                st.session_state.act1_stats = {
                    "is_bankrupt": is_bankrupt,
                    "num_rounds": num_rounds,
                    "final_money": trajectory[-1],
                    "max_money": max(trajectory),
                    "min_money": min(trajectory),
                }

        # ✅ 修复:检查 session_state 中是否有数据
        if "act1_trajectory" in st.session_state and st.session_state.act1_trajectory is not None:
            trajectory = st.session_state.act1_trajectory
            stats = st.session_state.act1_stats

            st.subheader("Game Animation")
            anim_fig = create_game_animation(trajectory)
            st.plotly_chart(anim_fig, use_container_width=True, key="act1_anim")

            st.subheader("Static Trajectory View")
            static_fig = plot_single_trajectory(trajectory)
            st.plotly_chart(static_fig, use_container_width=True, key="act1_static")
        else:
            # ✅ 添加:初始状态的提示
            st.info("👈 Click **Start One Game** to begin the simulation.")

    with col1b:
        # ✅ 修复:同样的检查逻辑
        if "act1_stats" in st.session_state and st.session_state.act1_stats is not None:
            stats = st.session_state.act1_stats
            outcome = "💀 Bankruptcy" if stats["is_bankrupt"] else "🏆 Success"

            st.subheader("Game Results")
            st.metric("Outcome", outcome)
            st.metric("Total Rounds", stats["num_rounds"])
            st.metric("Final Capital", stats["final_money"])
            st.metric("Peak Capital", stats["max_money"])
            st.metric("Lowest Capital", stats["min_money"])
            st.metric("Theoretical Ruin Prob.", f"{theo_prob:.4f}")

            if stats["is_bankrupt"]:
                st.warning(
                    f"The gambler went bankrupt after {stats['num_rounds']} rounds. "
                    f"Theoretical ruin probability was {theo_prob:.2%}."
                )
            else:
                st.success(
                    f"The gambler reached the target of {N} in {stats['num_rounds']} rounds! "
                    f"Theoretical ruin probability was {theo_prob:.2%}."
                )
        else:
            st.info("Click **Start One Game** to begin.")
            
# ===========================================================================
# ACT 2 – Exploration (Multiple Trajectories & Convergence)
# ===========================================================================
with tab2:
    st.header(lang["act2_header"])
    st.markdown(lang["act2_desc"])

    act2_n = st.slider(
        lang["act2_slider"],
        min_value=10,
        max_value=10000,
        value=500,
        step=10,
        key="act2_slider",
    )

    col2a, col2b = st.columns([1, 1])

    with col2a:
        if st.button(lang["act2_button"], key="btn_act2", use_container_width=True):
            with st.spinner(f"Running {act2_n} simulations…"):
                st.session_state.act2_results = monte_carlo_simulation(
                    a, N, p, n_simulations=act2_n
                )

        if st.session_state.act2_results is not None:
            results = st.session_state.act2_results
            trajectories = results.get("all_trajectories", [])

            st.subheader(f"Trajectory Overlay ({len(trajectories)} games)")
            if trajectories:
                multi_fig = plot_multiple_trajectories(trajectories)
                st.plotly_chart(multi_fig, use_container_width=True, key="act2_multi")
            else:
                st.warning("No trajectories were saved.")

            st.subheader("Game Length Distribution")
            rounds_list = results.get("round_distribution", [])
            if rounds_list:
                hist_fig = plot_round_distribution(rounds_list)
                st.plotly_chart(hist_fig, use_container_width=True, key="act2_hist")
            else:
                st.info("No round data available for histogram.")

    with col2b:
        if st.session_state.act2_results is not None:
            results = st.session_state.act2_results
            bank_rate = results.get("bankruptcy_rate", 0.0)
            avg_rds = results.get("avg_rounds", 0.0)
            theo = results.get("theoretical_prob", theo_prob)

            st.subheader("Aggregate Statistics")
            st.metric(
                "Bankruptcy Rate (Simulated)",
                f"{bank_rate:.4f}",
                delta=f"{bank_rate - theo:.4f} vs theory",
            )
            st.metric("Average Rounds", f"{avg_rds:.1f}")
            st.metric("Theoretical Ruin Prob.", f"{theo:.4f}")

            diff_pct = abs(bank_rate - theo) / max(theo, 1e-9) * 100 if theo > 1e-9 else 0.0
            st.caption(f"Deviation from theory: {diff_pct:.2f}%")

            st.subheader("Convergence to Theory")
            conv_result = convergence_analysis(a, N, p, max_n=act2_n, num_points=30)
            conv_fig = plot_convergence(conv_result)
            st.plotly_chart(conv_fig, use_container_width=True, key="act2_conv")
        else:
            st.info("Click **Re‑simulate** to run the experiment.")
            
# ===========================================================================
# ACT 3 – Parameter Sensitivity
# ===========================================================================
with tab3:
    st.header(lang["act3_header"])
    st.markdown(lang["act3_desc"])
    
    # 用户选择要变化的参数
    vary_param = st.radio(
        lang["act3_vary"],
        ["p (Win Probability)", "a (Initial Capital)", "N (Target)"],
        key="vary_param_act3"
    )
    
    # 根据选择的参数，显示对应的基准值设置
    st.markdown("**Base Parameters (for other variables):**")
    
    col3a, col3b, col3c = st.columns(3)
    
    with col3a:
        if vary_param != "p (Win Probability)":
            base_p = st.slider(
                "Base p",
                min_value=0.3,
                max_value=0.7,
                value=0.48,
                step=0.01,
                key="base_p_act3"
            )
        else:
            base_p = p
    
    with col3b:
        if vary_param != "a (Initial Capital)":
            base_a = st.slider(
                "Base a",
                min_value=10,
                max_value=90,
                value=50,
                step=5,
                key="base_a_act3"
            )
        else:
            base_a = a
    
    with col3c:
        if vary_param != "N (Target)":
            base_N = st.slider(
                "Base N",
                min_value=100,
                max_value=500,
                value=100,
                step=50,
                key="base_N_act3"
            )
        else:
            base_N = N
    
    n_sim_sensitivity = st.number_input(
        "Simulations per point",
        min_value=100,
        max_value=5000,
        value=1000,
        step=100,
        key="n_sim_sensitivity_act3"
    )
    
    # 运行分析按钮
    if st.button(lang["act3_button"], key="run_sensitivity_act3", use_container_width=True):
        with st.spinner("Running sensitivity analysis (this may take 30-60 seconds)..."):
            # 根据用户选择的参数进行分析
            if vary_param == "p (Win Probability)":
                result = parameter_sensitivity_analysis(
                    vary_param="p",
                    base_a=base_a,
                    base_N=base_N,
                    p_range=(0.3, 0.7, 9),
                    n_simulations=n_sim_sensitivity
                )
            elif vary_param == "a (Initial Capital)":
                result = parameter_sensitivity_analysis(
                    vary_param="a",
                    base_N=base_N,
                    base_p=base_p,
                    a_range=(10, 90, 9),
                    n_simulations=n_sim_sensitivity
                )
            else:  # N (Target)
                result = parameter_sensitivity_analysis(
                    vary_param="N",
                    base_a=base_a,
                    base_p=base_p,
                    N_range=(100, 500, 9),
                    n_simulations=n_sim_sensitivity
                )
            
            st.session_state["sensitivity_result"] = result
            st.success("✅ Sensitivity analysis complete!")
    
    # 显示结果
    if "sensitivity_result" in st.session_state:
        result = st.session_state["sensitivity_result"]
        
        # 显示当前配置
        st.markdown("### Current Configuration")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Varying Parameter", result["vary_param"])
        with col2:
            st.metric("Data Points", len(result["param_values"]))
        with col3:
            st.metric("Simulations/Point", n_sim_sensitivity)
        
        # 显示基准参数
        st.markdown("**Base Parameters:**")
        base_info = []
        if "fixed_params" in result:
            for key, val in result["fixed_params"].items():
                if isinstance(val, float):
                    base_info.append(f"{key} = {val:.2f}")
                else:
                    base_info.append(f"{key} = {val}")
        st.info(" | ".join(base_info))
        
        # 绘制图表
        fig = go.Figure()
        
        # 模拟数据点
        fig.add_trace(go.Scatter(
            x=result["param_values"],
            y=result["simulated_rates"],
            mode="markers",
            name="Simulated",
            marker=dict(color="#3498DB", size=12),
            hovertemplate=f"{result['vary_param']}: %{{x}}<br>Ruin Prob: %{{y:.4f}}<extra></extra>"
        ))
        
        # 理论曲线
        fig.add_trace(go.Scatter(
            x=result["param_values"],
            y=result["theoretical_rates"],
            mode="lines",
            name="Theoretical",
            line=dict(color="#ff7f0e", width=3),
            hovertemplate=f"{result['vary_param']}: %{{x}}<br>Theoretical: %{{y:.4f}}<extra></extra>"
        ))
        
        fig.update_layout(
            title=f"Ruin Probability vs {result['vary_param']}",
            xaxis_title=result['vary_param'],
            yaxis_title="Ruin Probability",
            template="plotly_white",
            hovermode="x unified",
            height=500,
            yaxis=dict(range=[0, 1])
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # 数据表格
        with st.expander("📊 View Data Table"):
            table_data = []
            for i, val in enumerate(result["param_values"]):
                table_data.append({
                    lang["act3_table_param"]: result['vary_param'],
                    lang["act3_table_value"]: f"{val:.2f}" if isinstance(val, float) else str(val),
                    lang["act3_table_sim_ruin"]: f"{result['simulated_rates'][i]:.4f}",
                    lang["act3_table_theory"]: f"{result['theoretical_rates'][i]:.4f}",
                    lang["act3_table_diff"]: f"{abs(result['simulated_rates'][i] - result['theoretical_rates'][i]):.4f}",
                })
            st.dataframe(table_data, use_container_width=True)
    
    else:
        st.info("👈 Click 'Run Sensitivity Analysis' to start.")

# ===========================================================================
# ACT 4 – Strategy Showdown
# ===========================================================================
with tab4:
    st.header(lang["act4_header"])
    st.markdown(lang["act4_desc"])
    
    col4a, col4b = st.columns([1, 1])
    
    with col4a:
        st.subheader(lang["act4_select_header"])
        
        # 显示预定义策略供选择
        strategy_names = list(PREDEFINED_STRATEGIES.keys())
        selected_strategies = st.multiselect(
            lang["act4_select_label"],
            options=strategy_names,
            default=[],
            help=lang["act4_select_help"],
            key="selected_strategies_act4"
        )
        
        st.markdown("---")
        st.subheader(lang["act4_custom_header"])
        
        custom_a = st.number_input(
            lang["act4_custom_a"],
            min_value=1,
            max_value=99,
            value=50,
            step=1,
            key="custom_a_act4"
        )
        
        custom_N = st.number_input(
            lang["act4_custom_N"],
            min_value=custom_a + 1,
            max_value=200,
            value=100,
            step=1,
            key="custom_N_act4"
        )
        
        custom_p = st.slider(
            lang["act4_custom_p"],
            min_value=0.01,
            max_value=0.99,
            value=0.49,
            step=0.01,
            key="custom_p_act4"
        )
        
        custom_name = st.text_input(
            lang["act4_custom_name"],
            value="Custom Strategy",
            key="custom_name_act4"
        )
        
        add_custom = st.checkbox(
            "Include custom strategy in comparison",
            value=False,
            key="add_custom_act4"
        )
    
    with col4b:
        n_sims_showdown = st.slider(
            lang["act4_sims_label"],
            min_value=100,
            max_value=10000,
            value=1000,
            step=100,
            key="n_sims_showdown_act4"
        )
        
        if st.button(lang["act4_button"], key="btn_act4", use_container_width=True):
            # 构建策略字典
            strategies_to_compare = {}
            
            # 添加选中的预定义策略
            for name in selected_strategies:
                strategies_to_compare[name] = PREDEFINED_STRATEGIES[name]
            
            # 添加自定义策略
            if add_custom:
                strategies_to_compare[custom_name] = {
                    "a": custom_a,
                    "N": custom_N,
                    "p": custom_p
                }
            
            if len(strategies_to_compare) == 0:
                st.warning(lang["act4_warning"])
            else:
                with st.spinner(f"Running showdown with {len(strategies_to_compare)} strategies..."):
                    comparison_result = strategy_comparison(
                        n_simulations=n_sims_showdown,
                        strategies=strategies_to_compare
                    )
                    st.session_state.act4_results = comparison_result
                    st.success(f"✅ Showdown complete! Compared {len(strategies_to_compare)} strategies.")
    
    
    # 显示结果 - ✅ 添加额外的条件检查
        if st.session_state.act4_results is not None:
            results = st.session_state.act4_results["results"]
            
            st.markdown("---")
            st.subheader(lang["act4_charts_header"])
            
            # ✅ 确保图表只在 Act 4 tab 内渲染
            bar_fig = plot_strategy_bar_chart(st.session_state.act4_results)
            st.plotly_chart(bar_fig, use_container_width=True, key="act4_bar_chart")  # 改用更明确的 key
            
            # 汇总表格
            st.subheader(lang["act4_table_header"])
            
            table_data = []
            for item in results:
                table_data.append({
                    "Strategy": item["name"],
                    "Initial (a)": item["a"],
                    "Target (N)": item["N"],
                    "Win Prob (p)": f"{item['p']:.2f}",
                    "Bankruptcy Rate": f"{item['bankruptcy_rate']:.4f}",
                    "Avg Rounds": f"{item['avg_rounds']:.1f}",
                    "Theoretical": f"{item['theoretical_prob']:.4f}",
                })
            
            st.dataframe(table_data, use_container_width=True)
            
            # 找出最佳策略
            best_strategy = min(results, key=lambda x: x["bankruptcy_rate"])
            st.success(
                lang["act4_best_strategy"].format(
                    name=best_strategy["name"],
                    rate=best_strategy["bankruptcy_rate"]
                )
            )
        else:
            st.info(lang["act4_info"])
# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown("---")
st.caption(lang["footer"])