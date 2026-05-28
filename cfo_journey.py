import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from scipy.optimize import brentq
import random

st.set_page_config(
    page_title="CFO Journey — Corporate Finance Simulation",
    page_icon="🏢",
    layout="wide"
)

# =========================================================
# THEME & HELPERS
# =========================================================

def pct(x, d=2): return f"{round(x, d)}%"
def cr(x): return f"₹{x:,.2f} Cr"
def metric_delta(label, value, delta=None):
    st.metric(label, value, delta)

# =========================================================
# COMPANY STATE (session)
# =========================================================

def init_company():
    return {
        "name": "Bharatverse Technologies Ltd.",
        "year": 1,
        "stage": "startup",
        "revenue": 50.0,
        "cogs_pct": 60.0,
        "opex_pct": 25.0,
        "interest": 2.0,
        "tax_rate": 25.0,
        "dep_pct": 3.0,
        "total_assets": 80.0,
        "equity": 60.0,
        "debt": 20.0,
        "cash": 10.0,
        "debtors": 15.0,
        "inventory": 20.0,
        "creditors": 8.0,
        "shares": 10.0,
        "cmp": 60.0,
        "beta": 1.2,
        "rf": 7.0,
        "erp": 6.0,
        "decisions": [],
        "scores": {},
        "milestones": [],
        "total_score": 0,
        "chapter": 1,
    }

if "company" not in st.session_state:
    st.session_state.company = init_company()

c = st.session_state.company

# =========================================================
# HEADER
# =========================================================

st.markdown("""
<style>
.cfo-header {
    background: linear-gradient(135deg, #0D1B3E 0%, #174EA6 100%);
    padding: 20px; border-radius: 12px; margin-bottom: 20px;
    color: white; text-align: center;
}
.chapter-badge {
    background: #F5A623; color: #0D1B3E; padding: 4px 16px;
    border-radius: 20px; font-weight: bold; font-size: 14px;
}
</style>
""", unsafe_allow_html=True)

st.markdown(f"""
<div class="cfo-header">
    <h1>🏢 The CFO Journey</h1>
    <h3>Corporate Finance Capstone Simulation</h3>
    <p>You are the <strong>CFO of {c['name']}</strong> — navigate 10 chapters of real financial decisions</p>
    <span class="chapter-badge">Chapter {c['chapter']} of 10 | Year {c['year']} | Score: {c['total_score']}/1000</span>
</div>
""", unsafe_allow_html=True)

# =========================================================
# SIDEBAR — Navigation & Dashboard
# =========================================================

st.sidebar.title("📊 CFO Dashboard")
st.sidebar.markdown(f"**Company:** {c['name']}")
st.sidebar.markdown(f"**Stage:** {c['stage'].title()}")
st.sidebar.markdown(f"**Year:** {c['year']}")
st.sidebar.divider()

# Key metrics
revenue = c["revenue"]
cogs = revenue * c["cogs_pct"]/100
gp = revenue - cogs
opex = revenue * c["opex_pct"]/100
dep = revenue * c["dep_pct"]/100
ebitda = gp - opex
ebit = ebitda - dep
ebt = ebit - c["interest"]
pat = max(ebt * (1 - c["tax_rate"]/100), 0)
eps = pat / c["shares"] if c["shares"] > 0 else 0

st.sidebar.metric("Revenue", cr(revenue))
st.sidebar.metric("EBIT", cr(round(ebit,2)))
st.sidebar.metric("PAT", cr(round(pat,2)))
st.sidebar.metric("EPS", f"₹{round(eps,2)}")
st.sidebar.metric("Share Price", f"₹{c['cmp']}")
st.sidebar.divider()

de_ratio = c["debt"]/c["equity"] if c["equity"] > 0 else 0
ke = c["rf"] + c["beta"] * c["erp"]
kd_at = c["interest"]/c["debt"]*100*(1-c["tax_rate"]/100) if c["debt"] > 0 else 0
total_capital = c["debt"] + c["equity"]
wacc = (c["equity"]/total_capital)*ke + (c["debt"]/total_capital)*kd_at

st.sidebar.metric("D/E Ratio", round(de_ratio,2))
st.sidebar.metric("WACC", pct(wacc))
st.sidebar.metric("Ke (CAPM)", pct(ke))
st.sidebar.divider()

ccc = (c["inventory"]/(revenue*c["cogs_pct"]/100/365) +
       c["debtors"]/(revenue/365) -
       c["creditors"]/(revenue*c["cogs_pct"]/100*0.6/365))
st.sidebar.metric("Cash Conversion Cycle", f"{round(ccc,1)} days")
st.sidebar.metric("Cash Balance", cr(c["cash"]))

# Navigation
st.sidebar.divider()
chapter = st.sidebar.selectbox("📖 Navigate Chapters", [
    "🎬 Prologue — Meet Your Company",
    "Chapter 1 — Time Value & Valuation",
    "Chapter 2 — Capital Budgeting",
    "Chapter 3 — Risk, Return & CAPM",
    "Chapter 4 — Cost of Capital & WACC",
    "Chapter 5 — Capital Structure",
    "Chapter 6 — Raising Equity (IPO Decision)",
    "Chapter 7 — Payout Policy",
    "Chapter 8 — Debt Financing",
    "Chapter 9 — Working Capital",
    "Chapter 10 — Forecasting & Strategy",
    "🏆 CFO Report Card",
])

if st.sidebar.button("🔄 Reset Company"):
    st.session_state.company = init_company()
    st.rerun()

# =========================================================
# PROLOGUE
# =========================================================

if chapter == "🎬 Prologue — Meet Your Company":
    st.header("🎬 Prologue — Welcome, CFO!")

    col1, col2 = st.columns([2,1])
    with col1:
        st.markdown(f"""
## Your Mission

You have just been appointed **Chief Financial Officer** of **{c['name']}** —
a fast-growing Indian technology company operating in the B2B SaaS and fintech space.

You will navigate the company through **10 critical financial chapters** —
each representing a real-world CFO decision.

---

## The Story So Far

**Year 1:** Bharatverse was founded 3 years ago by two IIT graduates.
The company has:
- ₹50 Crore annual revenue (growing fast)
- 10 lakh equity shares held by promoters + early investors
- A small ₹20 Cr term loan from HDFC Bank
- Strong recurring revenue from enterprise clients
- Listed aspirations within 2–3 years

**Your job:** Make the right decisions to maximise **shareholder wealth**
while maintaining **financial stability** and **operational efficiency**.

---

## How to Play

1. Navigate through all 10 chapters using the sidebar
2. Each chapter presents a real CFO decision
3. Analyse the numbers, apply the theory, choose wisely
4. Your **score** (0–100 per chapter) reflects decision quality
5. The **Final Report Card** shows your CFO rating

> 💡 **Tip:** Every decision updates the company's financial state — your choices in early chapters affect later chapters!
""")

    with col2:
        st.markdown("### 📋 Starting Balance Sheet")
        bs_data = pd.DataFrame({
            "Assets": ["Cash", "Debtors", "Inventory", "Fixed Assets", "TOTAL"],
            "₹ Cr": [c["cash"], c["debtors"], c["inventory"],
                      c["total_assets"]-c["cash"]-c["debtors"]-c["inventory"],
                      c["total_assets"]]
        })
        st.table(bs_data)

        liab_data = pd.DataFrame({
            "Liabilities": ["Creditors", "Term Loan", "Equity", "TOTAL"],
            "₹ Cr": [c["creditors"], c["debt"], c["equity"],
                      c["creditors"]+c["debt"]+c["equity"]]
        })
        st.table(liab_data)

        fig = go.Figure(go.Pie(
            labels=["Cash","Debtors","Inventory","Fixed Assets"],
            values=[c["cash"], c["debtors"], c["inventory"],
                    c["total_assets"]-c["cash"]-c["debtors"]-c["inventory"]],
            hole=0.4
        ))
        fig.update_layout(title="Asset Mix", height=280, margin=dict(t=40,b=0))
        st.plotly_chart(fig, use_container_width=True)

    st.success("✅ You're ready to begin! Navigate to **Chapter 1** from the sidebar.")

