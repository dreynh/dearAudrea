import pandas as pd
from pathlib import Path
from datetime import datetime
import json

MENU_FILE = Path("menu.csv")
ORDERS_FILE = Path("orders.csv")

# --- MENU ---
def load_menu():
    """Load menu CSV, return DataFrame"""
    if MENU_FILE.exists():
        return pd.read_csv(MENU_FILE)
    else:
        return pd.DataFrame(columns=["produk","harga","image"])

def save_menu(df):
    """Save DataFrame ke menu CSV"""
    df.to_csv(MENU_FILE, index=False)

def add_menu_item(produk, harga, image=""):
    df = load_menu()
    df = pd.concat([df, pd.DataFrame([{"produk": produk, "harga": harga, "image": image}])], ignore_index=True)
    save_menu(df)

def delete_menu_item(produk):
    df = load_menu()
    df = df[df["produk"] != produk]
    save_menu(df)

# --- ORDERS ---
def load_orders():
    """Load orders CSV, parsing 'items' JSON string jadi list"""
    if ORDERS_FILE.exists():
        df = pd.read_csv(ORDERS_FILE)
        if "items" in df.columns:
            df["items"] = df["items"].apply(lambda x: json.loads(x) if pd.notnull(x) else [])
        return df
    else:
        return pd.DataFrame(columns=[
            "nama","phone","alamat","tanggal_dikirim","pengiriman",
            "items","total_harga","tanggal_order","status"
        ])

def save_orders(df):
    """Simpan DataFrame ke CSV orders"""
    df_copy = df.copy()
    if "items" in df_copy.columns:
        df_copy["items"] = df_copy["items"].apply(lambda x: json.dumps(x) if isinstance(x, list) else x)
    df_copy.to_csv(ORDERS_FILE, index=False)

def append_order(order_data):
    """Tambahkan 1 order ke CSV"""
    df = load_orders()
    df = pd.concat([df, pd.DataFrame([order_data])], ignore_index=True)
    save_orders(df)

# --- ANALYTICS / SUMMARY ---
def orders_by_status(status="Pending"):
    """Return orders filtered by status"""
    df = load_orders()
    if "status" in df.columns:
        return df[df["status"] == status]
    return df

def total_income(period="all"):
    """Hitung total pendapatan. period = 'day','month','year','all'"""
    df = load_orders()
    if df.empty:
        return 0
    df["tanggal_order"] = pd.to_datetime(df["tanggal_order"])
    now = datetime.now()
    if period == "day":
        df = df[df["tanggal_order"].dt.date == now.date()]
    elif period == "month":
        df = df[df["tanggal_order"].dt.month == now.month]
    elif period == "year":
        df = df[df["tanggal_order"].dt.year == now.year]
    return df["total_harga"].sum() if "total_harga" in df.columns else 0

def sales_per_product():
    """Return dict produk -> total quantity terjual"""
    df = load_orders()
    result = {}
    for items_list in df.get("items", []):
        for item in items_list:
            name = item["produk"]
            qty = item["quantity"]
            result[name] = result.get(name, 0) + qty
    return result
