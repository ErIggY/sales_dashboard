#IMport all liberies
import streamlit as st
import pandas as pd
import plotly.express as px

#import data & title of dashboard
st.title("IgYDash")
data = pd.read_csv("data/sales_data.csv")
data["Date"] = pd.to_datetime(data['Date'], format = "mixed")

#Filter data
date_filter_col, salesperson_filter_col, company_filter_col = st.columns(3) 

#Date
with date_filter_col:
    start_date = st.date_input("Start Date", value = data["Date"].min())
    end_date = st.date_input("End Date", value = data["Date"].max())

start_date = pd.to_datetime(start_date)
end_date = pd.to_datetime(end_date)

#Salesperson
with salesperson_filter_col:
    salesperson_filter = st.multiselect("Select Salesperson",
    data["Salesperson"].unique(),
    data["Salesperson"].unique())

#Company
with company_filter_col:
    company_filter = st.multiselect("Select Company",
    data["Company"].unique(),
    data["Company"].unique())

#Filtered Data
filtered_data = data[
    (data["Date"] >= start_date) & (data["Date"] <= end_date) &
    (data["Salesperson"].isin(salesperson_filter)) &
    (data["Company"].isin(company_filter))
]



#KPI
total_emails, response_rate, total_revenue = st.columns(3)

with total_emails:
    total = filtered_data.shape[0]
    st.metric("Total Emails sent", total)

with response_rate:
    responses = filtered_data[filtered_data['Status'].isin(['Response Received', 'Meeting Scheduled', 'Deal Closed', 'No Deal'])].shape[0]
    response_rate_data = (responses / total * 100) if total > 0 else 0
    st.metric("Response Rate", f"{response_rate_data:.1f}%")

with total_revenue:
    revenue = filtered_data["DealValue"].sum()
    st.metric("Total Revenue", f"${revenue:,.0f}")


emails_t, pipeline_c = st.columns(2)


#Emails sent over time Chart
daily_emails = filtered_data.groupby("Date").size().reset_index(name="count")
daily_emails_chart = px.line(daily_emails, 
"Date", 
"count", 
title= "Emails over Time", 
range_x=[start_date, end_date],
range_y=[0, None])
daily_emails_chart.update_yaxes(rangemode='tozero')

with emails_t:
    st.plotly_chart(daily_emails_chart) 


#Pipeline
status_counts = filtered_data['Status'].value_counts().reset_index()
status_counts.columns = ['Status', 'count']

status_chart = px.bar(
    status_counts, 
    x='Status', 
    y='count', 
    title='Pipeline Status Breakdown',
    category_orders={'Status': ['Email Sent', 'Response Received', 'Meeting Scheduled', 'Deal Closed', 'No Deal']}
)

with pipeline_c:
    st.plotly_chart(status_chart)


#Salesperson comparision

st.subheader("Salesperson Performance")

metric = st.selectbox(
    "Select Metric:",
    ["Emails Sent", "Responses Received", "Meetings Scheduled", "Deals Closed", "Total Revenue"]
)

all_salespeople = filtered_data['Salesperson'].unique()

# Filter data
if metric == "Emails Sent":
    salesperson_data = filtered_data.groupby("Salesperson").size().reset_index(name="count")
    chart_title = "Emails Sent per Salesperson"
    y_label = "count"
    
elif metric == "Responses Received":
    salesperson_data = filtered_data[filtered_data['Status'] == 'Response Received'].groupby("Salesperson").size().reset_index(name="count")
    chart_title = "Responses Received per Salesperson"
    y_label = "count"
    
elif metric == "Meetings Scheduled":
    salesperson_data = filtered_data[filtered_data['Status'] == 'Meeting Scheduled'].groupby("Salesperson").size().reset_index(name="count")
    chart_title = "Meetings Scheduled per Salesperson"
    y_label = "count"
    
elif metric == "Deals Closed":
    salesperson_data = filtered_data[filtered_data['Status'] == 'Deal Closed'].groupby("Salesperson").size().reset_index(name="count")
    chart_title = "Deals Closed per Salesperson"
    y_label = "count"
    
else:  # Total Revenue
    salesperson_data = filtered_data[filtered_data['Status'] == 'Deal Closed'].groupby("Salesperson")['DealValue'].sum().reset_index(name="revenue")
    chart_title = "Total Revenue per Salesperson"
    y_label = "revenue"

# all salespeople appear even if 0
all_salespeople_df = pd.DataFrame({'Salesperson': all_salespeople})
salesperson_data = all_salespeople_df.merge(salesperson_data, on='Salesperson', how='left').fillna(0)

# Create chart
salesperson_chart = px.bar(salesperson_data, x="Salesperson", y=y_label, title=chart_title)
st.plotly_chart(salesperson_chart, use_container_width=True)


#update status of the emails/contacts
st.subheader("Update Status")
company_list = sorted(data['Company'].unique().tolist())
selected_company = st.selectbox("Select Company to Update", company_list)

current_row = data[data['Company'] == selected_company]

#show curretn status and change
if not current_row.empty:
    current_status = current_row['Status'].values[0]
    
    st.write(f"**Current Status:** {current_row['Status'].values[0]}")
    st.write(f"**Salesperson:** {current_row['Salesperson'].values[0]}")
    #gives only date (removes time)
    date_sent = pd.to_datetime(current_row['Date'].values[0]).date()
    st.write(f"**Date Sent:** {date_sent}")

    new_status = st.selectbox(
        "Update Status To:",
        ["Email Sent", "Response Received", "Meeting Scheduled", "Deal Closed", "No Deal"],
        index=["Email Sent", "Response Received", "Meeting Scheduled", "Deal Closed", "No Deal"].index(current_status)
        )

#Add value if dealclosed
if new_status == "Deal Closed":
    new_deal_value = st.number_input("Deal Value", min_value=0, value=0)
else:
    new_deal_value = 0

if st.button("Update Status"):
    data.loc[data['Company'] == selected_company, 'Status'] = new_status
    data.loc[data['Company'] == selected_company, 'DealValue'] = new_deal_value

    data.to_csv("data/sales_data.csv", index=False)
    st.success(f"Updated {selected_company} to {new_status}!")
    st.rerun()


#Add Email

st.subheader("Add New Email Sent")

with st.form("add_email"):
    input_salesperson = st.text_input("Salesperson")
    input_company = st.text_input("Company")
    input_date = st.date_input("Date of Email", value=None)
    submitted = st.form_submit_button("Add")

if submitted:
    new_email = pd.DataFrame({
        "Salesperson": [input_salesperson],
        "Company": [input_company],
        "Date": [input_date.strftime("%Y-%m-%d")],
        "Status": ["Email Sent"],
        "DealValue": [0]
    })

    data = pd.concat([data, new_email], ignore_index=True)

    data.to_csv("data/sales_data.csv", index = False) 

    st.success("Email Added!")


#Show Data
st.subheader("Email Data")
st.dataframe(filtered_data)