# =========================================================
# CHAPTER 1 — TVM & VALUATION
# =========================================================

elif chapter == "Chapter 1 — Time Value & Valuation":
    st.header("Chapter 1 — Time Value of Money & Valuation")

    st.info("""
**Situation:** A potential acquirer has offered to buy Bharatverse for ₹250 Crore (upfront).
Alternatively, you believe the company's intrinsic value is higher.
As CFO, you must value the company yourself before deciding.
""")

    st.subheader("🔢 DCF Valuation — Bharatverse")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Your FCF Forecasts:**")
        fcf_vals = []
        for i in range(1, 6):
            default = round(pat * (1 + 0.25*i) * 0.8, 2)
            fcf = st.number_input(f"FCF Year {i} (₹ Cr)", value=default, key=f"fcf_{i}")
            fcf_vals.append(fcf)
    with col2:
        wacc_dcf = st.number_input("WACC (%)", value=round(wacc,2))
        g_term = st.number_input("Terminal Growth Rate (%)", value=6.0)
        net_debt = c["debt"] - c["cash"]

    r = wacc_dcf/100
    pv_fcfs = sum(fcf/(1+r)**t for t, fcf in enumerate(fcf_vals, 1))
    tv = fcf_vals[-1]*(1+g_term/100)/(r-g_term/100) if r > g_term/100 else 0
    pv_tv = tv/(1+r)**5
    ev = pv_fcfs + pv_tv
    equity_val = ev - net_debt
    intrinsic_per_share = equity_val/c["shares"]

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("PV of FCFs", cr(round(pv_fcfs,2)))
    col2.metric("PV of Terminal Value", cr(round(pv_tv,2)))
    col3.metric("Enterprise Value", cr(round(ev,2)))
    col4.metric("Intrinsic Value/Share", f"₹{round(intrinsic_per_share,2)}")

    offer_per_share = 250/c["shares"]

    if intrinsic_per_share > offer_per_share * 1.1:
        st.error(f"❌ Acquirer's offer (₹{round(offer_per_share,2)}/share = ₹250Cr) is significantly below intrinsic value (₹{round(intrinsic_per_share,2)}/share). **Reject the offer.**")
        decision = "Correctly rejected undervalued offer"
        score_ch1 = 90
    elif intrinsic_per_share < offer_per_share * 0.9:
        st.success(f"✅ Acquirer's offer is at a premium to intrinsic value. **Consider accepting.**")
        decision = "Considered accepting premium offer"
        score_ch1 = 85
    else:
        st.info(f"Offer is near intrinsic value. Negotiate for better terms.")
        decision = "Negotiating at fair value"
        score_ch1 = 80

    st.subheader("📚 Concept Check — TVM")
    q1 = st.radio("Which statement best describes the terminal value?",
                   ["PV of all FCFs beyond the forecast period",
                    "The price paid to exit the business today",
                    "The book value at year 5",
                    "The total revenue in year 5"])

    if st.button("Submit Chapter 1", key="ch1_submit"):
        total = score_ch1 + (10 if q1 == "PV of all FCFs beyond the forecast period" else 0)
        c["scores"]["Chapter 1"] = min(total, 100)
        c["total_score"] = sum(c["scores"].values())
        c["decisions"].append(f"Ch1: {decision}")
        c["cmp"] = max(c["cmp"], round(intrinsic_per_share*0.8, 2))
        c["chapter"] = max(c["chapter"], 2)
        st.success(f"✅ Chapter 1 Score: {min(total,100)}/100")
        st.balloons()

    with st.expander("📘 Theory Recap — TVM & DCF"):
        st.markdown("""
**Key Formulas:**
- PV = FV / (1+r)ⁿ
- NPV = Σ[FCFt/(1+WACC)t] - Initial Investment
- Terminal Value = FCFn(1+g) / (WACC-g)
- Enterprise Value = PV(FCFs) + PV(TV)
- Equity Value = EV - Net Debt
- Intrinsic Value/Share = Equity Value / Shares

**Gordon Growth Model:** P = D₁/(Ke-g)
**P/E Method:** Value = EPS × Industry P/E
""")

# =========================================================
# CHAPTER 2 — CAPITAL BUDGETING
# =========================================================

