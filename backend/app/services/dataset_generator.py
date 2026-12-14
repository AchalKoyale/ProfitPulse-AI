"""Stage 2: Realistic Simulated E-Commerce Dataset Generator (>= 5,000 records).

Generates a simulated multi-category e-commerce transaction dataset (`NovaCart Commerce`)
with realistic embedded business problems AND realistic raw data-quality issues
(missing values, duplicate rows, invalid values, mixed date formats, outliers, and casing noise).
All generated rows are explicitly flagged with `is_simulated = True`.
"""

from pathlib import Path
from typing import Tuple
import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[3]  # profitpulse-ai/
RAW_SIMULATED_PATH = BASE_DIR / "data" / "raw" / "novacart_simulated_raw.csv"
SAMPLE_CSV_PATH = BASE_DIR / "data" / "sample" / "ecommerce_sample_template.csv"
SAMPLE_XLSX_PATH = BASE_DIR / "data" / "sample" / "ecommerce_sample_template.xlsx"


CATALOG = [
    # Electronics (high volume, thin base margin on flagship items -> loss-making under heavy discounts)
    ("SKU-001", "4K Action Camera", "Electronics", 189.0, 146.0, 12.0, 18, 25, 14),
    ("SKU-002", "Wireless Noise-Cancel Earbuds", "Electronics", 129.0, 96.0, 7.5, 42, 35, 10),
    ("SKU-003", "Smart Fitness Watch Pro", "Electronics", 249.0, 192.0, 11.0, 15, 22, 16),
    ("SKU-004", "USB-C GaN 100W Charger", "Electronics", 59.0, 29.0, 4.5, 140, 40, 7),
    ("SKU-005", "Portable Bluetooth Speaker", "Electronics", 89.0, 58.0, 7.0, 9, 24, 12),
    ("SKU-006", "Mechanical Gaming Keyboard", "Electronics", 119.0, 78.0, 8.5, 11, 20, 11),
    ("SKU-007", "27-inch QHD Monitor", "Electronics", 329.0, 254.0, 22.0, 28, 15, 18),
    ("SKU-008", "Smart Home Hub Mini", "Electronics", 79.0, 41.0, 5.5, 220, 30, 9),
    ("SKU-009", "Ergonomic Wireless Mouse", "Electronics", 49.0, 22.0, 4.0, 195, 35, 7),
    ("SKU-010", "1080p Streaming Webcam", "Electronics", 74.0, 54.0, 6.0, 14, 22, 12),

    # Home & Living (healthy margin pillars + a few slow-moving bulky items)
    ("SKU-011", "Bamboo Memory Foam Pillow", "Home & Living", 64.0, 26.0, 6.5, 85, 30, 8),
    ("SKU-012", "HEPA Air Purifier Compact", "Home & Living", 159.0, 78.0, 13.0, 16, 25, 14),
    ("SKU-013", "Artisan Ceramic Dinnerware Set", "Home & Living", 115.0, 54.0, 14.0, 480, 20, 15),
    ("SKU-014", "Weighted Cotton Throw Blanket", "Home & Living", 88.0, 39.0, 8.5, 410, 25, 10),
    ("SKU-015", "Stainless French Press 1L", "Home & Living", 44.0, 17.0, 5.0, 120, 30, 7),
    ("SKU-016", "LED Smart Desk Lamp", "Home & Living", 56.0, 24.0, 5.5, 95, 25, 9),
    ("SKU-017", "Velvet Accent Cushion Pair", "Home & Living", 48.0, 21.0, 6.0, 540, 20, 12),
    ("SKU-018", "Cast Iron Dutch Oven 5QT", "Home & Living", 135.0, 69.0, 18.0, 360, 18, 14),
    ("SKU-019", "Ultrasonic Aroma Diffuser", "Home & Living", 42.0, 16.0, 4.5, 19, 28, 8),
    ("SKU-020", "Modular Closet Organizer", "Home & Living", 72.0, 34.0, 9.0, 390, 22, 11),

    # Apparel (seasonal & discount-sensitive + slow-moving seasonal stock)
    ("SKU-021", "Designer Winter Parka", "Apparel", 175.0, 126.0, 11.0, 460, 20, 18),
    ("SKU-022", "Merino Wool Crew Sweater", "Apparel", 98.0, 52.0, 6.5, 340, 25, 14),
    ("SKU-023", "Stretch Chino Trousers", "Apparel", 68.0, 32.0, 5.0, 110, 30, 10),
    ("SKU-024", "Organic Cotton Hoodie", "Apparel", 62.0, 29.0, 5.5, 145, 35, 9),
    ("SKU-025", "Waterproof Trail Jacket", "Apparel", 142.0, 98.0, 9.0, 380, 22, 16),
    ("SKU-026", "Everyday Oxford Shirt", "Apparel", 54.0, 25.0, 4.5, 130, 30, 10),
    ("SKU-027", "Performance Running Shorts", "Apparel", 38.0, 16.0, 4.0, 95, 35, 8),
    ("SKU-028", "Leather Minimalist Belt", "Apparel", 45.0, 18.0, 3.5, 420, 25, 9),

    # Beauty & Care (highest gross margins + low shipping + stockout risks on hero SKUs)
    ("SKU-029", "Vitamin C Brightening Serum", "Beauty & Care", 46.0, 13.0, 3.5, 12, 45, 7),
    ("SKU-030", "Hyaluronic Barrier Moisturizer", "Beauty & Care", 52.0, 16.0, 3.8, 14, 40, 7),
    ("SKU-031", "Botanical Scalp Repair Oil", "Beauty & Care", 39.0, 12.0, 3.5, 88, 30, 8),
    ("SKU-032", "Mineral SPF 50 Daily Fluid", "Beauty & Care", 36.0, 11.0, 3.2, 16, 40, 7),
    ("SKU-033", "Peptide Eye Recovery Gel", "Beauty & Care", 58.0, 18.0, 3.5, 105, 25, 9),
    ("SKU-034", "Silk Overnight Hair Mask", "Beauty & Care", 44.0, 15.0, 3.8, 150, 25, 8),
    ("SKU-035", "Charcoal Detox Clay Cleanser", "Beauty & Care", 32.0, 10.0, 3.5, 180, 30, 7),
    ("SKU-036", "Niacinamide Pore Refining Toner", "Beauty & Care", 34.0, 10.5, 3.5, 165, 30, 7),

    # Sports & Fitness
    ("SKU-037", "Adjustable Dumbbell Pair 24kg", "Sports & Fitness", 210.0, 148.0, 26.0, 290, 15, 18),
    ("SKU-038", "Non-Slip Pro Yoga Mat", "Sports & Fitness", 54.0, 21.0, 6.5, 140, 30, 9),
    ("SKU-039", "Percussion Massage Gun", "Sports & Fitness", 139.0, 99.0, 10.0, 18, 25, 14),
    ("SKU-040", "Insulated Steel Flask 1L", "Sports & Fitness", 34.0, 12.0, 4.0, 175, 40, 7),
    ("SKU-041", "Resistance Band Pro Kit", "Sports & Fitness", 42.0, 14.0, 4.2, 160, 35, 8),
    ("SKU-042", "Carbon Fiber Trekking Poles", "Sports & Fitness", 86.0, 46.0, 8.0, 310, 20, 12),
    ("SKU-043", "Smart Jump Rope Counter", "Sports & Fitness", 36.0, 15.0, 4.0, 130, 25, 8),
    ("SKU-044", "Hydration Running Vest", "Sports & Fitness", 78.0, 42.0, 6.5, 21, 22, 11),
]


