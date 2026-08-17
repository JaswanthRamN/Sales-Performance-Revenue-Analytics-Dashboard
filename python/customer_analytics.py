"""
Customer Analytics — Churn, Retention, Repeat Rate, Conversion & Segmentation
==============================================================================
Sales Performance & Revenue Analytics Dashboard

This script performs customer lifecycle analysis using cleaned data:
  1. Customer Churn Analysis (90-day inactivity threshold)
  2. Monthly Cohort Retention
  3. Repeat Purchase Rate
  4. Registration-to-Purchase Conversion
  5. RFM Segmentation (Recency, Frequency, Monetary)

Outputs:
  - Console summary with key metrics
  - Processed CSVs for Power BI / dashboard consumption

Author: JaswanthRamN
Date: 2026-07-28
"""

import pandas as pd
import numpy as np
import os
import sys
import argparse
from datetime import datetime, timedelta

sys.stdout.reconfigure(encoding="utf-8")

# ==============================================================================
# CONFIGURATION
# ==============================================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
OUTPUT_DIR = os.path.join(BASE_DIR, "data", "processed", "analytics")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Analysis reference date is set from the latest order date unless overridden.
REFERENCE_DATE = None
CHURN_THRESHOLD_DAYS = 90


# ==============================================================================
# LOAD DATA
# ==============================================================================

def load_data():
    """Load cleaned datasets needed for customer analysis."""
    customers = pd.read_csv(
        os.path.join(PROCESSED_DIR, "customers_clean.csv"),
        parse_dates=["registration_date"]
    )
    orders = pd.read_csv(
        os.path.join(PROCESSED_DIR, "orders_clean.csv"),
        parse_dates=["order_date"]
    )
    order_items = pd.read_csv(
        os.path.join(PROCESSED_DIR, "order_items_clean.csv")
    )
    return customers, orders, order_items


def set_reference_date(orders, override=None):
    """Set the analysis snapshot date from an override or the latest order date."""
    global REFERENCE_DATE
    REFERENCE_DATE = pd.Timestamp(override) if override else orders["order_date"].max()
    if pd.isna(REFERENCE_DATE):
        raise ValueError("Cannot determine a reference date because no order dates were found.")
    return REFERENCE_DATE


# ==============================================================================
# 1. CUSTOMER CHURN ANALYSIS
# ==============================================================================

def analyze_churn(customers, orders):
    """
    Identify churned customers based on inactivity threshold.
    
    Business Meaning:
        Churn Rate measures the percentage of customers who stopped purchasing.
        A customer is considered 'churned' if their last order was more than
        90 days ago. High churn erodes revenue and forces higher spending on
        acquisition to maintain the customer base.
    
    Returns:
        DataFrame with churn classification per customer
    """
    print("\n" + "=" * 60)
    print("  1. CUSTOMER CHURN ANALYSIS")
    print("=" * 60)
    
    # Exclude cancelled orders from activity
    active_orders = orders[orders["order_status"] != "Cancelled"]
    
    # Calculate last order date per customer
    customer_activity = active_orders.groupby("customer_id").agg(
        last_order_date=("order_date", "max"),
        first_order_date=("order_date", "min"),
        order_count=("order_id", "nunique")
    ).reset_index()
    
    # Merge with customer master
    churn_df = customers[["customer_id", "customer_segment", "region", "is_active"]].merge(
        customer_activity, on="customer_id", how="left"
    )
    
    # Calculate days since last order
    churn_df["days_since_last_order"] = (
        REFERENCE_DATE - churn_df["last_order_date"]
    ).dt.days
    
    # Classify churn status
    churn_df["churn_status"] = np.where(
        churn_df["days_since_last_order"] > CHURN_THRESHOLD_DAYS,
        "Churned",
        np.where(churn_df["last_order_date"].isna(), "Never Purchased", "Active")
    )
    
    # Summary metrics
    total = len(churn_df)
    churned = (churn_df["churn_status"] == "Churned").sum()
    active = (churn_df["churn_status"] == "Active").sum()
    never = (churn_df["churn_status"] == "Never Purchased").sum()
    
    print(f"\n  Reference Date: {REFERENCE_DATE.date()}")
    print(f"  Churn Threshold: {CHURN_THRESHOLD_DAYS} days")
    print(f"\n  {'Metric':<30} {'Value':<15}")
    print(f"  {'-'*45}")
    print(f"  {'Total Customers':<30} {total:,}")
    print(f"  {'Active (ordered < 90d ago)':<30} {active:,}")
    print(f"  {'Churned (> 90d inactive)':<30} {churned:,}")
    print(f"  {'Never Purchased':<30} {never:,}")
    print(f"  {'Churn Rate':<30} {churned/total*100:.2f}%")
    print(f"  {'Active Rate':<30} {active/total*100:.2f}%")
    
    # By segment
    print(f"\n  Churn by Segment:")
    segment_churn = churn_df.groupby("customer_segment").apply(
        lambda x: pd.Series({
            "total": len(x),
            "churned": (x["churn_status"] == "Churned").sum(),
            "churn_rate": (x["churn_status"] == "Churned").sum() / len(x) * 100
        })
    ).round(2)
    for _, row in segment_churn.iterrows():
        print(f"    {row.name:<12} {row['churn_rate']:>6.2f}% "
              f"({int(row['churned']):,}/{int(row['total']):,})")
    
    return churn_df