elif chapter == "Chapter 2 — Capital Budgeting":
    st.header("Chapter 2 — Capital Budgeting Decision")

    st.info(f"""
**Situation:** Bharatverse has ₹{round(c['cash']*0.8,1)} Cr available for investment.
The board has shortlisted 3 projects. As CFO, you must evaluate and recommend.
""")

    projects = {
        "Project Alpha — Cloud Data Centre": {
            "investment": 15.0,
            "fcfs": [3.0, 4.5, 5.5, 6.0, 7.0],
            "desc": "Owned data centre; reduces cloud costs; strategic asset"
        },
        "Project Beta — AI Product R&D": {
            "investment": 8.0,
            "fcfs": [0.5, 1.5, 3.0, 5.0, 8.0],
            "desc": "High-risk R&D; low early returns but high upside"
        },
        "Project Gamma — Acquisition of Rival": {
            "investment": 25.0,
            "fcfs": [5.0, 6.0, 7.0, 8.0, 9.0],
            "desc": "Acquisition; immediate revenue; integration risk"
        }
    }

    wacc_cb = round(wacc, 2)

    st.subheader(f"📊 Project Evaluation (WACC = {pct(wacc_cb)})")

    results = []
    for proj_name, proj in projects.items():
        invest = proj["investment"]
        fcfs_p = proj["fcfs"]
        r_p = wacc_cb/100

        npv = -invest + sum(fcf/(1+r_p)**t for t, fcf in enumerate(fcfs_p, 1))
        try:
            irr = brentq(
                lambda r: -invest + sum(fcf/(1+r)**t for t, fcf in enumerate(fcfs_p, 1)),
                0.001, 10.0
            )*100
        except:
            irr = 0

        pi = (npv + invest) / invest
        pbp = 0
        cumulative = 0
        for t, fcf in enumerate(fcfs_p, 1):
            cumulative += fcf
            if cumulative >= invest:
                pbp = t - (cumulative-invest)/fcf
                break
        if pbp == 0: pbp = 5

        results.append({
            "Project": proj_name,
            "Investment (₹ Cr)": invest,
            "NPV (₹ Cr)": round(npv,2),
            "IRR (%)": round(irr,2),
            "PI": round(pi,3),
            "Payback (yrs)": round(pbp,2),
            "Recommend": "✅ Accept" if npv > 0 else "❌ Reject"
        })

    df_results = pd.DataFrame(results)
    st.dataframe(df_results, use_container_width=True)

    best_npv = max(results, key=lambda x: x["NPV (₹ Cr)"])
    st.success(f"Highest NPV Project: **{best_npv['Project']}** (NPV = ₹{best_npv['NPV (₹ Cr)']} Cr)")

    selected = st.radio("Which project do you recommend to the board?",
                         [p for p in projects.keys()])

    q_cb = st.radio("What happens to NPV when WACC increases?",
                     ["NPV decreases (higher discount reduces PV of FCFs)",
                      "NPV increases (less discounting needed)",
                      "NPV is unaffected by WACC",
                      "NPV becomes negative always"])

    if st.button("Submit Chapter 2", key="ch2_submit"):
        correct = selected == best_npv["Project"]
        correct_q = q_cb == "NPV decreases (higher discount reduces PV of FCFs)"
        score_ch2 = (60 if correct else 30) + (20 if correct_q else 0) + 20
        c["scores"]["Chapter 2"] = min(score_ch2, 100)
        c["total_score"] = sum(c["scores"].values())
        c["decisions"].append(f"Ch2: Chose {selected[:20]}")
        # Update company state
        chosen = projects[selected]
        c["cash"] -= chosen["investment"]
        c["total_assets"] += chosen["investment"]
        c["revenue"] += chosen["fcfs"][0]
        c["chapter"] = max(c["chapter"], 3)
        st.success(f"✅ Chapter 2 Score: {min(score_ch2,100)}/100")
        if correct:
            st.success("🎯 Correct choice! Highest NPV project selected.")
        else:
            st.warning(f"Consider: {best_npv['Project']} has higher NPV.")
        st.balloons()

    with st.expander("📘 Theory Recap — Capital Budgeting"):
        st.markdown("""
- **NPV Rule:** Accept if NPV > 0; reject if NPV < 0
- **IRR Rule:** Accept if IRR > WACC
- **PI:** Accept if PI > 1 (PI = NPV/Investment + 1)
- **Payback Period:** Shorter = better (but ignores time value)
- **MIRR:** Reinvestment rate = WACC (more realistic than IRR)
- **Mutually exclusive:** Pick highest NPV
- **Capital rationing:** Rank by PI
""")

# =========================================================
# CHAPTER 3 — RISK, RETURN & CAPM
# =========================================================

elif chapter == "Chapter 3 — Risk, Return & CAPM":
    st.header("Chapter 3 — Risk, Return & CAPM")

    st.info("""
**Situation:** Bharatverse is planning to raise equity. Investors want to know
the company's cost of equity. You need to estimate it using CAPM
and also analyse the risk-return profile.
""")

    col1, col2, col3 = st.columns(3)
    with col1:
        rf_ch3 = st.number_input("Risk-free Rate Rf (%)", value=c["rf"])
    with col2:
        beta_ch3 = st.number_input("Beta (β)", value=c["beta"], step=0.05)
    with col3:
        erp_ch3 = st.number_input("Equity Risk Premium (%)", value=c["erp"])

    ke_ch3 = rf_ch3 + beta_ch3 * erp_ch3

    st.metric("Cost of Equity Ke (CAPM)", pct(ke_ch3))
    st.latex(f"K_e = {rf_ch3}\\% + {beta_ch3} \\times {erp_ch3}\\% = {round(ke_ch3,2)}\\%")

    # SML
    beta_range = np.arange(0, 2.5, 0.1)
    ke_range = rf_ch3 + beta_range * erp_ch3

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=beta_range, y=ke_range, mode='lines',
                             name='SML', line=dict(color='#174EA6', width=2)))
    fig.add_trace(go.Scatter(x=[beta_ch3], y=[ke_ch3], mode='markers',
                             name=f'Bharatverse (β={beta_ch3})',
                             marker=dict(size=12, color='red')))
    fig.add_trace(go.Scatter(x=[1.0], y=[rf_ch3+erp_ch3], mode='markers+text',
                             text=["Market"], textposition='top center',
                             marker=dict(size=10, color='green')))
    fig.update_layout(title="Security Market Line (SML)",
                      xaxis_title="Beta (β)", yaxis_title="Required Return (%)")
    st.plotly_chart(fig, use_container_width=True)

    # Actual return check
    actual_return = (pat/c["equity"]*100)
    alpha = actual_return - ke_ch3

    col1, col2, col3 = st.columns(3)
    col1.metric("Required Return (Ke)", pct(ke_ch3))
    col2.metric("Actual ROE", pct(actual_return))
    col3.metric("Jensen's Alpha (ROE - Ke)", pct(alpha))

    if alpha > 0:
        st.success(f"✅ Alpha = {round(alpha,2)}% — Company generates returns ABOVE required. Value-creating!")
    else:
        st.warning(f"⚠️ Alpha = {round(alpha,2)}% — Returns below required. Need to improve profitability.")

    q_capm = st.radio("A stock has Beta=0.8. What does this mean?",
                       ["Less volatile than market; defensive stock",
                        "More volatile than market; aggressive stock",
                        "No relationship with market",
                        "Risk-free stock"])

    if st.button("Submit Chapter 3", key="ch3_submit"):
        correct_q = q_capm == "Less volatile than market; defensive stock"
        score_ch3 = 70 + (30 if correct_q else 0)
        c["scores"]["Chapter 3"] = min(score_ch3, 100)
        c["total_score"] = sum(c["scores"].values())
        c["beta"] = beta_ch3
        c["rf"] = rf_ch3
        c["erp"] = erp_ch3
        c["chapter"] = max(c["chapter"], 4)
        st.success(f"✅ Chapter 3 Score: {min(score_ch3,100)}/100")
        st.balloons()

# =========================================================
# CHAPTER 4 — WACC
# =========================================================

