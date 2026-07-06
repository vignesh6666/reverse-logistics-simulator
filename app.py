import streamlit as st
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.db_helpers import (
    add_item,
    record_test_result,
    get_all_items,
    get_flagged_items,
    get_all_logs,
)


st.set_page_config(page_title="Logistics Simulator", layout="wide")
st.title("Logistics Intake Simulator")

ITEM_COLUMNS = [
    "ID", "Serial Number", "Item Type", "Warranty Status",
    "Test Result", "Status", "Decision", "Date Added"
]

LOG_COLUMNS = ["ID", "Serial Number", "Action", "Performed By", "Timestamp"]


page = st.sidebar.radio(
    "Navigate",
    ["Dashboard", "Add New Item", "Record Test Result", "Review Queue", "Activity Log"]
)


if page == "Dashboard":
    st.header("Dashboard")

    items = get_all_items()
    df = pd.DataFrame(items, columns=ITEM_COLUMNS)

    if df.empty:
        st.info("No items yet. Go to 'Add New Item' to get started.")
    else:
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Items", len(df))
        col2.metric("Pending Test", len(df[df["Status"] == "Pending Test"]))
        col3.metric("Flagged for Review", len(df[df["Status"] == "Flagged for Review"]))
        col4.metric("Closed", len(df[df["Status"] == "Closed"]))

        st.subheader("Items by Decision")
        decision_counts = df[df["Decision"].notna()]["Decision"].value_counts()
        if not decision_counts.empty:
            st.bar_chart(decision_counts)
        else:
            st.write("No decisions made yet.")

        st.subheader("All Items")
        st.dataframe(df, use_container_width=True)


elif page == "Add New Item":
    st.header("Add New Item")

    with st.form("add_item_form", clear_on_submit=True):
        serial_number = st.text_input("Serial Number")
        item_type = st.selectbox("Item Type", ["Server", "PSU", "Switch", "Hard Drive"])
        warranty_status = st.selectbox("Warranty Status", ["In Warranty", "Out of Warranty"])

        submitted = st.form_submit_button("Add Item")

        if submitted:
            if serial_number.strip() == "":
                st.error("Serial number cannot be empty.")
            else:
                success, message = add_item(serial_number.strip(), item_type, warranty_status)
                if success:
                    st.success(message)
                else:
                    st.error(message)

elif page == "Record Test Result":
    st.header("Record Test Result")

    items = get_all_items()
    df = pd.DataFrame(items, columns=ITEM_COLUMNS)
    pending_items = df[df["Status"] == "Pending Test"]

    if pending_items.empty:
        st.info("No items are currently pending testing.")
    else:
        with st.form("test_result_form", clear_on_submit=True):
            serial_number = st.selectbox(
                "Select Item (Serial Number)",
                pending_items["Serial Number"].tolist()
            )
            test_result = st.selectbox("Test Result", ["Passed", "Failed", "Unknown"])

            submitted = st.form_submit_button("Submit Test Result")

            if submitted:
                success, message = record_test_result(serial_number, test_result)
                if success:
                    st.success(message)
                else:
                    st.error(message)

elif page == "Review Queue":
    st.header("Review Queue")
    st.caption("Items that didn't match any automatic rule and need a human decision.")

    flagged = get_flagged_items()
    df = pd.DataFrame(flagged, columns=ITEM_COLUMNS)

    if df.empty:
        st.success("Nothing flagged right now. All clear.")
    else:
        st.dataframe(df, use_container_width=True)


elif page == "Activity Log":
    st.header("Activity Log")
    st.caption("Every action taken in the system, most recent first.")

    logs = get_all_logs()
    df = pd.DataFrame(logs, columns=LOG_COLUMNS)
    st.dataframe(df, use_container_width=True)