# ==============================================================================
# 2. RETENTION RATE (Monthly Cohort)
# ==============================================================================

def analyze_retention(orders):
    """
    Calculate monthly cohort retention rates.
    
    Business Meaning:
        Retention Rate measures what percentage of customers from a given
        acquisition cohort return to make subsequent purchases. It's the
        inverse of churn and directly correlates to Customer Lifetime Value.
        A 5% increase in retention can increase profits by 25-95%.
    
    Returns:
        DataFrame with cohort retention matrix
    """
    print("\n" + "=" * 60)
    print("  2. RETENTION RATE (Monthly Cohorts)")
    print("=" * 60)
    
    # Filter valid orders
    valid_orders = orders[
        (orders["order_status"] != "Cancelled") &
        (orders["customer_id"].notna())
    ].copy()
    
    # Assign cohort (first purchase month)
    valid_orders["order_month"] = valid_orders["order_date"].dt.to_period("M")
    cohort_map = valid_orders.groupby("customer_id")["order_month"].min().reset_index()
    cohort_map.columns = ["customer_id", "cohort_month"]
    
    valid_orders = valid_orders.merge(cohort_map, on="customer_id")
    
    # Calculate periods since cohort
    valid_orders["periods_since_cohort"] = (
        valid_orders["order_month"].astype(int) - valid_orders["cohort_month"].astype(int)
    )
    
    # Build retention matrix
    cohort_data = valid_orders.groupby(
        ["cohort_month", "periods_since_cohort"]
    )["customer_id"].nunique().reset_index()
    cohort_data.columns = ["cohort_month", "period", "customers"]
    
    # Cohort sizes
    cohort_sizes = cohort_data[cohort_data["period"] == 0][
        ["cohort_month", "customers"]
    ].rename(columns={"customers": "cohort_size"})
    
    cohort_data = cohort_data.merge(cohort_sizes, on="cohort_month")
    cohort_data["retention_pct"] = (
        cohort_data["customers"] / cohort_data["cohort_size"] * 100
    ).round(2)
    
    # Pivot for display (first 12 periods)
    retention_pivot = cohort_data[cohort_data["period"] <= 12].pivot_table(
        index="cohort_month", columns="period", values="retention_pct"
    )
    
    # Summary stats
    avg_m1 = cohort_data[cohort_data["period"] == 1]["retention_pct"].mean()
    avg_m3 = cohort_data[cohort_data["period"] == 3]["retention_pct"].mean()
    avg_m6 = cohort_data[cohort_data["period"] == 6]["retention_pct"].mean()
    
    print(f"\n  Average Retention Rates:")
    print(f"    Month 1: {avg_m1:.1f}%")
    print(f"    Month 3: {avg_m3:.1f}%")
    print(f"    Month 6: {avg_m6:.1f}%")
    print(f"\n  Total Cohorts Analyzed: {len(cohort_sizes)}")
    print(f"  Avg Cohort Size: {cohort_sizes['cohort_size'].mean():.0f} customers")
    
    return cohort_data, retention_pivot