elif chapter == "Chapter 4 — Cost of Capital & WACC":
    st.header("Chapter 4 — Cost of Capital & WACC")

    st.info("""
**Situation:** The board wants a full picture of Bharatverse's cost of capital.
You need to compute the WACC and determine if proposed projects clear the hurdle rate.
""")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Capital Structure**")
        equity_val_ch4 = st.number_input("Equity Value (₹ Cr)", value=float(c["shares"]*c["cmp"]))
        debt_ch4 = st.number_input("Debt (₹ Cr)", value=float(c["debt"]))
        tax_ch4 = st.number_input("Tax Rate (%)", value=float(c["tax_rate"]))
    with col2:
        st.markdown("**Component Costs**")
        ke_ch4 = c["rf"] + c["beta"] * c["erp"]
        st.metric("Ke (CAPM)", pct(ke_ch4))
        kd_pretax = st.number_input("Pre-tax Kd (%)", value=float(c["interest"]/c["debt"]*100 if c["debt"]>0 else 9.0))
        kd_at = kd_pretax * (1 - tax_ch4/100)
        st.metric("After-tax Kd", pct(kd_at))

    total_ch4 = equity_val_ch4 + debt_ch4
    we = equity_val_ch4/total_ch4; wd = debt_ch4/total_ch4
    wacc_ch4 = we*ke_ch4 + wd*kd_at

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Equity Weight", pct(we*100))
    col2.metric("Debt Weight", pct(wd*100))
    col3.metric("WACC", pct(wacc_ch4))
    col4.metric("Ke > Kd?", "✅ Yes" if ke_ch4 > kd_at else "❌ No")

    st.subheader("Project Hurdle Rate Check")
    proj_irr = st.number_input("Proposed Project IRR (%)", value=18.0)
    if proj_irr > wacc_ch4:
        st.success(f"✅ IRR ({pct(proj_irr)}) > WACC ({pct(wacc_ch4)}) — Project ADDS value!")
    else:
        st.error(f"❌ IRR ({pct(proj_irr)}) < WACC ({pct(wacc_ch4)}) — Project DESTROYS value!")

    q_wacc = st.radio("Why is after-tax Kd used in WACC?",
                       ["Interest is tax-deductible, reducing effective borrowing cost",
                        "Dividends are tax-deductible for the company",
                        "Debt is always cheaper than equity",
                        "To make WACC higher"])

    if st.button("Submit Chapter 4", key="ch4_submit"):
        correct_q = q_wacc == "Interest is tax-deductible, reducing effective borrowing cost"
        score_ch4 = 70 + (30 if correct_q else 0)
        c["scores"]["Chapter 4"] = min(score_ch4, 100)
        c["total_score"] = sum(c["scores"].values())
        c["chapter"] = max(c["chapter"], 5)
        st.success(f"✅ Chapter 4 Score: {min(score_ch4,100)}/100")
        st.balloons()

# =========================================================
# CHAPTER 5 — CAPITAL STRUCTURE
# =========================================================

elif chapter == "Chapter 5 — Capital Structure":
    st.header("Chapter 5 — Capital Structure Decision")

    st.info(f"""
**Situation:** Bharatverse's current D/E ratio is {round(de_ratio,2)}x.
The company needs ₹50 Cr for expansion. Should you issue debt or equity?
Analyse different scenarios using MM theorem and Trade-off Theory.
""")

    col1, col2 = st.columns(2)
    with col1:
        new_debt_cs = st.number_input("New Debt to raise (₹ Cr)", value=25.0, min_value=0.0, max_value=50.0)
        new_equity_cs = 50.0 - new_debt_cs
        tax_cs = c["tax_rate"]
    with col2:
        vu_cs = st.number_input("Unlevered Firm Value VU (₹ Cr)", value=float(c["shares"]*c["cmp"]+c["debt"]))

    vl_cs = vu_cs + (tax_cs/100)*new_debt_cs
    tax_shield = (tax_cs/100)*new_debt_cs
    new_de = (c["debt"]+new_debt_cs)/(c["equity"]+new_equity_cs)

    # EPS analysis
    ebit_cs = ebit
    interest_new = c["interest"] + new_debt_cs*0.09
    shares_new_equity = new_equity_cs / c["cmp"] if new_equity_cs > 0 else 0
    shares_total_new = c["shares"] + shares_new_equity

    eps_debt_plan = max((ebit_cs - interest_new)*(1-tax_cs/100)/c["shares"],0)
    eps_equity_plan = max((ebit_cs - c["interest"])*(1-tax_cs/100)/shares_total_new,0)

    col1, col2, col3 = st.columns(3)
    col1.metric("New D/E Ratio", round(new_de,2))
    col2.metric("MM Tax Shield (tD)", cr(round(tax_shield,2)))
    col3.metric("VL (MM with taxes)", cr(round(vl_cs,2)))

    col1, col2 = st.columns(2)
    col1.metric("EPS — Debt Plan", f"₹{round(eps_debt_plan,4)}")
    col2.metric("EPS — Equity Plan", f"₹{round(eps_equity_plan,4)}")

    if eps_debt_plan > eps_equity_plan:
        st.info(f"📊 Debt plan has higher EPS at current EBIT level")
    else:
        st.info(f"📊 Equity plan has higher EPS at current EBIT level")

    recommendation = st.radio("Your recommendation to the board:",
                               [f"Raise ₹{new_debt_cs}Cr debt + ₹{new_equity_cs}Cr equity",
                                "Raise all ₹50Cr as debt",
                                "Raise all ₹50Cr as equity",
                                "Use internal accruals only"])

    q_cs = st.radio("According to Trade-off Theory, what determines optimal D/E?",
                     ["Balance of tax shield benefit and financial distress costs",
                      "100% debt always optimal",
                      "Capital structure is irrelevant",
                      "Use only equity to avoid bankruptcy"])

    if st.button("Submit Chapter 5", key="ch5_submit"):
        correct_q = q_cs == "Balance of tax shield benefit and financial distress costs"
        score_ch5 = 70 + (30 if correct_q else 0)
        c["scores"]["Chapter 5"] = min(score_ch5, 100)
        c["total_score"] = sum(c["scores"].values())
        c["debt"] += new_debt_cs
        c["equity"] += new_equity_cs
        c["total_assets"] += 50
        c["chapter"] = max(c["chapter"], 6)
        st.success(f"✅ Chapter 5 Score: {min(score_ch5,100)}/100")
        st.balloons()

# =========================================================
# CHAPTER 6 — RAISING EQUITY (IPO)
# =========================================================

