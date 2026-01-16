import streamlit as st
import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from io import BytesIO
from urllib.parse import quote

SHEET_ID = "1uUxjzD8muPgq6iRbsQxKFDDUh6fD-t2JSNhVQ6GZ4O0"

@st.cache_data
@st.cache_data
def load_sheet(sheet_name):
    safe_sheet_name = quote(sheet_name)

    url = (
        f"https://docs.google.com/spreadsheets/d/{SHEET_ID}"
        f"/gviz/tq?tqx=out:csv&sheet={safe_sheet_name}"
    )

    df = pd.read_csv(url, engine="python")
    df.columns = df.columns.str.strip().str.upper()
    return df


st.markdown(
    """
    <style>
    /* Change cursor to pointer on selectbox */
    div[data-baseweb="select"] {
        cursor: pointer;
    }

    div[data-baseweb="select"] * {
        cursor: pointer;
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.title("📄 Prepaid Code Generator")

# ✅ Load customers from Customers sheet
customers_df = load_sheet("Customers")

if "CUSTOMER" not in customers_df.columns:
    st.error("Sheet 'Customers' must contain a CUSTOMER column")
    st.stop()

customers = customers_df["CUSTOMER"].dropna().tolist()

customer = st.selectbox("Select customer", customers)
num_codes = st.number_input("Number of codes", min_value=1, step=1)

if st.button("Generate PDF"):
    df = load_sheet(customer)

    if "CODE" not in df.columns:
        st.error("Customer sheet must contain a CODE column")
        st.stop()

    if num_codes > len(df):
        st.error("Not enough codes available")
        st.stop()

    codes = df["CODE"].iloc[:num_codes].tolist()

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)

    y = A4[1] - 50
    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, y, f"Customer: {customer}")
    y -= 30

    for i, code in enumerate(codes, 1):
        pdf.drawString(50, y, f"{i}. {code}")
        y -= 20
        if y < 50:
            pdf.showPage()
            y = A4[1] - 50

    pdf.save()
    buffer.seek(0)

    st.download_button(
        "⬇️ Download PDF",
        buffer,
        file_name=f"{customer}_codes.pdf",
        mime="application/pdf"
    )
