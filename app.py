# Ahirwal Trading - Professional B2B Self-Service Portal
# Definitive Version with error fixes and complete pages.

import streamlit as st
import pandas as pd
from pathlib import Path
import urllib.parse

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Ahirwal B2B Portal",
    page_icon="🛠️",
    layout="wide"
)

# --- STYLING ---
st.markdown("""
<style>
    .stApp { padding-top: 1rem; }
    .st-emotion-cache-16txtl3 { padding: 1rem 2rem; }
    h1, h2, h3 { color: #003366; } /* Ahirwal Blue */
    .highlight-card {
        background-color: #FFFFFF;
        border: 1px solid #E0E0E0;
        border-radius: 8px;
        padding: 20px;
        text-align: center;
        transition: box-shadow .3s;
        height: 100%;
    }
    .highlight-card:hover {
        box-shadow: 0 4px 15px 0 rgba(0,0,0,0.1);
    }
    .whatsapp-button {
        position: fixed;
        bottom: 25px;
        right: 25px;
        background-color: #25D366;
        color: white !important;
        padding: 12px;
        border-radius: 50%;
        box-shadow: 2px 2px 8px rgba(0,0,0,0.3);
        z-index: 1000;
        font-size: 24px;
        line-height: 1;
        text-decoration: none;
    }
</style>
""", unsafe_allow_html=True)

# --- DATA LOADING AND CLEANING ---
@st.cache_data(ttl=300)
def load_data(filepath):
    try:
        xls = pd.ExcelFile(filepath)
        data = {
            'homepage': xls.parse("HomePage"),
            'products': xls.parse("SimpleProducts"),
            'brands': xls.parse("Brands") if "Brands" in xls.sheet_names else pd.DataFrame(),
            'franchise': xls.parse("Franchise") if "Franchise" in xls.sheet_names else pd.DataFrame(),
            'customers': xls.parse("Customers"),
            'price_tiers': xls.parse("PriceTiers"),
            'featured': xls.parse("Featured", header=None)
        }
        
        tiers_df = data['price_tiers']
        tiers_df['discount_percentage'] = tiers_df['discount_percentage'].apply(lambda x: x / 100 if x > 1 else x)
        data['price_tiers'] = tiers_df

        featured_df = data['featured']
        featured_df.columns = ['product_sku', 'col2', 'image_url']
        featured_df = featured_df[['product_sku', 'image_url']]
        
        products_df = data['products']
        products_df = products_df.rename(columns={'category_name': 'category', 'product_name': 'name', 'base_units': 'units', 'stock_level': 'stock', 'base_rate': 'rate'})
        products_with_images = pd.merge(products_df, featured_df, on='product_sku', how='left')
        data['products'] = products_with_images
        
        data['customers'] = pd.merge(data['customers'], data['price_tiers'], left_on='price_tier_name', right_on='tier_name')

        return data
    except Exception as e:
        st.error(f"Fatal Error: Could not load or process database.xlsx. Details: {e}")
        return None

# --- AUTHENTICATION & SESSION MANAGEMENT ---
def show_login_form(customers_df):
    st.header("Login / Sign Up")
    with st.form("credentials_form"):
        username = st.text_input("Registered Business Name")
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Login", use_container_width=True, type="primary"):
            try:
                # This uses secrets.toml for security. Make sure you have the file.
                if username in st.secrets["passwords"] and st.secrets["passwords"][username] == password:
                    st.session_state.user_logged_in = True
                    user_details = customers_df[customers_df['customer_name'] == username].iloc[0]
                    st.session_state.user_details = user_details.to_dict()
                    st.session_state.current_page = "Dashboard"
                    st.session_state.rfq_cart = []
                    st.rerun()
                else: 
                    st.error("😕 Username not found or password incorrect")
            except Exception:
                st.error("Authentication system error. Ensure you have a secrets.toml file configured.")

