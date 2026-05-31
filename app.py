import pandas as pd
import streamlit as st
import plotly.express as px
from itertools import combinations
from collections import Counter

 # 1. PAGE SETUP
 
st.set_page_config(page_title="E-Commerce Insights", layout="wide")
st.title("🛍️ E-Commerce & Product Bundle Intelligence Engine")

 # 2. LOADING & CLEANING DATA
 
@st.cache_data
def load_and_clean():
   
    df = pd.read_parquet('online_retail.parquet')
    
    df_clean = df.dropna(subset=['CustomerID']).copy()
    
    df_clean['TotalSales'] = df_clean['Quantity'] * df_clean['UnitPrice'] 
    
    df_clean['Description'] = df_clean['Description'].str.strip()
    
    return df_clean


data = load_and_clean()

 
st.sidebar.header("Filter Options")
 
all_countries = ["All"] + list(data['Country'].unique()) 
selected_country = st.sidebar.selectbox("Select a Country", all_countries)


if selected_country != "All":
    filtered_data = data[data['Country'] == selected_country]
else:
    filtered_data = data

 
total_revenue = filtered_data['TotalSales'].sum()
total_invoices = filtered_data['InvoiceNo'].nunique()
unique_customers = filtered_data['CustomerID'].nunique()


col1, col2, col3 = st.columns(3)
col1.metric("Total Revenue", f"${total_revenue:,.2f}")
col2.metric("Total Orders Placed", f"{total_invoices:,}")
col3.metric("Unique Customers Bought", f"{unique_customers:,}")

st.markdown("---")

 
tab1, tab2 = st.tabs(["📊 Product Bundle Analytics", "👥 Customer RFM Overview"])


with tab1:
    st.header("Top-Selling Product Pairs (Frequently Bought Together)")
    st.write("This tool finds items that appear on the same Invoice Number most frequently.")
   
    invoice_groups = filtered_data.groupby('InvoiceNo')['Description'].apply(list)
   
    multi_item_invoices = invoice_groups[invoice_groups.apply(len) > 1]
 
    pair_counter = Counter()
    
    for items in multi_item_invoices:
        
        unique_items = sorted(list(set(items)))
        
        for pair in combinations(unique_items, 2):
            pair_counter[pair] += 1
            
    
    top_bundles = pair_counter.most_common(10)
    
    
    if top_bundles:
        bundle_df = pd.DataFrame([
            {"Product A": p[0][0], "Product B": p[0][1], "Times Bought Together": p[1]}
            for p in top_bundles
        ])
        
        
        fig_bundles = px.bar(
            bundle_df, 
            x="Times Bought Together", 
            y="Product A", 
            color="Product B",
            orientation='h',
            title="Top 10 High-Frequency Product Pairs",
            labels={"Product A": "Primary Item Group"}
        )
        st.plotly_chart(fig_bundles, use_container_width=True)
        
        
        st.subheader("Raw Bundle Data View")
        st.dataframe(bundle_df, use_container_width=True)
    else:
        st.warning("Not enough transactional data to form product pairs for this selection.")


with tab2:
    st.header("Customer Behavior Insights")
    
    
    customer_data = filtered_data.groupby('CustomerID').agg({
        'TotalSales': 'sum',
        'InvoiceNo': 'nunique' 
    }).reset_index()
    customer_data.columns = ['CustomerID', 'Total Spend', 'Total Orders']
    
    
    fig_scatter = px.scatter(
        customer_data, 
        x="Total Orders", 
        y="Total Spend",
        title="Customer Value Tiering: Orders vs Spend",
        hover_data=['CustomerID'],
        log_y=True 
    )
    st.plotly_chart(fig_scatter, use_container_width=True)