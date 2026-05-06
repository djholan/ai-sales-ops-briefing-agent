# AI Sales Ops Weekly Briefing Agent

A lightweight Sales Ops analytics app built with Python, pandas, and Streamlit.

This project analyzes CRM opportunity data and generates a weekly Sales Ops briefing with pipeline insights, deal risks, rep performance, forecast visibility, and recommended actions.

## Business Problem

Sales, RevOps, and GTM teams often manage large CRM pipelines but still rely on manual weekly reporting to answer questions like:

- Are we on track to hit this month's sales target?
- Which deals are at risk?
- Which reps are contributing the most forecasted revenue?
- Where is pipeline stuck?
- Which opportunities should managers inspect first?

This app turns CRM deal data into a simple weekly operating briefing.

## Final Output

The app generates:

- Pipeline KPI dashboard
- Forecast gap vs. monthly target
- Deal risk detection
- Rep performance summary
- Win rate by segment
- Top opportunities
- AI-style weekly executive briefing
- Recommended actions for the sales team

## Features

### CRM Data Input

Users can:

- Upload a CRM CSV file
- Use the included synthetic sample CRM dataset

### KPI Calculations

The app calculates:

- Total pipeline value
- New pipeline created this week
- Deals closing this month
- Win rate
- Win rate by segment
- Average deal size
- Average sales cycle length
- Weighted forecast
- Forecast gap vs. target
- Deals with no follow-up in 14+ days
- Deals stuck in the same stage for 21+ days

### AI-Style Weekly Briefing

The app generates a rule-based executive briefing with:

- Executive summary
- Key risks
- Top opportunities
- Recommended actions

The briefing is intentionally rule-based so the project can run without external API keys. It could be upgraded with an LLM such as OpenAI or Claude in a future version.

## Tech Stack

- Python
- pandas
- Streamlit
- Plotly
- CSV data

## Project Structure

```text
ai-sales-ops-briefing-agent/
│
├── app.py
├── crm_analysis.py
├── generate_sample_data.py
├── data/
│   └── sample_crm_data.csv
├── requirements.txt
└── README.md