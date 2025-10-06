import streamlit as st
import pandas as pd
import requests
import xmltodict
import plotly.express as px
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Ahirwal Trading Portal",
    page_icon="🔧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Tally Prime connection settings
TALLY_URL = "http://your-tally-server:9000"  # Replace with your Tally cloud URL

# Function to fetch data from Tally Prime
def fetch_tally_data(xml_request):
    headers = {'Content-Type': 'application/xml'}
    response = requests.post(TALLY_URL, data=xml_request, headers=headers)
    return xmltodict.parse(response.content)

# Function to get stock summary
def get_stock_summary():
    xml_request = """
    <ENVELOPE>
        <HEADER>
            <VERSION>1</VERSION>
            <TALLYREQUEST>Export</TALLYREQUEST>
            <TYPE>Data</TYPE>
            <ID>Stock Summary</ID>
        </HEADER>
        <BODY>
            <DESC>
                <STATICVARIABLES>
                    <SVEXPORTFORMAT>$$SysName:XML</SVEXPORTFORMAT>
                </STATICVARIABLES>
                <TDL>
                    <TDLMESSAGE>
                        <REPORT NAME="Stock Summary">
                            <FORMS>Stock Summary</FORMS>
                        </REPORT>
                    </TDLMESSAGE>
                </TDL>
            </DESC>
        </BODY>
    </ENVELOPE>
    """
    return fetch_tally_data(xml_request)

# Function to create sales order in Tally
def create_sales_order(customer_name, items, amounts):
    xml_request = f"""
    <ENVELOPE>
        <HEADER>
            <TALLYREQUEST>Import Data</TALLYREQUEST>
        </HEADER>
        <BODY>
            <IMPORTDATA>
                <REQUESTDESC>
                    <REPORTNAME>All Masters</REPORTNAME>
                </REQUESTDESC>
                <REQUESTDATA>
                    <TALLYMESSAGE>
                        <VOUCHER>
                            <DATE>{datetime.now().strftime('%Y%m%d')}</DATE>
                            <VOUCHERTYPENAME>Sales</VOUCHERTYPENAME>
                            <PARTYLEDGERNAME>{customer_name}</PARTYLEDGERNAME>
                            <ALLLEDGERENTRIES.LIST>
                                <LEDGERNAME>{items[0]}</LEDGERNAME>
                                <AMOUNT>{amounts[0]}</AMOUNT>
                            </ALLLEDGERENTRIES.LIST>
                        </VOUCHER>
                    </TALLYMESSAGE>
                </REQUESTDATA>
            </IMPORTDATA>
        </BODY>
    </ENVELOPE>
    """
    return fetch_tally_data(xml_request)

# Sidebar navigation
st.sidebar.title("🔧 Ahirwal Trading")
page = st.sidebar.radio("Navigate", [
    "Dashboard",
    "Product Catalog",
    "Place Order",
    "My Orders",
    "Quotation Request",
    "Payment",
    "Reports"
])

# Dashboard Page
if page == "Dashboard":
    st.title("Welcome to Ahirwal Trading Portal")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Orders", "156", "+12%")
    with col2:
        st.metric("Pending Payments", "₹2.4L", "-5%")
    with col3:
        st.metric("Available Products", "2,847", "+23")
    with col4:
        st.metric("Credit Balance", "₹8.5L", "₹1.2L")
    
    st.subheader("Recent Orders")
    # Fetch recent orders from Tally
    orders_df = pd.DataFrame({
        'Order ID': ['ORD001', 'ORD002', 'ORD003'],
        'Date': ['2025-10-01', '2025-10-03', '2025-10-05'],
        'Amount': ['₹45,000', '₹78,900', '₹23,400'],
        'Status': ['Delivered', 'In Transit', 'Processing']
    })
    st.dataframe(orders_df, use_container_width=True)