# --- PAGE RENDERING FUNCTIONS ---
def render_header(is_logged_in):
    cols = st.columns([1, 4])
    with cols[0]:
        st.image("https://placehold.co/200x60/003366/FFFFFF?text=AHIRWAL", use_container_width=True) # FIX
    with cols[1]:
        menu_items = ["Home", "Products", "Brands", "RFQ", "Franchise", "About Us", "Contact"]
        if is_logged_in:
            menu_items.insert(0, "Dashboard")
            menu_items.append("Logout")
        else:
            menu_items.append("Login / Sign Up")
        
        # Use a unique key for the radio button based on login state to prevent conflicts
        selected = st.radio("Navigation", menu_items, key=f"nav_{is_logged_in}", horizontal=True, label_visibility="collapsed")
        
        if selected == "Logout":
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()
        elif selected != st.session_state.current_page:
            st.session_state.current_page = selected
            st.rerun()

def render_sidebar():
    user_info = st.session_state['user_details']
    with st.sidebar:
        st.subheader(f"Welcome,")
        st.title(f"{user_info['customer_name']}")
        st.markdown("---")
        st.metric("Your Pricing Tier", user_info['price_tier_name'])
        st.metric("Your Discount", f"{user_info['discount_percentage']:.0%}")
        st.markdown("---")
        st.header("RFQ Summary")
        if not st.session_state.get('rfq_cart', []):
            st.info("Your RFQ list is empty.")
        else:
            st.metric("Items in RFQ", len(st.session_state.rfq_cart))

