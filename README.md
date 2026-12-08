# Cleared for Departure? Flight Delays and Cancellations out of ORD, DTW, MSP and CLE

**INFO 450 — Fall 2026 Course Project · Team 02 · Region: Great Lakes**

Team members: Harshitha Balasubramanian, Jacob Aldridge, Shayana Brown, Sulton Hakim

We analyze one year (Aug 2025 – Jul 2026) of BTS Reporting Carrier On-Time Performance departures from
Chicago O'Hare (ORD), Detroit (DTW), Minneapolis–St. Paul (MSP) and Cleveland (CLE), using a random sample of 60,000 flights.

## Repository layout

```
README.md
requirements.txt
project.ipynb          # notebook, organized by the six CRISP-DM phases
app.py                 # Streamlit app
data/
  flights_GreatLakes.csv   # regional file, unchanged
  carriers.csv
  airports.csv
  flights_clean.csv        # created by project.ipynb (Phase 3)
```

## How to run

1. Install the packages: `pip install -r requirements.txt`
2. Open `project.ipynb` and choose **Restart & Run All**. This cleans the raw data and writes `data/flights_clean.csv`.
3. Start the app from the repository folder: `streamlit run app.py`

The app reads `data/flights_clean.csv`; it does not clean the raw data again, so run the notebook first.