# Product Catalog Page
elif page == "Product Catalog":
    st.title("Product Catalog")
    
    # Search and filter
    col1, col2 = st.columns([3, 1])
    with col1:
        search_term = st.text_input("Search products", placeholder="Enter product name, brand, or code")
    with col2:
        category = st.selectbox("Category", [
            "All Categories",
            "Cutting Tools",
            "Power Tools",
            "Hand Tools",
            "Bearings",
            "Fasteners",
            "Lubricants"
        ])
    
    # Sample product data (replace with Tally data)
    products = pd.DataFrame({
        'Product Code': ['FP-001', 'BOS-PD-234', 'TAP-HT-089'],
        'Product Name': ['Forbes Drill Bit Set', 'Bosch Angle Grinder', 'Taparia Wrench Set'],
        'Brand': ['Forbes', 'Bosch', 'Taparia'],
        'Category': ['Cutting Tools', 'Power Tools', 'Hand Tools'],
        'Stock': [156, 45, 234],
        'Price': ['₹2,450', '₹8,900', '₹1,200']
    })
    
    st.dataframe(products, use_container_width=True)
    
    # Product details on selection
    selected_product = st.selectbox("Select product for details", products['Product Name'])
    if st.button("Add to Cart"):
        st.success(f"{selected_product} added to cart!")

# Place Order Page
elif page == "Place Order":
    st.title("Place New Order")
    
    with st.form("order_form"):
        customer_name = st.text_input("Customer Name")
        customer_type = st.selectbox("Customer Type", [
            "Dealer (Bulk Discount)",
            "Manufacturer",
            "Contractor",
            "Walk-in Customer"
        ])
        
        st.subheader("Add Items")
        num_items = st.number_input("Number of items", min_value=1, max_value=20, value=1)
        
        items = []
        for i in range(num_items):
            col1, col2, col3 = st.columns([2, 1, 1])
            with col1:
                item = st.text_input(f"Item {i+1}", key=f"item_{i}")
            with col2:
                qty = st.number_input(f"Quantity", min_value=1, key=f"qty_{i}")
            with col3:
                price = st.number_input(f"Price", min_value=0.0, key=f"price_{i}")
            items.append({'item': item, 'qty': qty, 'price': price})
        
        delivery_type = st.radio("Delivery Type", [
            "Counter Pickup",
            "Local Delivery (Own Vehicle)",
            "Courier",
            "Transport Company"
        ])
        
        payment_type = st.radio("Payment Type", [
            "Cash",
            "UPI",
            "Credit (30 days)",
            "Credit (60 days)"
        ])
        
        notes = st.text_area("Special Instructions")
        
        submitted = st.form_submit_button("Submit Order")
        if submitted:
            # Create order in Tally Prime
            st.success("Order placed successfully! Order ID: ORD" + str(datetime.now().strftime('%Y%m%d%H%M')))
            st.balloons()

# Quotation Request Page
elif page == "Quotation Request":
    st.title("Request Quotation")
    
    with st.form("quotation_form"):
        company_name = st.text_input("Company Name")
        contact_person = st.text_input("Contact Person")
        email = st.text_input("Email")
        phone = st.text_input("Phone Number")
        
        st.subheader("Product Requirements")
        requirements = st.text_area("List your requirements (one per line)")
        
        quantity_type = st.selectbox("Quantity Type", [
            "Small Order (< 10 items)",
            "Medium Order (10-50 items)",
            "Bulk Order (> 50 items)"
        ])
        
        delivery_location = st.text_input("Delivery Location")
        timeline = st.selectbox("Required Timeline", [
            "Urgent (1-2 days)",
            "Standard (3-7 days)",
            "Flexible (> 7 days)"
        ])
        
        submitted = st.form_submit_button("Submit Quotation Request")
        if submitted:
            st.success("Quotation request submitted! You will receive our quote within 2 hours.")

# My Orders Page
elif page == "My Orders":
    st.title("My Orders")
    
    status_filter = st.multiselect("Filter by Status", [
        "Processing",
        "Confirmed",
        "Packed",
        "Dispatched",
        "In Transit",
        "Delivered",
        "Cancelled"
    ])
    
    # Sample orders (fetch from Tally)
    orders = pd.DataFrame({
        'Order ID': ['ORD20251001', 'ORD20251003', 'ORD20251005'],
        'Date': ['2025-10-01', '2025-10-03', '2025-10-05'],
        'Items': [5, 12, 3],
        'Amount': ['₹45,000', '₹78,900', '₹23,400'],
        'Status': ['Delivered', 'In Transit', 'Processing'],
        'Tracking': ['DTDC1234', 'BLUEDART5678', '-']
    })
    
    st.dataframe(orders, use_container_width=True)
    
    # Order details
    selected_order = st.selectbox("View Order Details", orders['Order ID'])
    if st.button("Show Details"):
        st.subheader(f"Order Details: {selected_order}")
        st.write("**Items:**")
        st.write("1. Forbes Drill Bit Set × 10 - ₹24,500")
        st.write("2. Bosch Angle Grinder × 2 - ₹17,800")
        st.write("**Delivery Address:** Plot 45, Industrial Area, Sector 5")
        st.write("**Payment Status:** Paid")