def render_home_page(content_df):
    content = content_df.set_index('key')['value'].to_dict()
    st.markdown(f"<div style='background-color:#f0f2f5; padding: 4rem; text-align:center; border-radius:10px; border: 1px solid #ddd;'>"
                f"<h1>{content.get('headline', '')}</h1></div>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    cols = st.columns(4)
    cols[0].markdown(f"<div class='highlight-card'><h3>{content.get('highlight1_val', '')}</h3><p>{content.get('highlight1_desc', '')}</p></div>", unsafe_allow_html=True)
    cols[1].markdown(f"<div class='highlight-card'><h3>{content.get('highlight2_val', '')}</h3><p>{content.get('highlight2_desc', '')}</p></div>", unsafe_allow_html=True)
    cols[2].markdown(f"<div class='highlight-card'><h3>{content.get('highlight3_val', '')}</h3><p>{content.get('highlight3_desc', '')}</p></div>", unsafe_allow_html=True)
    cols[3].markdown(f"<div class='highlight-card'><h3>{content.get('highlight4_val', '')}</h3><p>{content.get('highlight4_desc', '')}</p></div>", unsafe_allow_html=True)

def render_product_catalogue(products_df, is_logged_in):
    st.header("Product Catalogue")
    categories = ["All"] + sorted(products_df['category'].unique().tolist())
    selected_category = st.selectbox("Filter by Category", categories)
    
    filtered_products = products_df if selected_category == "All" else products_df[products_df['category'] == selected_category]
    
    for _, row in filtered_products.iterrows():
        with st.container(border=True):
            col1, col2, col3 = st.columns([1, 3, 1])
            with col1: 
                if pd.notna(row['image_url']):
                    st.image(row['image_url'], use_container_width=True) # FIX
                else:
                    st.image("https://placehold.co/150x150/eee/ccc?text=No+Image", use_container_width=True) # FIX
            with col2:
                st.subheader(row['name'])
                st.caption(f"Brand: {row.get('brand','N/A')} | SKU: {row['product_sku']}")
                st.write(row.get('description', 'No description available.'))
            with col3:
                if is_logged_in:
                    st.metric("Your Price", f"₹{row['rate'] * (1 - st.session_state.user_details['discount_percentage']):,.2f}")
                    qty = st.number_input("Qty", min_value=1, step=1, key=f"qty_{row['product_sku']}")
                    if st.button("Add to RFQ", key=f"add_{row['product_sku']}", use_container_width=True):
                        st.session_state.rfq_cart.append({'name': row['name'], 'sku': row['product_sku'], 'qty': qty})
                        st.toast(f"Added {row['name']} to your RFQ list.")
                else:
                    st.info("Login to see prices and request a quote.")

def render_rfq_page():
    st.header("Request For Quotation (RFQ)")
    col1, col2 = st.columns(2)
    
    cart_items = st.session_state.get('rfq_cart', [])

    with col1:
        with st.form("rfq_form"):
            user_details = st.session_state.get('user_details', {})
            name = st.text_input("Name*", value=user_details.get('customer_name', ''))
            company = st.text_input("Company Name*", value=user_details.get('customer_name', ''))
            gst = st.text_input("GST No.")
            location = st.text_input("Location*")
            delivery = st.selectbox("Delivery Preference*", ["Courier", "Transport", "Pickup"])
            uploaded_file = st.file_uploader("Upload PO / Requirement List (optional)")
            
            if st.form_submit_button("Submit RFQ", use_container_width=True, type="primary"):
                if not name or not company or not location:
                    st.warning("Please fill in all required fields.")
                elif not cart_items:
                    st.warning("Your RFQ cart is empty. Please add products first.")
                else:
                    rfq_text = f"New RFQ from *{company}*:\n\n*Contact:* {name}\n*Location:* {location}\n*GST:* {gst}\n*Delivery:* {delivery}\n\n*Items in Cart:*\n"
                    for item in cart_items:
                        rfq_text += f"- {item['name']} (SKU: {item['sku']}, Qty: {item['qty']})\n"
                    encoded_message = urllib.parse.quote(rfq_text)
                    whatsapp_url = f"https://wa.me/919891286714?text={encoded_message}"
                    st.success("RFQ Prepared! Click the button below to send it via WhatsApp.")
                    st.link_button("📲 Send RFQ via WhatsApp", whatsapp_url, use_container_width=True)
    with col2:
        st.subheader("Items in Your RFQ")
        if cart_items:
            for i, item in enumerate(cart_items):
                st.text(f"- {item['name']} (Quantity: {item['qty']})")
        else:
            st.info("Your RFQ list is empty. Add items from the 'Products' page.")

def render_brands_page(brands_df):
    st.header("Brands We Deal In")
    st.write("We are proud to be authorized dealers and partners for India's leading industrial brands.")
    if brands_df.empty:
        st.warning("Brand information is not available in the database.")
        return
        
    for i in range(0, len(brands_df), 5):
        row_brands = brands_df.iloc[i:i+5]
        cols = st.columns(5)
        for j, (_, brand) in enumerate(row_brands.iterrows()):
            with cols[j]:
                st.image(brand['logo_url'], use_container_width=True, caption=brand['brand_name']) # FIX

def render_franchise_page(franchise_df):
    st.header("Become a Franchise Partner")
    if franchise_df.empty:
        st.warning("Franchise information is not available.")
        return
    content = franchise_df.set_index('key')['value'].to_dict()
    st.write(content.get('description', ''))
    st.info(f"**Model:** {content.get('model', '')}")
    with st.form("franchise_form"):
        st.subheader("Apply Now")
        name = st.text_input("Name*")
        city = st.text_input("City*")
        investment = st.selectbox("Investment Readiness*", ["< 5 Lakhs", "5-10 Lakhs", "10-20 Lakhs", "> 20 Lakhs"])
        if st.form_submit_button("Submit Application", use_container_width=True, type="primary"):
             st.success("Thank you for your interest! We will review your application and contact you shortly.")

# --- NEW FULLY-WORKING PAGES ---
def render_about_us_page():
    st.header("About Ahirwal Trading")
    st.image("https://placehold.co/1200x400/003366/FFFFFF?text=Our+Commitment+to+Excellence", use_container_width=True)
    st.write("""
    Established with a vision to become the most reliable B2B partner for industrial supplies in India, Ahirwal Trading has grown into a leading distributor of high-quality industrial goods. Our journey began in Gurugram, Haryana, with a small team of dedicated professionals and a commitment to sourcing only the best products for our clients.

    Today, we are proud to be authorized dealers for over 50+ leading national and international brands, offering a comprehensive catalogue of over 10,000 SKUs across various categories including power tools, safety equipment, bearings, abrasives, and more.
    """)

    st.subheader("Our Mission")
    st.write("Our mission is to empower businesses by providing a seamless, efficient, and transparent procurement process. We strive to deliver not just products, but solutions that enhance productivity, ensure safety, and drive growth for our partners.")

    st.subheader("Why Choose Us?")
    st.markdown("""
    - **Quality Assurance:** Every product in our portfolio is genuine and sourced directly from manufacturers, ensuring you receive only the best.
    - **Competitive Pricing:** Through our strategic partnerships and tiered pricing model, we offer exceptional value to our clients.
    - **Reliable Delivery:** With a robust logistics network, we ensure timely delivery of supplies across India.
    - **Expert Support:** Our team possesses deep industry knowledge and is always ready to assist you with technical queries and product selection.
    """)

def render_contact_page():
    st.header("Get In Touch")
    
    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("Contact Form")
        with st.form("contact_form"):
            name = st.text_input("Your Name*")
            company = st.text_input("Company Name")
            email = st.text_input("Your Email*")
            message = st.text_area("Your Message*", height=150)
            submitted = st.form_submit_button("Send Message", use_container_width=True, type="primary")
            if submitted:
                if not name or not email or not message:
                    st.warning("Please fill in all required fields.")
                else:
                    # In a real app, you would email this data or save it.
                    st.success("Thank you for your message! We will get back to you shortly.")
    
    with col2:
        st.subheader("Our Office")
        st.markdown("""
        **Ahirwal Trading Pvt. Ltd.** Plot 123, Udyog Vihar, Phase IV  
        Gurugram, Haryana, 122016  
        India

        ---
        **📧 Email:** [sales@ahirwaltrading.com](mailto:sales@ahirwaltrading.com)  
        **📞 Phone:** [+91 98912 86714](tel:+919891286714)  
        **💬 WhatsApp:** [Chat with us](https://wa.me/919891286714)
        """)

    st.subheader("Find Us on the Map")
    # Using a generic map of Gurugram for demonstration
    st.components.v1.html("""
    <iframe src="https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d224345.8361284895!2d76.9248454215449!3d28.42288647051461!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x390d19d582e38859%3A0x2cf5fe8e5c64b1e!2sGurugram%2C%20Haryana!5e0!3m2!1sen!2sin!4v1668283626932!5m2!1sen!2sin" 
    width="100%" height="450" style="border:0;" allowfullscreen="" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
    """, height=460)

# --- MAIN APP LOGIC ---
# Floating WhatsApp button
st.markdown('<a href="https://wa.me/919891286714" class="whatsapp-button" target="_blank">💬</a>', unsafe_allow_html=True)

excel_file_path = Path(__file__).parent / "database.xlsx"
all_data = load_data(excel_file_path)

if all_data:
    # Initialize session state variables
    if "current_page" not in st.session_state: st.session_state.current_page = "Home"
    if "user_logged_in" not in st.session_state: st.session_state.user_logged_in = False
    if 'rfq_cart' not in st.session_state: st.session_state.rfq_cart = []
    
    is_logged_in = st.session_state.user_logged_in
    
    if is_logged_in:
        render_sidebar()

    main_container = st.container()
    with main_container:
        render_header(is_logged_in)
        st.markdown("---")
        
        page = st.session_state.current_page

        # --- Refactored and Centralized Page Routing ---
        if page == "Login / Sign Up":
            show_login_form(all_data['customers'])
        elif page == "Home":
            render_home_page(all_data['homepage'])
        elif page == "Products":
            render_product_catalogue(all_data['products'], is_logged_in)
        elif page == "Brands":
            render_brands_page(all_data['brands'])
        elif page == "RFQ":
            render_rfq_page()
        elif page == "Franchise":
            render_franchise_page(all_data['franchise'])
        elif page == "About Us":
            render_about_us_page()
        elif page == "Contact":
            render_contact_page()
        elif page == "Dashboard" and is_logged_in:
            st.header(f"Welcome to your Dashboard, {st.session_state.user_details['customer_name']}")
            st.info("Order History, Quotation Requests, and Credit Ledger would be displayed here.")
        else:
            # Fallback to home page if a page is invalid or requires login
            st.session_state.current_page = "Home"
            st.rerun()
