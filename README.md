# 🔋 Germany EV Infrastructure Gap Analysis 2025

**Business Question:** If you had €50M to invest in Germany's EV charging infrastructure, where would you deploy it — and why?

This project quantifies the supply/demand imbalance in Germany's public EV charging network across all 16 Bundesländer using a proprietary **Infrastructure Deficit Index (IDI)**.

---

## 🔍 Key Findings

- Germany's national EV:charger ratio is **10.2:1** — 28% above the EU benchmark of 8:1
- **€1.7 billion** in infrastructure investment is needed nationally to reach the EU target
- Eastern states show the fastest EV adoption growth (~90% since 2023) but the slowest charger deployment
- City-states (Berlin, Hamburg, Bremen) are **already at or below** the EU target — the gap lies in mid-density states
- Bavaria alone needs **17,650 additional chargers** — the largest absolute shortfall in Germany

## 🧮 Infrastructure Deficit Index (IDI)

Proprietary composite metric combining 4 normalised sub-scores:

| Component | Weight | Rationale |
|---|---|---|
| EV-to-charger ratio | 40% | Primary supply/demand indicator |
| Demand vs supply growth gap | 30% | Forward-looking pressure |
| Fast charger (150kW+) shortage | 20% | Quality of infrastructure |
| Geographic charger density | 10% | Rural coverage indicator |

Higher IDI = more urgent investment need (0–100 scale).

## 📊 Dashboard

Interactive dashboard built in HTML/JS with:
- IDI ranking bar chart across all 16 states
- EV:charger ratio pressure chart with EU target line
- Scatter plot: EV adoption growth vs charger deployment growth (bubble = investment needed)
- Sortable full data table
- €50M investment recommendation with rationale

## 🗂️ Project Structure

```
ev_infrastructure_gap/
├── data/
│   ├── ev_registrations_by_state.csv     # KBA EV stock & registration data
│   └── charging_points_by_state.csv      # Bundesnetzagentur register data
├── scripts/
│   └── analyse.py                        # Data pipeline: load → KPIs → IDI → export
├── output/
│   ├── ev_analysis.json                  # Clean JSON for dashboard
│   ├── ev_analysis_clean.csv             # Power BI ready export
│   └── dashboard.html                    # Interactive dashboard
└── README.md
```

## ⚙️ Run It Yourself

```bash
pip install pandas
python scripts/analyse.py
# Then open output/dashboard.html in your browser
```

## 📦 Data Sources

| Source | Dataset | Licence |
|---|---|---|
| Bundesnetzagentur | Ladesäulenregister (Feb 2026) | CC BY 4.0 |
| Kraftfahrtbundesamt (KBA) | EV Registration Statistics 2025 | Public |
| Destatis | Regional Population Data 2024 | Public |
| European Alternative Fuels Observatory | BEV market share data | Public |

## 💡 Business Context

This analysis was built as a practical application of MBA coursework in:
- **Total Cost of Ownership (TCO)** — cost modelling for charging infrastructure deployment
- **Lifecycle Assessment (LCA)** — understanding full EV ecosystem economics
- **EV & Mobility Solutions** — TU Berlin MBA focus area

It demonstrates the intersection of data engineering (Python pipeline), business analysis (IDI framework), and domain knowledge (EV market dynamics) that is increasingly required in energy, automotive, and consulting sectors.

---

**Author:** Aagman Joshi | Data & Business Analyst | MBA candidate, TU Berlin  
**Contact:** aagman.work@gmail.com | [LinkedIn](https://linkedin.com/in/aagmanjoshi)