elif chapter == "Chapter 6 — Raising Equity (IPO Decision)":
    st.header("Chapter 6 — The IPO Decision")

    st.info(f"""
**Situation:** Bharatverse's revenue is now ₹{round(revenue,1)} Cr.
Two PE investors want to exit via an IPO. The board has approved the IPO plan.
As CFO, you must structure the IPO, set the price band, and determine the EFN.
""")

    col1, col2 = st.columns(2)
    with col1:
        fresh_issue = st.number_input("Fresh Issue Amount (₹ Cr)", value=80.0)
        ofs_shares = st.number_input("OFS Amount (₹ Cr)", value=40.0)
        pe_ratio_ipo = st.number_input("P/E Band for pricing", value=25.0)
        flotation = st.number_input("Flotation Costs (%)", value=3.0)
    with col2:
        issue_price = eps * pe_ratio_ipo
        discount = st.number_input("IPO Discount to intrinsic (%)", value=10.0)
        final_price = issue_price * (1 - discount/100)

        st.metric("EPS", f"₹{round(eps,4)}")
        st.metric("Intrinsic Price (EPS×P/E)", f"₹{round(issue_price,2)}")
        st.metric("Final Issue Price", f"₹{round(final_price,2)}")

    new_shares_ipo = fresh_issue * 10000000 / (final_price if final_price > 0 else 1) / 10000000
    net_proceeds = fresh_issue * (1-flotation/100)
    total_shares_post = c["shares"] + new_shares_ipo
    dilution = new_shares_ipo/total_shares_post*100

    col1, col2, col3 = st.columns(3)
    col1.metric("New Shares Issued (Lakh)", round(new_shares_ipo*100,2))
    col2.metric("Net Proceeds to Company", cr(round(net_proceeds,2)))
    col3.metric("Dilution of Existing Holders", pct(dilution))

    # TERP for rights issue scenario
    st.subheader("📐 Post-IPO Rights Issue Calculator")
    st.markdown("If after IPO, company offers a rights issue (1:5) at 20% discount:")
    cmp_post = final_price
    rights_price = cmp_post * 0.80
    terp = (5*cmp_post + 1*rights_price)/6
    val_right = cmp_post - terp

    col1, col2 = st.columns(2)
    col1.metric("TERP", f"₹{round(terp,2)}")
    col2.metric("Value of Right", f"₹{round(val_right,2)}")

    q_ipo = st.radio("OFS proceeds go to:",
                      ["Selling shareholders (PE investors exiting)",
                       "The company's treasury",
                       "SEBI and NSE",
                       "Divided equally between company and sellers"])

    if st.button("Submit Chapter 6", key="ch6_submit"):
        correct_q = q_ipo == "Selling shareholders (PE investors exiting)"
        score_ch6 = 70 + (30 if correct_q else 0)
        c["scores"]["Chapter 6"] = min(score_ch6, 100)
        c["total_score"] = sum(c["scores"].values())
        c["shares"] = total_shares_post
        c["equity"] += net_proceeds
        c["cash"] += net_proceeds
        c["cmp"] = final_price
        c["stage"] = "listed"
        c["chapter"] = max(c["chapter"], 7)
        st.success(f"✅ Chapter 6 Score: {min(score_ch6,100)}/100 — Bharatverse is now LISTED! 🎉")
        st.balloons()

# =========================================================
# CHAPTER 7 — PAYOUT POLICY
# =========================================================

elif chapter == "Chapter 7 — Payout Policy":
    st.header("Chapter 7 — Payout Policy")

    st.info(f"""
**Situation:** Bharatverse (now listed) has generated PAT of ₹{round(pat,2)} Cr this year.
The board is debating: pay dividend, do a buyback, or retain everything.
You must recommend the optimal payout policy.
""")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Payout Options**")
        payout_option = st.radio("Payout Strategy:", [
            "Pay 30% as cash dividend",
            "Conduct ₹20Cr buyback",
            "Retain all earnings (zero payout)",
            "Pay 15% dividend + ₹10Cr buyback"
        ])
        dividend_tax = st.number_input("Investor Dividend Tax Rate (%)", value=30.0)
        buyback_tax = 23.3
    with col2:
        d0 = st.number_input("Last Year DPS (₹)", value=2.0)
        g_gordon = st.number_input("Expected Dividend Growth Rate (%)", value=8.0)
        soa = st.number_input("Speed of Adjustment (Lintner)", value=0.4)

    # Walter's model
    r_walter = pat/c["equity"]*100 if c["equity"] > 0 else 10
    ke_w = c["rf"] + c["beta"]*c["erp"]
    dps_current = pat/c["shares"]

    p_walter_d0 = (0 + (r_walter/ke_w)*(eps - 0)) / (ke_w/100) if ke_w > 0 else 0
    p_walter_max = (eps + 0) / (ke_w/100) if ke_w > 0 else 0

    col1, col2, col3 = st.columns(3)
    col1.metric("r (ROE)", pct(r_walter))
    col2.metric("Ke", pct(ke_w))
    col3.metric("r vs Ke", "r > Ke — RETAIN" if r_walter > ke_w else "r < Ke — PAY OUT")

    if r_walter > ke_w:
        st.success(f"✅ Walter's Model: r ({round(r_walter,2)}%) > Ke ({round(ke_w,2)}%) → Retain earnings (value-maximising)")
    else:
        st.warning(f"⚠️ Walter's Model: r ({round(r_walter,2)}%) < Ke ({round(ke_w,2)}%) → Pay out earnings")

    # Gordon's model price
    g_g = min(g_gordon/100, ke_w/100 - 0.01)
    if ke_w/100 > g_g:
        p_gordon = d0*(1+g_gordon/100) / (ke_w/100 - g_g)
        st.metric("Gordon Model Stock Price", f"₹{round(p_gordon,2)}")

    # Lintner
    target_dps = eps * 0.30
    delta_d = soa * (target_dps - d0)
    next_dps = d0 + delta_d
    st.metric(f"Lintner's Recommended DPS (SOA={soa})", f"₹{round(next_dps,4)}")

    q_pay = st.radio("Which theory says 'birds in hand' prefer dividends?",
                      ["Gordon's Model (Bird-in-hand argument)",
                       "MM Irrelevance Theorem",
                       "Walter's Model",
                       "Pecking Order Theory"])

    if st.button("Submit Chapter 7", key="ch7_submit"):
        correct_q = q_pay == "Gordon's Model (Bird-in-hand argument)"
        # Scoring based on payout choice vs Walter's recommendation
        if r_walter > ke_w:
            correct_choice = "Retain all earnings (zero payout)"
        else:
            correct_choice = "Pay 30% as cash dividend"
        score_ch7 = (60 if payout_option == correct_choice else 40) + (30 if correct_q else 0) + 10
        c["scores"]["Chapter 7"] = min(score_ch7, 100)
        c["total_score"] = sum(c["scores"].values())
        c["chapter"] = max(c["chapter"], 8)
        st.success(f"✅ Chapter 7 Score: {min(score_ch7,100)}/100")
        st.balloons()

# =========================================================
# CHAPTER 8 — DEBT FINANCING
# =========================================================

