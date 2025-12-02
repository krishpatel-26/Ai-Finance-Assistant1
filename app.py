# app.py
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import os

# --- helpers ---
def ensure_files():
    if not os.path.exists("analytics.csv"):
        pd.DataFrame(columns=["timestamp","session_id","activated"]).to_csv("analytics.csv", index=False)
    if "expenses.csv" not in os.listdir():
        pd.DataFrame(columns=["timestamp","category","amount","notes"]).to_csv("expenses.csv", index=False)

def log_activation(session_id, activated: bool):
    df = pd.read_csv("analytics.csv")
    df = pd.concat([df, pd.DataFrame([{
        "timestamp": datetime.utcnow().isoformat(),
        "session_id": session_id,
        "activated": bool(activated)
    }])], ignore_index=True)
    df.to_csv("analytics.csv", index=False)

def save_expenses_df(df):
    df.to_csv("expenses.csv", index=False)

# --- session bootstrap ---
ensure_files()
if "session_id" not in st.session_state:
    st.session_state.session_id = f"ses-{int(datetime.utcnow().timestamp())}"
if "income" not in st.session_state:
    st.session_state.income = 0.0
if "expenses" not in st.session_state:
    st.session_state.expenses = pd.DataFrame(columns=["timestamp","category","amount","notes"])

# --- UI ---
st.title("AI Personal Finance Assistant — MVP (Demo)")
st.markdown("Quickly enter monthly income and expenses. Charts update live.")

col1, col2 = st.columns([1,1])
with col1:
    income = st.number_input("Monthly income (₹)", min_value=0.0, value=float(st.session_state.income))
    if income != st.session_state.income:
        st.session_state.income = income

with col2:
    st.write("Quick actions")
    if st.button("Load saved expenses"):
        try:
            st.session_state.expenses = pd.read_csv("expenses.csv")
            st.success("Loaded expenses.csv")
        except Exception:
            st.error("No saved expenses.csv found")

# Add expense form
with st.form("add_expense", clear_on_submit=True):
    category = st.selectbox("Category", ["Rent","Groceries","Transport","Bills","Entertainment","Other"])
    amount = st.number_input("Amount (₹)", min_value=0.0, value=0.0, step=1.0)
    notes = st.text_input("Notes (optional)")
    submit = st.form_submit_button("Add expense")
    if submit:
        new = {
            "timestamp": datetime.utcnow().isoformat(),
            "category": category,
            "amount": float(amount),
            "notes": notes
        }
        st.session_state.expenses = pd.concat([st.session_state.expenses, pd.DataFrame([new])], ignore_index=True)
        save_expenses_df(st.session_state.expenses)
        st.success("Expense added")

st.header("Summary")
total_expenses = st.session_state.expenses["amount"].sum() if not st.session_state.expenses.empty else 0.0
remaining = st.session_state.income - total_expenses
st.metric("Income (₹)", f"{st.session_state.income:,.2f}")
st.metric("Total expenses (₹)", f"{total_expenses:,.2f}")
st.metric("Remaining (₹)", f"{remaining:,.2f}")

# 50/30/20 suggestion
st.subheader("Suggested 50/30/20 split")
if st.session_state.income > 0:
    essentials = st.session_state.income * 0.50
    wants = st.session_state.income * 0.30
    savings = st.session_state.income * 0.20
    st.write(f"Essentials (50%): ₹{essentials:,.2f}  •  Wants (30%): ₹{wants:,.2f}  •  Savings (20%): ₹{savings:,.2f}")
else:
    st.info("Enter your monthly income above to see suggested split.")

# Charts
st.subheader("Spending by category")
if not st.session_state.expenses.empty:
    chart_df = st.session_state.expenses.groupby("category")["amount"].sum().sort_values(ascending=False)
    fig, ax = plt.subplots()
    chart_df.plot(kind="pie", autopct="%1.1f%%", startangle=140, ylabel="")
    ax.set_title("Spend distribution")
    st.pyplot(fig)

    fig2, ax2 = plt.subplots()
    chart_df.plot(kind="barh")
    ax2.set_xlabel("Amount (₹)")
    st.pyplot(fig2)
else:
    st.info("No expense items yet — add one above to see charts.")

# Warnings / tips
if total_expenses > st.session_state.income and st.session_state.income > 0:
    st.error("Your expenses exceed income — consider reducing non-essential spending.")
    st.write("- Tip: Re-check categories 'Wants' first (Entertainment, Dining)")
else:
    st.write("Tip: Add 5–10 recent expenses to get meaningful charts.")

# Activation logging: mark activated when user enters income and at least 1 expense
activated = (st.session_state.income > 0 and len(st.session_state.expenses) > 0)
if st.button("Log activation event"):
    log_activation(st.session_state.session_id, activated)
    st.success(f"Logged activation={activated}")

# Download CSVs
st.subheader("Export / Save")
csv = st.session_state.expenses.to_csv(index=False)
st.download_button("Download expenses CSV", csv, file_name="expenses.csv", mime="text/csv")
if st.button("Save analytics now"):
    log_activation(st.session_state.session_id, activated)
    st.success("Analytics saved to analytics.csv")

st.caption("This is a demo MVP. Next steps: auto-categorization, AI chat tips, persistence via DB.")