# ==============================================================================
# 3. REPEAT PURCHASE RATE
# ==============================================================================

def analyze_repeat_rate(orders, customers):
    """
    Calculate repeat purchase rate and frequency distribution.
    
    Business Meaning:
        Repeat Purchase Rate measures customer loyalty — the percentage of
        buyers who return for additional purchases. High repeat rates signal
        strong product-market fit and reduce dependency on costly new
        customer acquisition. Repeat customers typically spend 67% more
        than first-time buyers.
    
    Returns:
        Summary metrics dict and frequency distribution DataFrame
    """
    print("\n" + "=" * 60)
    print("  3. REPEAT PURCHASE RATE")
    print("=" * 60)
    
    # Orders per customer (excluding cancelled)
    valid_orders = orders[
        (orders["order_status"] != "Cancelled") &
        (orders["customer_id"].notna())
    ]
    
    customer_freq = valid_orders.groupby("customer_id")["order_id"].nunique().reset_index()
    customer_freq.columns = ["customer_id", "order_count"]
    customer_freq = customer_freq.merge(
        customers[["customer_id", "customer_segment"]], on="customer_id", how="left"
    )
    
    # Classification
    total_buyers = len(customer_freq)
    one_time = (customer_freq["order_count"] == 1).sum()
    repeat = (customer_freq["order_count"] >= 2).sum()
    loyal = (customer_freq["order_count"] >= 5).sum()
    frequent = (customer_freq["order_count"] >= 10).sum()
    
    print(f"\n  {'Metric':<35} {'Value':<15}")
    print(f"  {'-'*50}")
    print(f"  {'Total Buyers':<35} {total_buyers:,}")
    print(f"  {'One-Time Buyers (1 order)':<35} {one_time:,} ({one_time/total_buyers*100:.1f}%)")
    print(f"  {'Repeat Buyers (2+ orders)':<35} {repeat:,} ({repeat/total_buyers*100:.1f}%)")
    print(f"  {'Loyal Buyers (5+ orders)':<35} {loyal:,} ({loyal/total_buyers*100:.1f}%)")
    print(f"  {'Frequent Buyers (10+ orders)':<35} {frequent:,} ({frequent/total_buyers*100:.1f}%)")
    print(f"  {'Repeat Purchase Rate':<35} {repeat/total_buyers*100:.2f}%")
    print(f"  {'Avg Orders per Buyer':<35} {customer_freq['order_count'].mean():.2f}")
    
    # By segment
    print(f"\n  Repeat Rate by Segment:")
    seg_repeat = customer_freq.groupby("customer_segment").apply(
        lambda x: pd.Series({
            "buyers": len(x),
            "repeat": (x["order_count"] >= 2).sum(),
            "repeat_rate": (x["order_count"] >= 2).sum() / len(x) * 100,
            "avg_orders": x["order_count"].mean()
        })
    ).round(2)
    for _, row in seg_repeat.iterrows():
        print(f"    {row.name:<12} {row['repeat_rate']:>6.1f}% (avg {row['avg_orders']:.1f} orders)")
    
    # Frequency distribution
    bins = [0, 1, 2, 3, 5, 10, 20, 100]
    labels = ["1", "2", "3", "4-5", "6-10", "11-20", "20+"]
    customer_freq["freq_bucket"] = pd.cut(
        customer_freq["order_count"], bins=bins, labels=labels
    )
    freq_dist = customer_freq["freq_bucket"].value_counts().sort_index()
    
    return customer_freq, freq_dist


# ==============================================================================
# 4. CONVERSION RATE
# ==============================================================================

