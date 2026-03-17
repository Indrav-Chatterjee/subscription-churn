import pandas as pd
import numpy as np

print("Starting ETL pipeline...")

# -------------------------
# LOAD DATA
# -------------------------

users = pd.read_csv("data_raw/users.csv")
plans = pd.read_csv("data_raw/plans.csv")
subs = pd.read_csv("data_raw/subscriptions.csv")
payments = pd.read_csv("data_raw/payments.csv")
usage = pd.read_csv("data_raw/usage_daily.csv")
campaign = pd.read_csv("data_raw/campaign_touchpoints.csv")

# -------------------------
# BASIC CLEANING
# -------------------------

users = users.drop_duplicates()
subs = subs.drop_duplicates()
payments = payments.drop_duplicates()
usage = usage.drop_duplicates()

# normalize text columns
if "payment_status" in payments.columns:
    payments["payment_status"] = payments["payment_status"].str.lower()

if "plan_name" in plans.columns:
    plans["plan_name"] = plans["plan_name"].str.lower()

# convert dates
if "signup_date" in users.columns:
    users["signup_date"] = pd.to_datetime(users["signup_date"])

if "date" in usage.columns:
    usage["date"] = pd.to_datetime(usage["date"])

if "payment_date" in payments.columns:
    payments["payment_date"] = pd.to_datetime(payments["payment_date"])

if "start_date" in subs.columns:
    subs["start_date"] = pd.to_datetime(subs["start_date"])

if "end_date" in subs.columns:
    subs["end_date"] = pd.to_datetime(subs["end_date"])

today = pd.Timestamp.today()

# -------------------------
# TENURE
# -------------------------

users["tenure_days"] = (today - users["signup_date"]).dt.days

# -------------------------
# LAST ACTIVE DATE
# -------------------------

last_active = usage.groupby("user_id")["date"].max().reset_index()
last_active.rename(columns={"date": "last_active_date"}, inplace=True)

users = users.merge(last_active, on="user_id", how="left")

# -------------------------
# LIFETIME PAID MONTHS
# -------------------------

if "payment_status" in payments.columns:
    paid = payments[payments["payment_status"] == "success"]
else:
    paid = payments

lifetime_paid = paid.groupby("user_id").size().reset_index(name="lifetime_paid_months")

users = users.merge(lifetime_paid, on="user_id", how="left")
users["lifetime_paid_months"] = users["lifetime_paid_months"].fillna(0)

# -------------------------
# ENGAGEMENT BAND
# -------------------------

usage_sum = usage.groupby("user_id")["minutes_used"].sum().reset_index()

def engagement(x):
    if x < 200:
        return "low"
    elif x < 800:
        return "medium"
    else:
        return "high"

usage_sum["engagement_band"] = usage_sum["minutes_used"].apply(engagement)

users = users.merge(usage_sum[["user_id", "engagement_band"]], on="user_id", how="left")

# -------------------------
# SAVE dim_users_enriched
# -------------------------

dim_users = users.copy()

dim_users.to_csv("data/dim_users_enriched.csv", index=False)

print("dim_users_enriched created")

# =====================================================
# FACT USER WEEKLY
# =====================================================

usage["week_start"] = usage["date"].dt.to_period("W").apply(lambda r: r.start_time)

weekly_usage = usage.groupby(["user_id", "week_start"]).agg(
    active_days_week=("date", "nunique"),
    total_minutes_week=("minutes_used", "sum"),
    sessions_week=("sessions_count", "sum"),
    feature_usage_count_week=("feature_events", "sum")
).reset_index()

# -------------------------
# PAYMENT SIGNALS
# -------------------------

if "payment_date" in payments.columns:

    payments["week_start"] = payments["payment_date"].dt.to_period("W").apply(lambda r: r.start_time)

    payment_week = payments.groupby(["user_id", "week_start"]).agg(
        payment_attempts_week=("payment_id", "count"),
        payment_failures_week=("payment_status", lambda x: (x != "success").sum())
    ).reset_index()

    weekly_usage = weekly_usage.merge(payment_week, on=["user_id", "week_start"], how="left")

weekly_usage = weekly_usage.fillna(0)

# -------------------------
# RENEWAL DUE FLAG
# -------------------------

if "end_date" in subs.columns:

    expiry = subs[["user_id", "end_date"]]

    weekly_usage = weekly_usage.merge(expiry, on="user_id", how="left")

    weekly_usage["days_to_expiry"] = (
        weekly_usage["end_date"] - weekly_usage["week_start"]
    ).dt.days

    weekly_usage["renewal_due_flag"] = (weekly_usage["days_to_expiry"] <= 7).astype(int)

else:

    weekly_usage["renewal_due_flag"] = 0

weekly_usage.to_csv("data/fact_user_weekly.csv", index=False)

print("fact_user_weekly created")

# =====================================================
# MODEL CHURN DATASET
# =====================================================

# Aggregate last 4 weeks behaviour

recent_weeks = weekly_usage.sort_values("week_start").groupby("user_id").tail(4)

model = recent_weeks.groupby("user_id").agg(
    avg_minutes_last4weeks=("total_minutes_week", "mean"),
    avg_active_days_last4weeks=("active_days_week", "mean"),
    payment_failures=("payment_failures_week", "sum")
).reset_index()

# -------------------------
# USAGE TREND
# -------------------------

trend = recent_weeks.groupby("user_id").apply(
    lambda x: x["total_minutes_week"].iloc[-1] - x["total_minutes_week"].mean()
)

trend = trend.reset_index(name="usage_trend")

model = model.merge(trend, on="user_id", how="left")

# -------------------------
# DAYS SINCE LAST ACTIVITY
# -------------------------

last_activity = usage.groupby("user_id")["date"].max().reset_index()

last_activity["days_since_last_activity"] = (
    today - last_activity["date"]
).dt.days

model = model.merge(
    last_activity[["user_id", "days_since_last_activity"]],
    on="user_id",
    how="left"
)

# -------------------------
# PLAN TYPE + PRICE BAND
# -------------------------

if "plan_id" in subs.columns:

    model = model.merge(subs[["user_id", "plan_id"]], on="user_id", how="left")

    model = model.merge(plans, on="plan_id", how="left")

    model.rename(columns={"plan_name": "plan_type"}, inplace=True)

    if "price" in plans.columns:

        def price_band(x):
            if x < 10:
                return "low"
            elif x < 20:
                return "medium"
            else:
                return "high"

        model["price_band"] = model["price"].apply(price_band)

# -------------------------
# AS OF DATE
# -------------------------

model["as_of_date"] = today

# -------------------------
# CHURN LABEL
# -------------------------

if "status" in subs.columns:

    churned = subs[subs["status"] == "cancelled"]["user_id"].unique()

    model["will_churn_14d"] = model["user_id"].isin(churned).astype(int)

else:

    model["will_churn_14d"] = (
        model["days_since_last_activity"] > 30
    ).astype(int)

model.to_csv("data/model_churn_dataset.csv", index=False)

print("model_churn_dataset created")

print("ETL pipeline completed successfully.")