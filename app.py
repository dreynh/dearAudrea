import streamlit as st
from datetime import datetime
import json
from sheets_utils import load_menu, append_order

st.set_page_config(page_title="Dear Audréa", layout="wide")

# --- Branding / About Us ---
st.markdown(
    """
    <h1 style='text-align:center;'>
        <span style='font-family:Allura; color:#3f1f02;'>Dear</span>
        <span style='font-family:Playfair Display; color:#3f1f02;'> Audréa</span>
    </h1>
    """,
    unsafe_allow_html=True
)

st.markdown(
    "<p style='text-align:center; font-family:Playfair Display; color:#3f1f02; max-width:700px; margin:auto;'>"
    "Little moments of sweetness, made with love. Discover our cookies, brownies, breads and more — "
    "all crafted elegantly to make your day special."
    "</p>", unsafe_allow_html=True
)
st.write("---")

# --- Menu Section ---
st.subheader("Menu Produk")
menu_df = load_menu()
if menu_df.empty:
    st.info("Menu belum tersedia")
else:
    for i, row in menu_df.iterrows():
        st.markdown(
            f"<div style='display:flex; align-items:center; gap:20px; padding:10px; border-radius:10px; background-color:#faf6f0;'>"
            f"<div style='flex:1'><b>{row['produk']}</b></div>"
            f"<div style='flex:1'>Rp {row['harga']:,}</div>"
            f"</div>", unsafe_allow_html=True
        )

st.write("---")

# --- Order Section ---
st.subheader("Form Order")
with st.form("order_form"):
    # Customer info
    name = st.text_input("Nama Pemesan")
    phone = st.text_input("Nomor WA / Telepon")
    address = st.text_area("Alamat Lengkap")
    delivery_date = st.date_input("Tanggal Dikirim", min_value=datetime.today())
    delivery_method = st.selectbox("Metode Pengiriman", ["JNE", "GoSend", "GrabExpress", "Ambil di Tempat"])

    st.markdown("**Pilih Menu Produk**")
    order_items = []
    total_harga = 0
    for i, row in menu_df.iterrows():
        qty = st.number_input(f"{row['produk']} (Rp {row['harga']:,})", min_value=0, value=0, key=f"qty_{i}")
        if qty > 0:
            subtotal = qty * row['harga']
            order_items.append({
                "produk": row['produk'],
                "harga": row['harga'],
                "quantity": qty,
                "subtotal": subtotal
            })
            total_harga += subtotal

    st.markdown(f"**Total Harga:** Rp {total_harga:,}")
    submitted = st.form_submit_button("Submit Order")

if submitted:
    if name.strip() == "" or phone.strip() == "" or address.strip() == "" or not order_items:
        st.warning("Isi semua data dan pilih minimal 1 produk")
    else:
        # Buat dict order
        order_data = {
            "nama": name,
            "phone": phone,
            "alamat": address,
            "tanggal_dikirim": delivery_date.strftime("%Y-%m-%d"),
            "pengiriman": delivery_method,
            "items": order_items,  # simpan list items, nanti sheets_utils.py bakal json.dumps
            "total_harga": total_harga,
            "tanggal_order": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "status": "Pending"
        }
        append_order(order_data)
        st.success("Order berhasil dikirim!")
        st.balloons()

st.write("---")

# --- Contact Section ---
st.subheader("Hubungi Kami")
st.markdown("""
- Instagram: [@dearaudrea](https://instagram.com/dearaudrea)
- WhatsApp: +62 812-3456-7890
""")