# Payment Page
elif page == "Payment":
    st.title("Payment Portal")
    
    tab1, tab2, tab3 = st.tabs(["Make Payment", "Payment History", "Credit Summary"])
    
    with tab1:
        st.subheader("Outstanding Invoices")
        
        invoices = pd.DataFrame({
            'Invoice No': ['INV2025001', 'INV2025003', 'INV2025007'],
            'Date': ['2025-09-15', '2025-09-22', '2025-09-28'],
            'Amount': ['₹45,000', '₹78,900', '₹23,400'],
            'Due Date': ['2025-10-15', '2025-10-22', '2025-10-28'],
            'Status': ['Due in 9 days', 'Due in 16 days', 'Due in 22 days']
        })
        
        st.dataframe(invoices, use_container_width=True)
        
        selected_invoices = st.multiselect("Select invoices to pay", invoices['Invoice No'])
        
        if selected_invoices:
            total = sum([float(invoices[invoices['Invoice No'] == inv]['Amount'].values[0].replace('₹','').replace(',','')) for inv in selected_invoices])
            st.metric("Total Amount", f"₹{total:,.0f}")
            
            payment_method = st.radio("Payment Method", ["UPI", "Bank Transfer", "Cheque"])
            
            if payment_method == "UPI":
                st.image("https://via.placeholder.com/200x200?text=QR+Code", width=200)
                st.write("Scan QR code to pay")
                utr = st.text_input("Enter UTR Number after payment")
            
            if st.button("Confirm Payment"):
                st.success("Payment recorded successfully!")
    
    with tab2:
        st.subheader("Payment History")
        history = pd.DataFrame({
            'Date': ['2025-09-25', '2025-09-18', '2025-09-10'],
            'Invoice': ['INV2024998', 'INV2024985', 'INV2024972'],
            'Amount': ['₹67,800', '₹45,600', '₹89,200'],
            'Method': ['UPI', 'Bank Transfer', 'Cheque'],
            'Status': ['✓ Cleared', '✓ Cleared', '✓ Cleared']
        })
        st.dataframe(history, use_container_width=True)
    
    with tab3:
        st.subheader("Credit Summary")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Credit Limit", "₹10,00,000")
        with col2:
            st.metric("Used Credit", "₹1,47,300")
        with col3:
            st.metric("Available Credit", "₹8,52,700")
        
        st.progress(0.147)

# Reports Page
elif page == "Reports":
    st.title("Reports & Analytics")
    
    report_type = st.selectbox("Select Report", [
        "Sales Summary",
        "Purchase Summary",
        "Stock Report",
        "Customer Ledger",
        "Supplier Ledger",
        "GST Reports"
    ])
    
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("From Date")
    with col2:
        end_date = st.date_input("To Date")
    
    if st.button("Generate Report"):
        # Fetch data from Tally Prime and display
        st.subheader(f"{report_type} Report")
        
        # Sample data visualization
        dates = pd.date_range(start_date, end_date, freq='D')
        sales = pd.DataFrame({
            'Date': dates,
            'Sales': [45000 + i*1000 for i in range(len(dates))]
        })
        
        fig = px.line(sales, x='Date', y='Sales', title='Daily Sales Trend')
        st.plotly_chart(fig, use_container_width=True)
        
        if st.button("Download as Excel"):
            st.success("Report downloaded successfully!")

# Footer
st.sidebar.markdown("---")
st.sidebar.info("""
**Ahirwal Trading & Mill Store**  
Since 2001  
📞 Contact: +91-XXXXXXXXXX  
📧 Email: info@ahirwaltrading.com
""")