elif chapter == "Chapter 8 — Debt Financing":
    st.header("Chapter 8 — Debt Financing Decision")

    st.info(f"""
**Situation:** Bharatverse needs ₹100 Cr for a new data centre.
You have three debt options. Evaluate the bonds, find the cheapest after-tax cost.
""")

    st.subheader("📊 Bond Analysis — Three Options")

    options = {
        "Option A — NCD (5yr, 9.5% coupon)": {
            "face": 1000, "coupon_rate": 9.5, "price": 980, "years": 5
        },
        "Option B — Bank Term Loan (10yr, MCLR+2%)": {
            "face": 1000, "coupon_rate": 10.5, "price": 1000, "years": 10
        },
        "Option C — ECB (USD, SOFR+200bps, Hedged)": {
            "face": 1000, "coupon_rate": 10.3, "price": 1000, "years": 7
        }
    }

    tax_df = st.number_input("Corporate Tax Rate (%)", value=float(c["tax_rate"]))
    results_df = []

    for opt_name, opt in options.items():
        coupon = opt["face"] * opt["coupon_rate"]/100
        ytm_approx = (coupon + (opt["face"]-opt["price"])/opt["years"]) / ((opt["face"]+opt["price"])/2) * 100
        kd_at_opt = ytm_approx * (1-tax_df/100)
        results_df.append({
            "Option": opt_name,
            "Coupon Rate": pct(opt["coupon_rate"]),
            "Issue Price": opt["price"],
            "Tenure": f"{opt['years']}yr",
            "YTM (pre-tax)": pct(round(ytm_approx,4)),
            "After-tax Kd": pct(round(kd_at_opt,4))
        })

    df_debt = pd.DataFrame(results_df)
    st.dataframe(df_debt, use_container_width=True)

    cheapest = min(results_df, key=lambda x: float(x["After-tax Kd"].replace("%","")))
    st.success(f"Cheapest after-tax option: **{cheapest['Option']}** ({cheapest['After-tax Kd']})")

    debt_choice = st.radio("Which option do you choose?", list(options.keys()))

    st.subheader("Duration & Interest Rate Risk")
    face_dur = 1000.0
    coupon_dur = face_dur * 9.5/100
    r_dur = 0.10
    n_dur = 5
    price_dur = sum(coupon_dur/(1+r_dur)**t for t in range(1,n_dur+1)) + face_dur/(1+r_dur)**n_dur
    mac_dur = sum(t*(coupon_dur/(1+r_dur)**t)/price_dur for t in range(1,n_dur+1)) + n_dur*(face_dur/(1+r_dur)**n_dur)/price_dur
    mod_dur = mac_dur/(1+r_dur)

    col1, col2 = st.columns(2)
    col1.metric("Bond Price (NCD Option)", f"₹{round(price_dur,2)}")
    col2.metric("Modified Duration", round(mod_dur,4))
    st.info(f"If interest rates rise 1%, NCD price falls by ~{round(mod_dur,2)}%")

    q_debt = st.radio("When a bond is issued at a DISCOUNT, which is true?",
                       ["YTM > Coupon Rate",
                        "YTM < Coupon Rate",
                        "YTM = Coupon Rate",
                        "Bond price = Face value"])

    if st.button("Submit Chapter 8", key="ch8_submit"):
        correct_q = q_debt == "YTM > Coupon Rate"
        correct_choice_debt = debt_choice == cheapest["Option"]
        score_ch8 = (60 if correct_choice_debt else 40) + (30 if correct_q else 0) + 10
        c["scores"]["Chapter 8"] = min(score_ch8, 100)
        c["total_score"] = sum(c["scores"].values())
        c["debt"] += 100
        c["total_assets"] += 100
        c["chapter"] = max(c["chapter"], 9)
        st.success(f"✅ Chapter 8 Score: {min(score_ch8,100)}/100")
        st.balloons()

# =========================================================
# CHAPTER 9 — WORKING CAPITAL
# =========================================================

elif chapter == "Chapter 9 — Working Capital":
    st.header("Chapter 9 — Working Capital Management")

    st.info(f"""
**Situation:** Bharatverse's rapid growth has strained working capital.
CCC is high, and the bank is asking you to justify the ₹40Cr Cash Credit limit.
Analyse WC and apply for MPBF.
""")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Current WC Position:**")
        inventory_wc = st.number_input("Inventory (₹ Cr)", value=float(c["inventory"]))
        debtors_wc = st.number_input("Trade Receivables (₹ Cr)", value=float(c["debtors"]))
        cash_wc = st.number_input("Cash (₹ Cr)", value=float(c["cash"]))
        creditors_wc = st.number_input("Trade Payables (₹ Cr)", value=float(c["creditors"]))
        st_loans_wc = st.number_input("Short-term Loans (₹ Cr)", value=10.0)
    with col2:
        st.markdown("**MPBF Calculation:**")
        ca_mpbf = inventory_wc + debtors_wc + cash_wc + 5  # other CA
        cl_excl = creditors_wc + 5  # other CL excl bank

        mpbf = 0.75 * ca_mpbf - cl_excl
        existing_bank = st_loans_wc

        st.metric("Total Current Assets", cr(round(ca_mpbf,2)))
        st.metric("CL (excl. bank borrowings)", cr(round(cl_excl,2)))
        st.metric("MPBF (Method II)", cr(round(mpbf,2)))

        if existing_bank <= mpbf:
            st.success(f"✅ Bank loans ₹{existing_bank}Cr ≤ MPBF ₹{round(mpbf,2)}Cr")
        else:
            st.error(f"❌ Bank loans exceed MPBF!")

    # CCC
    ccc_wc = debtors_wc/(revenue/365) + inventory_wc/(revenue*c["cogs_pct"]/100/365) - creditors_wc/(revenue*c["cogs_pct"]/100*0.6/365)

    col1, col2, col3 = st.columns(3)
    col1.metric("Cash Conversion Cycle", f"{round(ccc_wc,1)} days")
    col2.metric("Current Ratio", round((ca_mpbf)/(cl_excl+st_loans_wc),2))
    col3.metric("Quick Ratio", round((ca_mpbf-inventory_wc)/(cl_excl+st_loans_wc),2))

    # EOQ
    st.subheader("📦 Optimal Inventory Policy (EOQ)")
    A_wc = revenue * c["cogs_pct"]/100
    O_wc = 500.0/100
    C_wc = revenue * 0.02
    if C_wc > 0:
        eoq = np.sqrt(2*A_wc*0.5/0.02)
        st.info(f"EOQ = √(2×{round(A_wc,0)}×₹0.5L) / ₹0.02L = {round(eoq,0):.0f} units equivalent")

    q_wc = st.radio("What does a NEGATIVE Cash Conversion Cycle indicate?",
                     ["Company collects from customers before paying suppliers — excellent WC management",
                      "Company is insolvent",
                      "High inventory levels",
                      "High receivables outstanding"])

    if st.button("Submit Chapter 9", key="ch9_submit"):
        correct_q = q_wc == "Company collects from customers before paying suppliers — excellent WC management"
        score_ch9 = 70 + (30 if correct_q else 0)
        c["scores"]["Chapter 9"] = min(score_ch9, 100)
        c["total_score"] = sum(c["scores"].values())
        c["inventory"] = inventory_wc
        c["debtors"] = debtors_wc
        c["creditors"] = creditors_wc
        c["chapter"] = max(c["chapter"], 10)
        st.success(f"✅ Chapter 9 Score: {min(score_ch9,100)}/100")
        st.balloons()

