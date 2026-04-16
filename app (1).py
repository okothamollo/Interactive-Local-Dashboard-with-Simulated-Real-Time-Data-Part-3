import streamlit as st
import pandas as pd
from datetime import datetime,timedelta
import plotly.express as px
import matplotlib.pyplot as plt
import seaborn as sns

#--- Configuration ---
st.set_page_config(layout="wide",page_title="Dynamic Data Dashboard")

#--- Function to load Synthetic Data ---
@st.cache_data(ttl=600) # Cache synthetic data for 10 minutes
def load_synthetic_data():
    data=pd.read_csv('synthetic_data.csv')
    data['timestamp']=pd.to_datetime(data['timestamp'])
    return data

#--- Main Application ---
st.title("Dynamic Synthetic Data Dashboard")
st.markdown("An interactive dashboard to explore synthetic or uploaded data with various visualizations and filters.")

#--- Sidebar for Controls and Information ---
st.sidebar.header("Data Loading")

uploaded_file = st.sidebar.file_uploader("Upload your own CSV file", type=["csv"])

current_data = None
if uploaded_file is not None:
    try:
        current_data = pd.read_csv(uploaded_file)
        current_data['timestamp'] = pd.to_datetime(current_data['timestamp'])
        st.sidebar.success("Custom data loaded successfully!")
    except Exception as e:
        st.sidebar.error(f"Error loading file: {e}")
        st.sidebar.info("Falling back to synthetic data.")
        current_data = load_synthetic_data()
else:
    current_data = load_synthetic_data()

# Refresh button (only relevant for synthetic data or if explicitly wanting to reload)
if st.button("Refresh Synthetic Data (clear cache)"):
   st.cache_data.clear() # Clear cache to force reload
   st.rerun() # Rerun the app to apply the new data

# View Mode Selection
st.sidebar.header("Dashboard View")
view_mode = st.sidebar.radio("Select View Mode", ["Overview", "Drill-down"])

# --- Display based on View Mode ---

# Overview Mode
if view_mode == "Overview":
    st.subheader("Data Overview")
    st.write(f'Total rows in dataset: {len(current_data):,}')

    col1_ov, col2_ov, col3_ov = st.columns(3)
    with col1_ov:
        st.metric("Start Date", current_data['timestamp'].min().strftime('%Y-%m-%d'))
    with col2_ov:
        st.metric("End Date", current_data['timestamp'].max().strftime('%Y-%m-%d'))
    with col3_ov:
        st.metric("Unique Categories", len(current_data['Category'].unique()))
    
    st.write("#### Overall Value Distribution")
    fig_overview_hist = px.histogram(current_data, x='value', title='Overall Distribution of Value')
    st.plotly_chart(fig_overview_hist, use_container_width=True)

    st.write("#### Category Counts")
    category_counts_overview = current_data['Category'].value_counts().reset_index()
    category_counts_overview.columns = ['Category', 'Count']
    fig_overview_bar = px.bar(category_counts_overview, x='Category', y='Count', title='Overall Count of Records per Category')
    st.plotly_chart(fig_overview_bar, use_container_width=True)

# Drill-down Mode
elif view_mode == "Drill-down":
    st.subheader("Interactive Filters")

    # Category filter
    available_categories=['All']+sorted(current_data['Category'].unique().tolist())
    selected_category=st.selectbox("Select Category",available_categories, key='category_filter')

    # Date Range Slider
    min_date = current_data['timestamp'].min().to_pydatetime().date()
    max_date = current_data['timestamp'].max().to_pydatetime().date()

    date_range = st.slider(
        "Select Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        format="YYYY-MM-DD",
        key='date_range_slider'
    )

    # Apply filters
    filtered_data = current_data.copy()
    if selected_category!='All':
        filtered_data = filtered_data[filtered_data['Category']==selected_category]

    filtered_data = filtered_data[
        (filtered_data['timestamp'].dt.date >= date_range[0]) &
        (filtered_data['timestamp'].dt.date <= date_range[1])
    ]

    st.write(f'Filtered rows: {len(filtered_data):,}')
    st.dataframe(filtered_data.head())


    #--- Display Key Metrics ---
    st.subheader("Key Metrics")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Number of Rows", f"{len(filtered_data):,}")
    with col2:
        st.metric("Average Value", f"{filtered_data['value'].mean():.2f}")
    with col3:
        st.metric("Max Value", f"{filtered_data['value'].max():.2f}")

    #--- Visualizations ---
    st.subheader("Data Visualizations")

    # Histogram of 'value' (Distribution)
    st.write("#### Distribution of 'Value' by Category")
    fig_hist = px.histogram(filtered_data,
                            x='value',
                            color='Category',
                            marginal='box',
                            title='Distribution of Value',
                            labels={'value': 'Value', 'count': 'Frequency'},
                            color_discrete_map={'A':'blue', 'B':'orange', 'C':'green'}
                           )
    fig_hist.update_layout(bargap=0.1, yaxis_title="Count")
    st.plotly_chart(fig_hist, use_container_width=True)


    # Scatter Plot: 'timestamp' vs 'value'
    st.write("#### Value Over Time by Category")
    fig_scatter = px.scatter(filtered_data,
                             x='timestamp',
                             y='value',
                             color='Category',
                             title='Value Over Time',
                             labels={'timestamp': 'Timestamp', 'value': 'Value'},
                             hover_data=['id'], # Add 'id' to hover information
                             color_discrete_map={'A':'blue', 'B':'orange', 'C':'green'}
                            )
    st.plotly_chart(fig_scatter, use_container_width=True)


    #  Box Plot of Value by Category
    st.write("#### Box Plot of Value by Category")
    fig_box = px.box(filtered_data,
                     x='Category',
                     y='value',
                     color='Category',
                     title='Box Plot of Value by Category',
                     labels={'value': 'Value', 'Category': 'Category'},
                     color_discrete_map={'A':'blue', 'B':'orange', 'C':'green'}
                     )
    st.plotly_chart(fig_box, use_container_width=True)


    #  Bar Chart: Count of each Category
    st.write("#### Count of Records per Category")
    category_counts = filtered_data['Category'].value_counts().reset_index()
    category_counts.columns = ['Category', 'Count']

    fig_bar_mpl, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(x='Category', y='Count', data=category_counts, palette='viridis', ax=ax,hue='Category')
    ax.set_title('Count of Records per Category')
    ax.set_xlabel('Category')
    ax.set_ylabel('Count')
    st.pyplot(fig_bar_mpl)


st.sidebar.header("Dashboard Information")
st.sidebar.info("This dashboard displays synthetic or custom data, allowing exploration of distributions and relationships. Synthetic data is refreshed every 10 minutes or on button click.")
