import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import datetime
import json

st.set_page_config(page_title="Admin - Dear Audréa", layout="wide")

MENU_FILE = Path("menu.csv")
ORDERS_FILE = Path("orders.csv")
ADMIN_PASSWORD = "123audrey"

# ---------------- Helper functions ----------------
def load_menu():
    if MENU_FILE.exists():
        return pd.read_csv(MENU_FILE)
    else:
        return pd.DataFrame(columns=["produk","harga"])

def save_menu(df):
    df.to_csv(MENU_FILE, index=False)

def load_orders():
    if ORDERS_FILE.exists():
        df = pd.read_csv(ORDERS_FILE)
        # Pastikan ada kolom 'items'
        if 'items' not in df.columns:
            def make_items(row):
                return json.dumps([{
                    "produk": row.get("produk",""),
                    "harga": row.get("harga",0),
                    "quantity": row.get("quantity",0),
                    "subtotal": row.get("subtotal",0)
                }])
            df['items'] = df.apply(make_items, axis=1)
        return df
    else:
        return pd.DataFrame(columns=["nama","phone","alamat","tanggal_dikirim",
                                     "pengiriman","items","total_harga","tanggal_order","status"])

def save_orders(df):
    df.to_csv(ORDERS_FILE, index=False)

# ---------------- Login Admin ----------------
if 'admin_logged_in' not in st.session_state:
    st.session_state['admin_logged_in'] = False

if not st.session_state['admin_logged_in']:
    st.markdown("<h2 style='text-align:center;color:#3f1f02;'>Masukkan Password Admin</h2>", unsafe_allow_html=True)
    password = st.text_input("", type="password", placeholder="Password...", key="pw_input")
    if password == ADMIN_PASSWORD:
        st.session_state['admin_logged_in'] = True
        st.success("✅ Login berhasil! Silakan pilih menu di sidebar.")
    elif password != "":
        st.error("❌ Password salah")