# =========================================================
# CHAPTER 10 — FORECASTING & STRATEGY
# =========================================================

elif chapter == "Chapter 10 — Forecasting & Strategy":
    st.header("Chapter 10 — Financial Forecasting & Growth Strategy")

    st.info(f"""
**Situation:** Year-end board meeting. You need to present FY{c['year']+1} forecasts,
compute the Sustainable Growth Rate, calculate EFN, and present a 3-scenario outlook.
""")

    col1, col2 = st.columns(2)
    with col1:
        rev_growth_ch10 = st.number_input("Projected Revenue Growth (%)", value=25.0)
        npm_ch10 = st.number_input("Net Profit Margin (%)", value=round(pat/revenue*100,2))
        payout_ch10 = st.number_input("Dividend Payout Ratio (%)", value=20.0)
        spont_assets_ch10 = st.number_input("Spontaneous Assets (% of Sales)", value=70.0)
        spont_liab_ch10 = st.number_input("Spontaneous Liabilities (% of Sales)", value=20.0)
    with col2:
        s0_ch10 = revenue
        s1_ch10 = s0_ch10 * (1 + rev_growth_ch10/100)
        ds_ch10 = s1_ch10 - s0_ch10
        re_ch10 = npm_ch10/100 * s1_ch10 * (1 - payout_ch10/100)
        efn_ch10 = spont_assets_ch10/100*ds_ch10 - spont_liab_ch10/100*ds_ch10 - re_ch10

        roe_ch10 = pat/c["equity"]*100 if c["equity"]>0 else 10
        b_ch10 = 1 - payout_ch10/100
        sgr_ch10 = (roe_ch10/100*b_ch10)/(1-roe_ch10/100*b_ch10)*100 if (1-roe_ch10/100*b_ch10)>0 else 999

        col1_m, col2_m, col3_m = st.columns(3)
        col1_m.metric("Projected Revenue", cr(round(s1_ch10,2)))
        col2_m.metric("EFN", cr(round(efn_ch10,2)))
        col3_m.metric("Sustainable Growth Rate", pct(sgr_ch10))

    if rev_growth_ch10 > sgr_ch10:
        st.warning(f"⚠️ Target growth ({rev_growth_ch10}%) > SGR ({round(sgr_ch10,2)}%) — External financing needed!")
    else:
        st.success(f"✅ Target growth ({rev_growth_ch10}%) ≤ SGR — Self-financing growth possible")

    # Three scenarios
    st.subheader("📊 Three-Scenario Board Presentation")

    scenarios = {
        "Bull Case (35% growth, 16% margin)": (s0_ch10*1.35, 16, 0.25),
        "Base Case (25% growth, 13% margin)": (s1_ch10, 13, 0.50),
        "Bear Case (10% growth, 8% margin)": (s0_ch10*1.10, 8, 0.25),
    }

    sc_results = []
    for name, (rev_s, margin_s, prob_s) in scenarios.items():
        ebit_s = rev_s * margin_s/100
        sc_results.append({"Scenario": name, "Prob": pct(prob_s*100),
                            "Revenue (₹ Cr)": round(rev_s,1),
                            "EBIT (₹ Cr)": round(ebit_s,1)})

    df_sc = pd.DataFrame(sc_results)
    st.table(df_sc)

    exp_ebit = sum(r["EBIT (₹ Cr)"]*float(r["Prob"].replace("%",""))/100 for r in sc_results)
    st.metric("Probability-Weighted Expected EBIT", cr(round(exp_ebit,2)))

    # BEP check
    st.subheader("Break-even Analysis")
    fc_total = revenue * c["opex_pct"]/100 + revenue*c["dep_pct"]/100 + c["interest"]
    vc_pct = c["cogs_pct"]
    contribution_pct = 1 - vc_pct/100
    bep_sales = fc_total / contribution_pct if contribution_pct > 0 else 0
    mos_pct = (revenue - bep_sales)/revenue*100 if revenue > bep_sales else 0

    col1, col2, col3 = st.columns(3)
    col1.metric("BEP Sales", cr(round(bep_sales,2)))
    col2.metric("Margin of Safety", pct(mos_pct))
    col3.metric("DOL", round(ebitda/ebit if ebit>0 else 0, 2))

    q_fc = st.radio("EFN is NEGATIVE. What does this mean for the firm?",
                     ["Firm has surplus funds — can repay debt or invest further",
                      "Firm needs emergency capital immediately",
                      "Firm is running at a loss",
                      "Firm cannot grow"])

    if st.button("Submit Chapter 10", key="ch10_submit"):
        correct_q = q_fc == "Firm has surplus funds — can repay debt or invest further"
        score_ch10 = 70 + (30 if correct_q else 0)
        c["scores"]["Chapter 10"] = min(score_ch10, 100)
        c["total_score"] = sum(c["scores"].values())
        c["revenue"] = s1_ch10
        c["year"] += 1
        c["chapter"] = max(c["chapter"], 11)
        st.success(f"✅ Chapter 10 Score: {min(score_ch10,100)}/100")
        st.balloons()
        st.info("🏆 Navigate to **CFO Report Card** for your final assessment!")

# =========================================================
# CFO REPORT CARD
# =========================================================