def analyze_conversion(customers, orders):
    """
    Calculate registration-to-purchase conversion rate.
    
    Business Meaning:
        Conversion Rate measures funnel effectiveness — what percentage of
        registered users actually complete a purchase. Low conversion suggests
        friction in the buying process, poor targeting in acquisition, or
        inadequate onboarding. Every 1% improvement in conversion directly
        impacts revenue without additional acquisition spend.
    
    Returns:
        Conversion metrics by segment and cohort
    """
    print("\n" + "=" * 60)
    print("  4. CONVERSION RATE")
    print("=" * 60)
    
    # Customers who completed at least one order
    completed_orders = orders[orders["order_status"].isin(["Completed", "Shipped"])]
    converted_ids = set(completed_orders["customer_id"].dropna())
    
    total_registered = len(customers)
    total_converted = len(customers[customers["customer_id"].isin(converted_ids)])
    
    print(f"\n  {'Metric':<35} {'Value':<15}")
    print(f"  {'-'*50}")
    print(f"  {'Total Registered Customers':<35} {total_registered:,}")
    print(f"  {'Converted (1+ completed order)':<35} {total_converted:,}")
    print(f"  {'Not Converted':<35} {total_registered - total_converted:,}")
    print(f"  {'Conversion Rate':<35} {total_converted/total_registered*100:.2f}%")
    
    # By segment
    print(f"\n  Conversion by Segment:")
    customers["converted"] = customers["customer_id"].isin(converted_ids).astype(int)
    seg_conv = customers.groupby("customer_segment").agg(
        registered=("customer_id", "count"),
        converted=("converted", "sum")
    )
    seg_conv["rate"] = (seg_conv["converted"] / seg_conv["registered"] * 100).round(2)
    for seg, row in seg_conv.iterrows():
        print(f"    {seg:<12} {row['rate']:>6.2f}% ({row['converted']:,}/{row['registered']:,})")
    
    # By registration quarter
    customers["reg_quarter"] = customers["registration_date"].dt.to_period("Q")
    quarter_conv = customers.groupby("reg_quarter").agg(
        registered=("customer_id", "count"),
        converted=("converted", "sum")
    )
    quarter_conv["rate"] = (quarter_conv["converted"] / quarter_conv["registered"] * 100).round(2)
    
    return quarter_conv


# ==============================================================================
# 5. RFM SEGMENTATION
# ==============================================================================