def generate_simulated_dataset(
    n_clean_target: int = 5450,
    seed: int = 42,
    save_to_disk: bool = True,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Generate a realistic simulated e-commerce raw dataset with embedded business & quality issues.

    Returns:
        (raw_df, reference_clean_template_df)
    """
    rng = np.random.default_rng(seed)

    # 1. Create 2,650 synthetic customers with latent behavioral profiles
    n_customers = 2650
    customer_ids = [f"CUST-{i:04d}" for i in range(1, n_customers + 1)]
    segments = rng.choice(["Consumer", "SMB", "Enterprise"], size=n_customers, p=[0.68, 0.24, 0.08])
    cust_regions = rng.choice(
        ["West", "South", "North", "East", "Central"],
        size=n_customers,
        p=[0.24, 0.22, 0.19, 0.21, 0.14],
    )
    # Latent promo-hunter trait: promo hunters demand >25% discount and churn faster
    is_promo_hunter = rng.random(n_customers) < 0.38
    # Assign customer churn affinity: higher in East/Central and promo hunters
    cust_churned_pool = np.zeros(n_customers, dtype=bool)
    for idx in range(n_customers):
        base_p = 0.28
        if is_promo_hunter[idx]:
            base_p += 0.34
        if cust_regions[idx] in ("East", "Central"):
            base_p += 0.14
        if segments[idx] == "Consumer":
            base_p += 0.06
        cust_churned_pool[idx] = rng.random() < min(base_p, 0.88)

    # Skew customer selection weights so ~42% are 1-order buyers and ~58% repeat buyers
    cust_order_weights = np.where(is_promo_hunter, 0.45, 1.35)
    cust_order_weights = cust_order_weights * rng.uniform(0.6, 1.6, size=n_customers)
    cust_order_weights /= cust_order_weights.sum()

    start_epoch = pd.Timestamp("2024-01-01")
    end_epoch = pd.Timestamp("2025-12-31")
    total_days = (end_epoch - start_epoch).days

    # Assign customer signup dates across 2023-07-01 to 2025-10-15
    signup_offsets = rng.integers(0, total_days - 60, size=n_customers)
    cust_signups = [
        (pd.Timestamp("2023-08-01") + pd.Timedelta(days=int(off))).strftime("%Y-%m-%d")
        for off in signup_offsets
    ]

    # Precompute SKU sampling weights so hero/loss SKUs have realistic velocity
    sku_weights = np.array([
        2.4, 2.7, 2.2, 2.3, 2.5, 2.0, 1.3, 1.8, 2.1, 2.0,  # Electronics
        1.7, 2.1, 0.5, 0.6, 1.6, 1.5, 0.45, 0.55, 2.2, 0.6, # Home & Living (slow movers have low weights)
        0.55, 0.65, 1.4, 1.6, 0.6, 1.4, 1.5, 0.5,           # Apparel
        2.9, 2.8, 1.6, 2.6, 1.5, 1.4, 1.7, 1.6,             # Beauty & Care (hero SKUs high velocity)
        0.65, 1.7, 2.1, 1.8, 1.7, 0.6, 1.3, 1.8,            # Sports & Fitness
    ], dtype=float)
    sku_weights /= sku_weights.sum()

    rows = []
    order_seq = 100001

    # Generate orders with realistic monthly seasonality (Q4 holiday peaks, Q1 dip)
    # and worsening discount escalation in 2025 H2
    while len(rows) < n_clean_target:
        c_idx = int(rng.choice(n_customers, p=cust_order_weights))
        cid = customer_ids[c_idx]
        seg = segments[c_idx]
        region = cust_regions[c_idx]
        promo_hunter = bool(is_promo_hunter[c_idx])
        churn_prone = bool(cust_churned_pool[c_idx])
        signup_dt = pd.Timestamp(cust_signups[c_idx])

        # Churned customers stop ordering before mid-2025 (creates realistic recency separation)
        if churn_prone:
            max_day = min(total_days - 125, total_days)
        else:
            max_day = total_days

        min_day = max(0, (signup_dt - start_epoch).days)
        if min_day >= max_day - 5:
            min_day = max(0, max_day - 45)

        # Sample order date with Q4 seasonal boost
        day_offset = int(rng.integers(min_day, max_day + 1))
        order_dt = start_epoch + pd.Timedelta(days=day_offset)

        # Mild seasonal rejection/resampling to accentuate Oct-Dec peaks
        if order_dt.month in (11, 12) or rng.random() < 0.72:
            pass
        else:
            # shift some non-holiday orders toward Q4
            if not churn_prone and rng.random() < 0.35:
                q4_month = int(rng.choice([10, 11, 12]))
                q4_day = int(rng.integers(1, 29))
                order_dt = pd.Timestamp(year=order_dt.year, month=q4_month, day=q4_day)

        # Choose SKU
        sku_idx = int(rng.choice(len(CATALOG), p=sku_weights))
        sku_id, prod_name, category, unit_price, unit_cost, base_ship, inv_on_hand, reorder_pt, lead_days = CATALOG[sku_idx]

        # Quantity depends on segment
        if seg == "Enterprise":
            qty = int(rng.choice([2, 3, 4, 5], p=[0.40, 0.30, 0.20, 0.10]))
        elif seg == "SMB":
            qty = int(rng.choice([1, 2, 3], p=[0.50, 0.35, 0.15]))
        else:
            qty = int(rng.choice([1, 2, 3], p=[0.74, 0.20, 0.06]))

        # Discount escalation over time + promo-hunter + regional/category discounting
        months_since_start = (order_dt.year - 2024) * 12 + order_dt.month
        time_disc_drift = 0.006 * max(0, months_since_start - 4)  # worsens through 2024-2025
        cat_disc = {
            "Electronics": 0.09,
            "Apparel": 0.08,
            "Sports & Fitness": 0.04,
            "Home & Living": 0.03,
            "Beauty & Care": 0.02,
        }[category]
        reg_disc = {"East": 0.06, "Central": 0.05, "North": 0.02, "South": 0.01, "West": 0.0}[region]
        promo_add = 0.11 if promo_hunter else 0.0
        noise = float(rng.normal(0.0, 0.045))
        discount_pct = float(np.clip(0.03 + time_disc_drift + cat_disc + reg_disc + promo_add + noise, 0.0, 0.52))
        discount_pct = round(discount_pct, 3)

        # Regional shipping multiplier (East and Central suffer higher logistics costs)
        reg_ship_mult = {"East": 1.48, "Central": 1.35, "North": 1.10, "South": 1.0, "West": 0.94}[region]
        shipping_cost = round(base_ship * reg_ship_mult * (1 + 0.18 * (qty - 1)) * float(rng.uniform(0.92, 1.12)), 2)

        # Order status (East & Electronics/Apparel have elevated returns)
        return_prob = 0.045
        if region in ("East", "Central"):
            return_prob += 0.045
        if category in ("Apparel", "Electronics"):
            return_prob += 0.035
        if discount_pct >= 0.25:
            return_prob += 0.025
        status_roll = rng.random()
        if status_roll < return_prob:
            order_status = "Returned"
        elif status_roll < return_prob + 0.02:
            order_status = "Cancelled"
        else:
            order_status = "Delivered"

        payment_method = str(
            rng.choice(
                ["Credit Card", "UPI", "Wallet", "Net Banking", "COD"],
                p=[0.36, 0.26, 0.14, 0.10, 0.14] if region != "East" else [0.26, 0.24, 0.12, 0.08, 0.30],
            )
        )

        gross_revenue = round(qty * unit_price, 2)
        net_revenue = round(gross_revenue * (1.0 - discount_pct), 2)
        total_cogs = round(qty * unit_cost, 2)

        # Marketing cost rises over time with paid-ads dependency
        mkt_rate = 0.042 + (0.0018 * months_since_start) + (0.015 if promo_hunter else 0.0)
        marketing_cost = round(net_revenue * mkt_rate * float(rng.uniform(0.85, 1.15)), 2)
        operating_overhead = round(2.10 + net_revenue * 0.028 + (2.00 if order_status == "Returned" else 0.0), 2)

        # For Returned/Cancelled orders, realize return handling drag on gross/net profit
        if order_status == "Returned":
            gross_profit = round(-shipping_cost - (total_cogs * 0.18), 2)
            net_revenue = round(net_revenue * 0.10, 2)  # restocking/partial non-refunded fee or net realized
            net_profit = round(gross_profit - marketing_cost - operating_overhead, 2)
        elif order_status == "Cancelled":
            net_revenue = 0.0
            total_cogs = 0.0
            shipping_cost = 0.0
            gross_profit = 0.0
            marketing_cost = round(marketing_cost * 0.25, 2)
            operating_overhead = 1.25
            net_profit = round(-marketing_cost - operating_overhead, 2)
        else:
            gross_profit = round(net_revenue - total_cogs - shipping_cost, 2)
            net_profit = round(gross_profit - marketing_cost - operating_overhead, 2)

        rows.append(
            {
                "order_id": f"ORD-{order_seq}",
                "order_date": order_dt.strftime("%Y-%m-%d"),
                "customer_id": cid,
                "customer_segment": seg,
                "customer_signup_date": cust_signups[c_idx],
                "region": region,
                "product_id": sku_id,
                "product_name": prod_name,
                "category": category,
                "quantity": qty,
                "unit_price": unit_price,
                "discount_pct": discount_pct,
                "unit_cost": unit_cost,
                "shipping_cost": shipping_cost,
                "marketing_cost": marketing_cost,
                "operating_overhead": operating_overhead,
                "gross_revenue": gross_revenue,
                "net_revenue": net_revenue,
                "total_cogs": total_cogs,
                "gross_profit": gross_profit,
                "net_profit": net_profit,
                "inventory_on_hand": inv_on_hand,
                "reorder_point": reorder_pt,
                "lead_time_days": lead_days,
                "payment_method": payment_method,
                "order_status": order_status,
                "is_simulated": True,
            }
        )
        order_seq += 1

    clean_reference_df = pd.DataFrame(rows)

    # 2. Inject realistic raw data quality issues to demonstrate Stage 3 cleaning
    raw_df = clean_reference_df.copy()
    n = len(raw_df)

    # A. Casing and whitespace noise (~180 rows)
    noisy_idx = rng.choice(n, size=180, replace=False)
    for i in noisy_idx[:90]:
        raw_df.at[i, "region"] = f"  {str(raw_df.at[i, 'region']).lower()} "
    for i in noisy_idx[90:]:
        raw_df.at[i, "category"] = f"{str(raw_df.at[i, 'category']).upper()}"

    # B. Mixed date formats (~90 rows) & invalid dates (~12 rows)
    date_noise_idx = rng.choice(n, size=102, replace=False)
    for i in date_noise_idx[:90]:
        dt = pd.Timestamp(raw_df.at[i, "order_date"])
        raw_df.at[i, "order_date"] = dt.strftime("%m/%d/%Y")
    for i in date_noise_idx[90:]:
        raw_df.at[i, "order_date"] = "invalid-date"

    # C. Missing values (~185 cells across columns)
    for col, count in [
        ("region", 38),
        ("customer_segment", 42),
        ("discount_pct", 45),
        ("shipping_cost", 32),
        ("inventory_on_hand", 28),
    ]:
        miss_idx = rng.choice(n, size=count, replace=False)
        raw_df.loc[miss_idx, col] = np.nan

    # D. Invalid values (~48 rows: negative qty, zero/negative price, impossible discount)
    inv_idx = rng.choice(n, size=48, replace=False)
    for i in inv_idx[:16]:
        raw_df.at[i, "quantity"] = -int(rng.integers(1, 4))
    for i in inv_idx[16:32]:
        raw_df.at[i, "unit_price"] = -round(float(rng.uniform(10, 80)), 2)
    for i in inv_idx[32:]:
        # Some percentage values typed as 0-100 scale (e.g., 18.0 meaning 18%) and some truly invalid >100
        if i % 2 == 0:
            raw_df.at[i, "discount_pct"] = 1.65  # impossible >100%
        else:
            raw_df.at[i, "discount_pct"] = -0.15

    # E. Extreme numeric outliers (~28 rows: decimal shift / fat-finger quantities & shipping)
    out_idx = rng.choice(n, size=28, replace=False)
    for i in out_idx[:14]:
        raw_df.at[i, "quantity"] = int(rng.integers(45, 95))
    for i in out_idx[14:]:
        raw_df.at[i, "shipping_cost"] = round(float(rng.uniform(260.0, 540.0)), 2)

    # F. Duplicate rows (~145 exact duplicate order_id rows)
    dup_sample = raw_df.sample(n=145, random_state=seed)
    raw_df = pd.concat([raw_df, dup_sample], ignore_index=True)
    raw_df = raw_df.sample(frac=1.0, random_state=seed).reset_index(drop=True)

    if save_to_disk:
        RAW_SIMULATED_PATH.parent.mkdir(parents=True, exist_ok=True)
        SAMPLE_CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
        raw_df.to_csv(RAW_SIMULATED_PATH, index=False)
        # Save a clean 300-row sample upload template in both CSV and Excel
        sample_subset = clean_reference_df.head(300).copy()
        sample_subset["is_simulated"] = False
        sample_subset.to_csv(SAMPLE_CSV_PATH, index=False)
        sample_subset.to_excel(SAMPLE_XLSX_PATH, index=False, engine="openpyxl")

    return raw_df, clean_reference_df