elif chapter == "🏆 CFO Report Card":
    st.header("🏆 CFO Report Card — Final Assessment")

    total = c["total_score"]
    max_score = 1000

    # Grade
    if total >= 900:
        grade = "S — Supreme CFO"
        color = "🟡 Gold"
        emoji = "🏆"
        verdict = "Outstanding! You are a world-class financial strategist."
    elif total >= 800:
        grade = "A — Exceptional CFO"
        color = "🔵 Platinum"
        emoji = "🥇"
        verdict = "Excellent decision-making across all areas."
    elif total >= 700:
        grade = "B — Strong CFO"
        color = "⚪ Silver"
        emoji = "🥈"
        verdict = "Strong fundamentals with room for strategic improvement."
    elif total >= 600:
        grade = "C — Competent CFO"
        color = "🟤 Bronze"
        emoji = "🥉"
        verdict = "Solid base knowledge, but revisit key chapters."
    else:
        grade = "D — CFO in Training"
        color = "⚫ Learning"
        emoji = "📚"
        verdict = "Review all modules and retake the simulation."

    col1, col2 = st.columns([1,2])
    with col1:
        st.markdown(f"""
<div style="background: linear-gradient(135deg,#0D1B3E,#174EA6); padding:30px;
            border-radius:16px; text-align:center; color:white;">
    <h1>{emoji}</h1>
    <h2>{grade}</h2>
    <h1 style="color:#F5A623; font-size:60px;">{total}</h1>
    <p style="font-size:18px;">out of {max_score}</p>
    <p style="color:#B5CCFF;">{verdict}</p>
</div>
""", unsafe_allow_html=True)

    with col2:
        # Chapter scores bar
        if c["scores"]:
            chapters = list(c["scores"].keys())
            scores = list(c["scores"].values())

            fig = go.Figure(go.Bar(
                x=scores,
                y=chapters,
                orientation='h',
                marker_color=['#F5A623' if s >= 80 else '#174EA6' if s >= 60 else '#C03B3B' for s in scores],
                text=[f"{s}/100" for s in scores],
                textposition='outside'
            ))
            fig.update_layout(title="Chapter Scores", xaxis_range=[0,110],
                              height=400, margin=dict(l=180))
            st.plotly_chart(fig, use_container_width=True)

    st.divider()
    st.subheader("📊 Final Company Dashboard — Your Legacy")

    final_revenue = c["revenue"]
    final_pat = max(final_revenue*(1-c["cogs_pct"]/100-c["opex_pct"]/100-c["dep_pct"]/100)*
                    (1-c["tax_rate"]/100) - c["interest"]*(1-c["tax_rate"]/100), 0)
    final_eps = final_pat/c["shares"] if c["shares"]>0 else 0
    final_mktcap = c["cmp"]*c["shares"]
    final_de = c["debt"]/c["equity"] if c["equity"]>0 else 0
    final_wacc = (c["equity"]/(c["debt"]+c["equity"]))*(c["rf"]+c["beta"]*c["erp"]) + \
                  (c["debt"]/(c["debt"]+c["equity"]))*c["interest"]/c["debt"]*100*(1-c["tax_rate"]/100) \
                  if c["debt"]>0 else (c["rf"]+c["beta"]*c["erp"])

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Final Revenue", cr(round(final_revenue,1)))
    col2.metric("Final PAT", cr(round(final_pat,2)))
    col3.metric("Final EPS", f"₹{round(final_eps,2)}")
    col4.metric("Market Cap", cr(round(final_mktcap,1)))

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Final D/E Ratio", round(final_de,2))
    col2.metric("Final WACC", pct(final_wacc))
    col3.metric("Cash Balance", cr(round(c["cash"],2)))
    col4.metric("Total Assets", cr(round(c["total_assets"],1)))

    st.divider()
    st.subheader("📋 Your Decision Log")
    if c["decisions"]:
        for i, d in enumerate(c["decisions"], 1):
            st.markdown(f"{i}. {d}")
    else:
        st.info("No decisions recorded yet. Complete the chapters to fill this log.")

    st.divider()
    st.subheader("📚 Topic Summary — What You Covered")

    topics_summary = {
        "Chapter 1 — TVM & DCF Valuation": [
            "PV/FV, PVIFA, PVIF",
            "DCF: NPV = Σ[FCFt/(1+WACC)t]",
            "Terminal Value = FCFn(1+g)/(WACC-g)",
            "Intrinsic Value = Equity Value/Shares"
        ],
        "Chapter 2 — Capital Budgeting": [
            "NPV, IRR, PI, Payback",
            "Accept if NPV>0 or IRR>WACC",
            "Mutually exclusive: highest NPV",
            "Capital rationing: highest PI"
        ],
        "Chapter 3 — Risk & CAPM": [
            "Ke = Rf + β×ERP",
            "Security Market Line (SML)",
            "Jensen's Alpha = Actual − Required Return",
            "Beta measures systematic risk"
        ],
        "Chapter 4 — WACC": [
            "WACC = Ke×we + Kd(1-t)×wd",
            "After-tax Kd = Kd × (1-t)",
            "Use market value weights",
            "WACC = hurdle rate for projects"
        ],
        "Chapter 5 — Capital Structure": [
            "MM: VL = VU + tD (with taxes)",
            "Trade-off: optimal D/E balances tax shield vs distress",
            "SGR = (ROE×b)/(1-ROE×b)",
            "DFL = EBIT/(EBIT-Interest)"
        ],
        "Chapter 6 — Raising Equity": [
            "IPO: Fresh issue + OFS",
            "TERP = (n×CMP + m×IP)/(n+m)",
            "QIP: fastest for listed firms",
            "Ke(new) = D1/[P0(1-f)] + g"
        ],
        "Chapter 7 — Payout Policy": [
            "Walter: r>Ke → retain; r<Ke → pay out",
            "Gordon: P = E(1-b)/(Ke-br)",
            "Lintner: D(t) = D(t-1) + SOA×(D*-D(t-1))",
            "Buyback: EPS rises; tax-efficient for HNIs"
        ],
        "Chapter 8 — Debt Financing": [
            "Bond price = C×PVIFA + F×PVIF",
            "YTM = total return if held to maturity",
            "Duration: modified = price sensitivity to yield",
            "Kd(after-tax) = YTM × (1-t)"
        ],
        "Chapter 9 — Working Capital": [
            "CCC = DIO + DSO - DPO",
            "EOQ = √(2AO/C)",
            "MPBF = 0.75×CA - CL (Method II)",
            "Baumol: C* = √(2TF/i)"
        ],
        "Chapter 10 — Forecasting": [
            "EFN = (A*/S0)×ΔS - (L*/S0)×ΔS - p×S1×(1-d)",
            "SGR = (ROE×b)/(1-ROE×b)",
            "BEP = FC/Contribution",
            "Scenario: Bull/Base/Bear with probabilities"
        ]
    }

    cols = st.columns(2)
    for i, (chapter_name, formulas) in enumerate(topics_summary.items()):
        with cols[i % 2]:
            with st.expander(chapter_name):
                for f in formulas:
                    st.markdown(f"- {f}")

    st.divider()
    col1, col2, col3 = st.columns(3)
    with col2:
        if st.button("🔄 Play Again — Reset Company", use_container_width=True):
            st.session_state.company = init_company()
            st.rerun()

    st.success(f"""
🎓 **Congratulations, CFO!**

You have completed the **Bharatverse Corporate Finance Journey**.

Over 10 chapters, you applied:
- Time Value of Money & Valuation
- Capital Budgeting (NPV, IRR, PI)
- Risk-Return Analysis & CAPM
- WACC as Hurdle Rate
- Capital Structure (MM + Trade-off)
- Equity Raising (IPO, Rights, QIP)
- Payout Policy (Walter, Gordon, Lintner)
- Debt Financing (Bond Valuation, Duration)
- Working Capital Management (CCC, EOQ, MPBF)
- Financial Forecasting (EFN, SGR, BEP, Scenarios)

**Your Total Score: {total}/1000 — {grade}**
""")