def analyze_rfm(customers, orders, order_items):
    """
    Perform RFM segmentation (Recency, Frequency, Monetary).
    
    Business Meaning:
        RFM divides customers into behavioral segments based on:
        - Recency:   How recently they purchased (lower = better)
        - Frequency: How often they purchase (higher = better)
        - Monetary:  How much they spend (higher = better)
        
        This enables targeted strategies:
        - Champions: Reward and retain (loyalty programs)
        - At Risk: Re-engage with win-back campaigns
        - New Customers: Nurture with onboarding sequences
        - Lost: Evaluate if reactivation cost is justified
    
    Returns:
        DataFrame with RFM scores and segment labels per customer
    """
    print("\n" + "=" * 60)
    print("  5. RFM CUSTOMER SEGMENTATION")
    print("=" * 60)
    
    # Only completed/shipped orders
    valid_orders = orders[orders["order_status"].isin(["Completed", "Shipped"])]
    
    # Merge order items for monetary calculation
    order_revenue = order_items.groupby("order_id")["line_total"].sum().reset_index()
    order_revenue.columns = ["order_id", "order_revenue"]
    
    valid_orders = valid_orders.merge(order_revenue, on="order_id", how="left")
    
    # Calculate RFM metrics per customer
    rfm = valid_orders.groupby("customer_id").agg(
        last_order_date=("order_date", "max"),
        frequency=("order_id", "nunique"),
        monetary=("order_revenue", "sum")
    ).reset_index()
    
    rfm["recency_days"] = (REFERENCE_DATE - rfm["last_order_date"]).dt.days
    
    # Score using quintiles (1-5, 5 = best)
    rfm["r_score"] = pd.qcut(rfm["recency_days"], 5, labels=[5, 4, 3, 2, 1]).astype(int)
    rfm["f_score"] = pd.qcut(rfm["frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["m_score"] = pd.qcut(rfm["monetary"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm["rfm_total"] = rfm["r_score"] + rfm["f_score"] + rfm["m_score"]
    
    # Assign segment labels
    def assign_segment(row):
        r, f, m = row["r_score"], row["f_score"], row["m_score"]
        if r >= 4 and f >= 4 and m >= 4:
            return "Champions"
        elif f >= 4:
            return "Loyal"
        elif r >= 4 and f <= 2:
            return "New Customers"
        elif r <= 2 and f >= 3:
            return "At Risk"
        elif r <= 2 and f <= 2:
            return "Lost"
        elif r >= 3 and f >= 2:
            return "Potential Loyal"
        else:
            return "Needs Attention"
    
    rfm["rfm_segment"] = rfm.apply(assign_segment, axis=1)
    
    # Merge original segment and region
    rfm = rfm.merge(
        customers[["customer_id", "customer_segment", "region"]],
        on="customer_id", how="left"
    )
    
    # Summary
    segment_summary = rfm.groupby("rfm_segment").agg(
        customer_count=("customer_id", "count"),
        avg_recency=("recency_days", "mean"),
        avg_frequency=("frequency", "mean"),
        avg_monetary=("monetary", "mean"),
        total_revenue=("monetary", "sum")
    ).round(2)
    segment_summary["pct_of_customers"] = (
        segment_summary["customer_count"] / len(rfm) * 100
    ).round(1)
    segment_summary["pct_of_revenue"] = (
        segment_summary["total_revenue"] / rfm["monetary"].sum() * 100
    ).round(1)
    segment_summary = segment_summary.sort_values("total_revenue", ascending=False)
    
    print(f"\n  Reference Date: {REFERENCE_DATE.date()}")
    print(f"  Customers Analyzed: {len(rfm):,}")
    print(f"\n  {'Segment':<18} {'Count':<8} {'% Cust':<8} {'% Rev':<8} "
          f"{'Avg Recency':<13} {'Avg Freq':<10} {'Avg Spend'}")
    print(f"  {'-'*85}")
    for seg, row in segment_summary.iterrows():
        print(f"  {seg:<18} {int(row['customer_count']):<8} "
              f"{row['pct_of_customers']:<8} {row['pct_of_revenue']:<8} "
              f"{row['avg_recency']:<13.0f} {row['avg_frequency']:<10.1f} "
              f"${row['avg_monetary']:,.0f}")
    
    return rfm, segment_summary


# ==============================================================================
# MAIN
# ==============================================================================

def main():
    parser = argparse.ArgumentParser(description="Create customer lifecycle analytics extracts.")
    parser.add_argument(
        "--reference-date",
        help="Optional analysis snapshot date in YYYY-MM-DD format. Defaults to the latest order date.",
    )
    args = parser.parse_args()
    print("=" * 60)
    print("  CUSTOMER ANALYTICS")
    print("  Sales Performance & Revenue Analytics Dashboard")
    print("=" * 60)
    print(f"  Run at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Load data
    customers, orders, order_items = load_data()
    set_reference_date(orders, args.reference_date)
    print(f"  Customers: {len(customers):,} | Orders: {len(orders):,} | Items: {len(order_items):,}")
    
    # Run analyses
    churn_df = analyze_churn(customers, orders)
    cohort_data, retention_pivot = analyze_retention(orders)
    freq_df, freq_dist = analyze_repeat_rate(orders, customers)
    conversion_df = analyze_conversion(customers, orders)
    rfm_df, rfm_summary = analyze_rfm(customers, orders, order_items)
    
    # Save outputs for Power BI
    churn_df.to_csv(os.path.join(OUTPUT_DIR, "customer_churn.csv"), index=False)
    cohort_data.to_csv(os.path.join(OUTPUT_DIR, "cohort_retention.csv"), index=False)
    freq_df.to_csv(os.path.join(OUTPUT_DIR, "customer_frequency.csv"), index=False)
    rfm_df.to_csv(os.path.join(OUTPUT_DIR, "rfm_segmentation.csv"), index=False)
    rfm_summary.to_csv(os.path.join(OUTPUT_DIR, "rfm_summary.csv"))
    
    print("\n" + "=" * 60)
    print("  OUTPUT FILES SAVED")
    print("=" * 60)
    print(f"  Directory: {OUTPUT_DIR}")
    print(f"    - customer_churn.csv")
    print(f"    - cohort_retention.csv")
    print(f"    - customer_frequency.csv")
    print(f"    - rfm_segmentation.csv")
    print(f"    - rfm_summary.csv")
    print(f"\n{'=' * 60}")
    print("  ANALYSIS COMPLETE")
    print(f"{'=' * 60}\n")


if __name__ == "__main__":
    main()