# ---------------- Admin Panel ----------------
if st.session_state['admin_logged_in']:
    st.markdown("<h1 style='color:#3f1f02;'>Admin Dashboard - Dear Audréa</h1>", unsafe_allow_html=True)

    # Sidebar navigation
    page = st.sidebar.radio("Menu Admin", ["Dashboard", "Orders", "Menu Management"])

    # ---------------- Dashboard ----------------
    if page == "Dashboard":
        st.subheader("Ringkasan Orders")

        orders = load_orders()
        orders['tanggal_order'] = pd.to_datetime(orders['tanggal_order'])
        orders['tanggal_dikirim'] = pd.to_datetime(orders['tanggal_dikirim'])

        # Filter tanggal
        filter_date = st.date_input("Pilih tanggal order", value=datetime.today())
        filtered_orders = orders[orders['tanggal_order'].dt.date == filter_date]

        status_counts = filtered_orders['status'].value_counts().to_dict()
        total_orders_today = len(filtered_orders)

        # Cards per status
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Order Hari Ini", total_orders_today)
        col2.metric("Pending", status_counts.get("Pending",0))
        col3.metric("Diproses", status_counts.get("Diproses",0))
        col4.metric("Selesai", status_counts.get("Selesai",0))

        st.write("---")
        st.subheader("Pendapatan")
        # Filter pilihan
        time_filter = st.selectbox("Filter Pendapatan", ["Semua Waktu", "Per Tahun", "Per Bulan", "Per Hari"])
        total_income = 0
        if not orders.empty:
            if time_filter == "Semua Waktu":
                total_income = orders["total_harga"].sum()
            elif time_filter == "Per Tahun":
                year = st.number_input("Tahun", min_value=2000, max_value=datetime.now().year, value=datetime.now().year)
                total_income = orders[orders['tanggal_order'].dt.year == year]["total_harga"].sum()
            elif time_filter == "Per Bulan":
                year = st.number_input("Tahun", min_value=2000, max_value=datetime.now().year, value=datetime.now().year, key="bulan_year")
                month = st.number_input("Bulan", min_value=1, max_value=12, value=datetime.now().month)
                total_income = orders[(orders['tanggal_order'].dt.year==year)&(orders['tanggal_order'].dt.month==month)]["total_harga"].sum()
            elif time_filter == "Per Hari":
                sel_date = st.date_input("Tanggal", value=datetime.today(), key="pendapatan_day")
                total_income = orders[orders['tanggal_order'].dt.date==sel_date]["total_harga"].sum()
        st.metric("Total Pendapatan", f"Rp {total_income:,}")

        st.write("---")
        st.subheader("Penjualan Produk")
        # Pilih periode
        prod_filter = st.selectbox("Filter Penjualan Produk", ["Semua Waktu", "Per Tahun", "Per Bulan", "Per Hari"], key="prod_filter")
        prod_orders = orders.copy()
        if not orders.empty:
            if prod_filter == "Per Tahun":
                year = st.number_input("Tahun", min_value=2000, max_value=datetime.now().year, value=datetime.now().year, key="prod_year")
                prod_orders = prod_orders[prod_orders['tanggal_order'].dt.year==year]
            elif prod_filter == "Per Bulan":
                year = st.number_input("Tahun", min_value=2000, max_value=datetime.now().year, value=datetime.now().year, key="prod_month_year")
                month = st.number_input("Bulan", min_value=1, max_value=12, value=datetime.now().month, key="prod_month")
                prod_orders = prod_orders[(prod_orders['tanggal_order'].dt.year==year)&(prod_orders['tanggal_order'].dt.month==month)]
            elif prod_filter == "Per Hari":
                sel_date = st.date_input("Tanggal", value=datetime.today(), key="prod_day")
                prod_orders = prod_orders[prod_orders['tanggal_order'].dt.date==sel_date]

        # Buat tabel produk terjual
        product_list = []
        for _, order in prod_orders.iterrows():
            try:
                items = json.loads(order['items'])
            except:
                items = []
            for item in items:
                product_list.append({
                    "Produk": item["produk"],
                    "Quantity": item["quantity"],
                    "Subtotal": item["subtotal"]
                })
        if product_list:
            product_df = pd.DataFrame(product_list)
            product_summary = product_df.groupby("Produk").sum().reset_index()
            st.dataframe(product_summary, use_container_width=True)
        else:
            st.info("Belum ada penjualan di periode ini.")

    # ---------------- Orders ----------------
    elif page == "Orders":
        st.subheader("Daftar Order Masuk")
        orders = load_orders()
        if orders.empty:
            st.info("Belum ada order")
        else:
            # Dropdown pilih customer
            customer_names = orders['nama'].unique()
            selected_customer = st.selectbox("Pilih Customer", customer_names)
            customer_orders = orders[orders['nama']==selected_customer]

            for idx, order in customer_orders.iterrows():
                st.markdown(f"**Order Tanggal:** {order['tanggal_order']}")
                st.markdown(f"- Nomor: {order['phone']}")
                st.markdown(f"- Alamat: {order['alamat']}")
                st.markdown(f"- Tanggal Kirim: {order['tanggal_dikirim']}")
                st.markdown(f"- Metode Pengiriman: {order['pengiriman']}")
                st.markdown(f"- Status: {order['status']}")
                
                try:
                    items = json.loads(order['items'])
                    for item in items:
                        st.markdown(f"  - {item['produk']} x{item['quantity']} (Rp {item['subtotal']:,})")
                except:
                    st.markdown("  - Tidak ada detail item")
                
                # Hapus order
                if st.button(f"❌ Hapus Order {idx}", key=f"del_order_{idx}"):
                    orders.drop(idx, inplace=True)
                    save_orders(orders)
                    st.success("Order berhasil dihapus!")
                    st.experimental_rerun()

    # ---------------- Menu Management ----------------
    elif page == "Menu Management":
        st.subheader("Kelola Menu Produk")
        menu = load_menu()
        if menu.empty:
            st.info("Menu kosong")
        else:
            for i, row in menu.iterrows():
                col1, col2, col3 = st.columns([3,2,1])
                with col1:
                    st.markdown(f"**{row['produk']}**")
                with col2:
                    menu.at[i, "harga"] = st.number_input(f"Harga {row['produk']}", value=row['harga'], key=f"price_{i}")
                with col3:
                    if st.button(f"❌ Hapus", key=f"del_{i}"):
                        menu.drop(i, inplace=True)
                        save_menu(menu)
                        st.success(f"{row['produk']} berhasil dihapus!")
                        st.experimental_rerun()

            if st.button("💾 Update Harga Semua", key="update_all"):
                save_menu(menu)
                st.success("✅ Harga berhasil diperbarui!")

        st.write("---")
        st.subheader("Tambah Produk Baru")
        new_name = st.text_input("Nama Produk Baru", key="new_name")
        new_price = st.number_input("Harga Produk Baru", min_value=0, key="new_price")
        if st.button("➕ Tambah Produk", key="add_product"):
            if new_name.strip() != "":
                menu = pd.concat([menu, pd.DataFrame([{"produk": new_name, "harga": new_price}])], ignore_index=True)
                save_menu(menu)
                st.success(f"{new_name} berhasil ditambahkan!")
                st.experimental_rerun()
            else:
                st.warning("Nama produk tidak boleh kosong")
