import pandas as pd
import random
from datetime import datetime, timedelta
from pathlib import Path


# -----------------------------
# Synthetic CRM Data Generator
# -----------------------------
# This script creates fake CRM opportunity data for the Sales Ops briefing app.


random.seed(42)

TODAY = datetime.today().date()

REPS = [
    "Sofia Garcia",
    "Daniel Martinez",
    "Emma Wilson",
    "Lucas Meyer",
    "Camila Torres",
]

SEGMENTS = ["SMB", "Mid-Market", "Enterprise"]

REGIONS = ["Spain", "UK", "France", "DACH", "Benelux"]

OPEN_STAGES = ["Discovery", "Demo", "Proposal", "Negotiation"]

LOSS_REASONS = [
    "Price",
    "No budget",
    "Competitor",
    "No decision",
    "Poor fit",
]

ACCOUNT_NAMES = [
    "Acme Corp",
    "Northstar Labs",
    "BluePeak Software",
    "Iberia Foods",
    "Nova Retail",
    "Zenith Health",
    "Atlas Logistics",
    "BrightBank",
    "UrbanCloud",
    "GreenGrid Energy",
    "Silverline Media",
    "Quantum Works",
    "Orbit AI",
    "Redwood Systems",
    "Mercury Travel",
]


def random_date_between(start_days_ago: int, end_days_ahead: int):
    """
    Returns a random date between:
    - start_days_ago days before today
    - end_days_ahead days after today
    """
    start_date = TODAY - timedelta(days=start_days_ago)
    end_date = TODAY + timedelta(days=end_days_ahead)
    days_between = (end_date - start_date).days
    return start_date + timedelta(days=random.randint(0, days_between))


def generate_deal_value(segment: str) -> int:
    """
    Generates deal values based on customer segment.
    Enterprise deals are bigger. Shocking, I know.
    """
    if segment == "SMB":
        return random.randint(5_000, 25_000)
    if segment == "Mid-Market":
        return random.randint(25_000, 80_000)
    return random.randint(80_000, 250_000)


def generate_crm_data(number_of_deals: int = 150) -> pd.DataFrame:
    deals = []

    for i in range(1, number_of_deals + 1):
        deal_id = f"D-{1000 + i}"
        account_name = random.choice(ACCOUNT_NAMES)
        segment = random.choice(SEGMENTS)
        region = random.choice(REGIONS)
        rep_name = random.choice(REPS)
        deal_value = generate_deal_value(segment)

        created_date = random_date_between(start_days_ago=120, end_days_ahead=-7)
        close_date = created_date + timedelta(days=random.randint(20, 120))

        # Decide if deal is open, won, or lost
        status = random.choices(
            ["Open", "Won", "Lost"],
            weights=[0.58, 0.24, 0.18],
            k=1
        )[0]

        won_date = ""
        lost_date = ""
        loss_reason = ""

        if status == "Open":
            stage = random.choice(OPEN_STAGES)
            last_activity_date = TODAY - timedelta(days=random.randint(0, 35))
            stage_entered_date = TODAY - timedelta(days=random.randint(0, 45))

        elif status == "Won":
            stage = "Closed Won"
            won_date_value = created_date + timedelta(days=random.randint(15, 90))
            won_date = won_date_value
            close_date = won_date_value
            last_activity_date = won_date_value
            stage_entered_date = won_date_value

        else:
            stage = "Closed Lost"
            lost_date_value = created_date + timedelta(days=random.randint(15, 90))
            lost_date = lost_date_value
            close_date = lost_date_value
            last_activity_date = lost_date_value
            stage_entered_date = lost_date_value
            loss_reason = random.choice(LOSS_REASONS)

        deal_name = f"{account_name} - {segment} Opportunity"

        deals.append({
            "deal_id": deal_id,
            "deal_name": deal_name,
            "account_name": account_name,
            "rep_name": rep_name,
            "segment": segment,
            "region": region,
            "stage": stage,
            "deal_value": deal_value,
            "created_date": created_date,
            "close_date": close_date,
            "last_activity_date": last_activity_date,
            "stage_entered_date": stage_entered_date,
            "status": status,
            "won_date": won_date,
            "lost_date": lost_date,
            "loss_reason": loss_reason,
        })

    return pd.DataFrame(deals)


if __name__ == "__main__":
    output_folder = Path("data")
    output_folder.mkdir(exist_ok=True)

    df = generate_crm_data(number_of_deals=150)

    output_path = output_folder / "sample_crm_data.csv"
    df.to_csv(output_path, index=False)

    print(f"Sample CRM data created successfully: {output_path}")
    print(f"Rows created: {len(df)}")