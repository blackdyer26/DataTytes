import pandas as pd
from taipy.gui import Gui, State, navigate
import datetime as dt

# --- Step 1: Prepare Your Data ---
# In a real application, you would load this from a CSV, database, or API.
# For this example, we'll create a sample DataFrame.
def create_ip_data():
    data = {
        'ID': ['PAT-001', 'TM-001', 'PAT-002', 'CR-001', 'TM-002', 'PAT-003', 'PAT-004', 'TM-003'],
        'Title': [
            'Quantum Encryption Algorithm', 'BrandLogo Innovate', 'AI-Powered Drug Discovery',
            'Source Code for App X', 'Slogan "Future Forward"', 'Self-Healing Polymer',
            'Drone Delivery System', 'Product Name "Synergy"'
        ],
        'Type': ['Patent', 'Trademark', 'Patent', 'Copyright', 'Trademark', 'Patent', 'Patent', 'Trademark'],
        'Status': ['Granted', 'Registered', 'Pending', 'Registered', 'Pending', 'Granted', 'Abandoned', 'Registered'],
        'Filing Date': pd.to_datetime(['2020-01-15', '2021-03-10', '2022-05-20', '2023-01-01', '2023-02-15', '2019-11-30', '2021-08-25', '2020-09-12']),
        'Renewal Date': pd.to_datetime(['2040-01-15', '2031-03-10', '2042-05-20', '2093-01-01', '2033-02-15', '2039-11-30', '2041-08-25', '2030-09-12']),
        'Lead Attorney': ['A. Smith', 'B. Jones', 'A. Smith', 'C. Davis', 'B. Jones', 'A. Smith', 'D. White', 'B. Jones']
    }
    df = pd.DataFrame(data)
    # Add a column for renewal alerts (e.g., due in the next year)
    one_year_from_now = dt.datetime.now() + dt.timedelta(days=365)
    df['Alert'] = df['Renewal Date'] < one_year_from_now
    return df

# --- Step 2: Initialize Application State ---
# This holds all the variables our GUI will interact with.
initial_df = create_ip_data()
asset_types = ['All'] + sorted(initial_df['Type'].unique().tolist())
asset_statuses = ['All'] + sorted(initial_df['Status'].unique().tolist())

# State variables for filters
selected_type = 'All'
selected_status = 'All'
search_query = ""

# State variables for KPIs
total_assets = len(initial_df)
pending_assets = len(initial_df[initial_df['Status'] == 'Pending'])
upcoming_renewals = len(initial_df[initial_df['Alert'] == True])

# The main DataFrame that will be displayed and filtered
dataframe = initial_df.copy()

# --- Step 3: Define Interactivity (Callback Function) ---
# This function is the heart of the dashboard's interactivity.
# It gets called whenever a filter changes.
def on_filter_change(state: State):
    """
    Filters the main DataFrame based on user selections and updates KPIs.
    """
    # Start with the original, unfiltered data
    filtered_df = initial_df.copy()

    # Apply type filter
    if state.selected_type != 'All':
        filtered_df = filtered_df[filtered_df['Type'] == state.selected_type]

    # Apply status filter
    if state.selected_status != 'All':
        filtered_df = filtered_df[filtered_df['Status'] == state.selected_status]
        
    # Apply search query filter (case-insensitive)
    if state.search_query:
        query = state.search_query.lower()
        # Search in ID and Title columns
        filtered_df = filtered_df[
            filtered_df['ID'].str.lower().str.contains(query) |
            filtered_df['Title'].str.lower().str.contains(query)
        ]

    # Update the DataFrame that is displayed in the table
    state.dataframe = filtered_df
    
    # Update KPIs based on the filtered data
    state.total_assets = len(filtered_df)
    state.pending_assets = len(filtered_df[filtered_df['Status'] == 'Pending'])
    state.upcoming_renewals = len(filtered_df[filtered_df['Alert'] == True])


# --- Step 4: Configure Table Styling (Optional) ---
# This dictionary defines the conditional style rules.
# The key "AlertStyle" is the CSS class name that will be generated.
style_config = {
    "AlertStyle": [
        {
            # Apply this style if the 'Alert' column is True
            "if": {"column_id": "Alert", "filter_query": "{Alert} eq True"},
            "backgroundColor": "rgba(255, 7, 58, 0.2)", # Light red background
            "fontWeight": "bold"
        }
    ]
}


# --- Step 5: Define the GUI Page using Markdown ---
# Taipy uses a mix of Markdown and special tags `<|...|>` to create the UI.
# This makes the layout intuitive and easy to read.
ip_dashboard_page = """
<|container|
#  Intellectual Property Asset Management Dashboard 🏢

<|layout|columns=1 1 1|
<|part|
### Total Assets
<|{total_assets}|text|format=%d|>
|>

<|part|
### Pending Applications
<|{pending_assets}|text|format=%d|>
|>

<|part|
### Upcoming Renewals (1Y)
<|{upcoming_renewals}|text|format=%d|>
|>
|>

---

## **Filter Assets**

<|layout|columns=1 1 1|
<|part|
#### Search by ID or Title
<|{search_query}|input|on_change=on_filter_change|label=Search...|>
|>

<|part|
#### Filter by Type
<|{selected_type}|selector|lov={asset_types}|on_change=on_filter_change|dropdown=True|>
|>

<|part|
#### Filter by Status
<|{selected_status}|selector|lov={asset_statuses}|on_change=on_filter_change|dropdown=True|>
|>
|>

## **IP Asset Portfolio**

<|{dataframe}|table|width=100%|page_size=10|style={style_config}|>

|>
"""


# --- Step 6: Run the Application ---
if __name__ == "__main__":
    gui = Gui(page=ip_dashboard_page)
    # The add_style method is no longer needed.
    gui.run(title="IP Asset Dashboard", use_reloader=True, dark_mode=True)

