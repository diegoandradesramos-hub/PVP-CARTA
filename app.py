
import streamlit as st
import pandas as pd
import numpy as np
import yaml, os
from PIL import Image
import re

try:
    import pytesseract
    OCR_AVAILABLE = True
except Exception:
    OCR_AVAILABLE = False

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
SETTINGS_PATH = os.path.join(DATA_DIR, "settings.yaml")

def load_csv(name, **kwargs):
    path = os.path.join(DATA_DIR, name)
    if os.path.exists(path):
        return pd.read_csv(path, **kwargs)
    return pd.DataFrame()

@st.cache_data
def load_settings():
    with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

SET = load_settings()
currency = SET.get("currency_symbol","€")
iva_def = SET.get("iva_defaults", {"food_service":0.10,"beverage_service":0.10,"retail":0.21})
default_margin = float(SET.get("default_target_margin", 0.70))
overhead_default = float(SET.get("overhead_per_portion", 0.0))

st.set_page_config(page_title="PVP La Terraza 2025", page_icon="🍽️", layout="wide")
st.title("PVP La Terraza 2025")

# Load data
ingredients = load_csv("ingredient_yields.csv")
category_margins = load_csv("category_margins.csv")
recipes = load_csv("recipes.csv")
recipe_lines = load_csv("recipe_lines.csv")
purchases = load_csv("purchases.csv")

with st.sidebar:
    st.header("Margen por sección")
    st.caption("Este margen se aplica a los productos de esa sección si el producto no tiene margen propio.")
    if category_margins.empty:
        category_margins = pd.DataFrame({"category":[],"target_margin":[]})
    category_margins = st.data_editor(category_margins, num_rows="dynamic", use_container_width=True, key="catmarg")
    st.session_state["category_margins"] = category_margins

    st.header("IVA por defecto")
    col1,col2,col3 = st.columns(3)
    iva_food = col1.number_input("Comida (servicio)", 0.0, 0.3, float(iva_def.get("food_service",0.10)), 0.01, format="%.2f")
    iva_bev  = col2.number_input("Bebida (servicio)", 0.0, 0.3, float(iva_def.get("beverage_service",0.10)), 0.01, format="%.2f")
    iva_ret  = col3.number_input("Retail", 0.0, 0.3, float(iva_def.get("retail",0.21)), 0.01, format="%.2f")

    overhead = st.number_input("Overhead por ración (€)", 0.0, 50.0, float(overhead_default), 0.10, format="%.2f")
    st.caption("Tip: repercute alquiler/luz/personal como coste fijo por ración si lo deseas.")

st.markdown("### 1) Subir facturas (foto)")
files = st.file_uploader("Arrastra JPG/PNG. La app intenta leer totales e IVA. Añade líneas de compra para cada foto.", type=["jpg","jpeg","png"], accept_multiple_files=True)

def parse_invoice_text(image):
    text = ""
    if OCR_AVAILABLE:
        try:
            text = pytesseract.image_to_string(image, lang="spa")
        except Exception:
            text = ""
    # heuristics
    data = {}
    m = re.search(r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})', text)
    data["date"] = m.group(1) if m else ""
    data["invoice_no"] = ""
    data["supplier"] = ""
    if "21%" in text:
        data["iva_rate"] = 0.21
    elif "10%" in text:
        data["iva_rate"] = 0.10
    else:
        data["iva_rate"] = 0.10
    return data

new_rows = []
if files:
    for f in files:
        try:
            img = Image.open(f)
        except Exception:
            continue
        with st.expander(f"Factura: {f.name}"):
            st.image(img, use_column_width=True)
            parsed = parse_invoice_text(img)
            col1,col2,col3,col4 = st.columns(4)
            supplier = col1.text_input("Proveedor", parsed["supplier"], key=f"supp_{f.name}")
            date = col2.text_input("Fecha (DD/MM/AAAA)", parsed["date"], key=f"date_{f.name}")
            inv = col3.text_input("Nº factura", parsed["invoice_no"], key=f"inv_{f.name}")
            iva_rate = col4.number_input("IVA aplicado", 0.0, 0.3, float(parsed["iva_rate"]), 0.01, key=f"iva_{f.name}", format="%.2f")
            st.markdown("**Añade líneas** (ingrediente, cantidad, unidad, coste total con IVA)")
            ingr = st.text_input("Ingrediente", key=f"ingr_{f.name}")
            qty = st.number_input("Cantidad", 0.0, 1e6, 1.0, 0.1, key=f"qty_{f.name}")
            unit = st.text_input("Unidad (kg, L, unit)", "kg", key=f"unit_{f.name}")
            total = st.number_input("Coste total con IVA (€)", 0.0, 1e9, 0.0, 0.1, key=f"tot_{f.name}")
            if st.button(f"Añadir línea {f.name}"):
                new_rows.append({"date":date,"supplier":supplier,"ingredient":ingr,"qty":qty,"unit":unit,"total_cost_gross":total,"iva_rate":iva_rate,"invoice_no":inv})

if new_rows:
    purchases = pd.concat([purchases, pd.DataFrame(new_rows)], ignore_index=True)
    purchases.to_csv(os.path.join(DATA_DIR,"purchases.csv"), index=False, encoding="utf-8")

st.dataframe(purchases, use_container_width=True)

st.markdown("### 2) Ingredientes y merma (rendimiento usable)")
ingredients = st.data_editor(ingredients, num_rows="dynamic", use_container_width=True, key="ingr_editor")
ingredients.to_csv(os.path.join(DATA_DIR,"ingredient_yields.csv"), index=False, encoding="utf-8")

st.markdown("### 3) Productos agrupados por sección")
st.caption("IVA y margen por producto pueden editarse aquí si necesitas excepciones.")
if recipes.empty:
    st.info("No hay productos cargados.")
else:
    recipes = st.data_editor(recipes, num_rows="dynamic", use_container_width=True, key="rec_editor")
    recipes.to_csv(os.path.join(DATA_DIR,"recipes.csv"), index=False, encoding="utf-8")

st.markdown("### 4) Ingredientes por producto (BOM)")
recipe_lines = st.data_editor(recipe_lines, num_rows="dynamic", use_container_width=True, key="bom_editor")
recipe_lines.to_csv(os.path.join(DATA_DIR,"recipe_lines.csv"), index=False, encoding="utf-8")

st.markdown("### 5) Pricing (se actualiza al tener costes de compras)")

def compute_cost_helper(purchases, yields):
    if purchases.empty:
        return pd.DataFrame(columns=["ingredient","unit","avg_unit_net_cost","usable_yield","effective_cost"])
    df = purchases.copy()
    df["cost_net"] = df["total_cost_gross"] / (1.0 + df["iva_rate"].fillna(0.10))
    df["unit_net_cost"] = df["cost_net"] / df["qty"].replace(0, np.nan)
    agg = df.groupby(["ingredient","unit"], as_index=False).apply(
        lambda g: pd.Series({"avg_unit_net_cost": np.average(g["unit_net_cost"], weights=g["qty"])})
    ).reset_index(drop=True)
    y = yields[["ingredient","unit","usable_yield"]].drop_duplicates()
    out = agg.merge(y, on=["ingredient","unit"], how="left")
    out["usable_yield"] = out["usable_yield"].fillna(1.0)
    out["effective_cost"] = out["avg_unit_net_cost"] / out["usable_yield"].replace(0, np.nan)
    return out

helper = compute_cost_helper(purchases, ingredients)
st.subheader("Costes netos medios (ajustados por merma)")
st.dataframe(helper, use_container_width=True)

# Map category -> margin
cat_margin_map = {row["category"]: float(row["target_margin"]) for _,row in st.session_state["category_margins"].iterrows() if pd.notna(row["target_margin"])}

# Compute pricing
def compute_pricing(recipes, lines, helper, overhead):
    cost_map = {(row["ingredient"], row["unit"]): row["effective_cost"] for _,row in helper.iterrows()}
    rows = []
    for _, r in recipes.iterrows():
        item_key = r["item_key"]
        iva = float(r["iva_rate"]) if pd.notna(r["iva_rate"]) else iva_def.get("food_service",0.10)
        # margin priority: item -> category -> default
        margin = None
        if pd.notna(r.get("target_margin")) and str(r.get("target_margin")).strip()!="":
            try:
                margin = float(r["target_margin"])
            except:
                margin = None
        if margin is None:
            margin = cat_margin_map.get(r["category"], default_margin)
        item_lines = lines[lines["item_key"]==item_key]
        cost_ing = 0.0
        for _, ln in item_lines.iterrows():
            c = cost_map.get((ln["ingredient"], ln["unit"]), np.nan)
            if pd.isna(c): 
                continue
            cost_ing += c * float(ln["qty_per_portion"])
        cost_total = cost_ing + overhead
        price_excl = (cost_total / (1.0 - margin)) if (1.0 - margin) > 0 else np.nan
        pvp = price_excl * (1.0 + iva) if pd.notna(price_excl) else np.nan
        achieved = (price_excl - cost_total)/price_excl if (pd.notna(price_excl) and price_excl>0) else np.nan
        rows.append({
            "Sección": r["category"],
            "Producto": r["display_name"],
            "IVA": iva,
            "Margen aplicado": margin,
            "Coste ingredientes": cost_ing,
            "Overhead": overhead,
            "Coste total": cost_total,
            "Precio sin IVA": price_excl,
            "PVP": pvp,
            "Margen logrado": achieved
        })
    return pd.DataFrame(rows)

pricing = compute_pricing(recipes, recipe_lines, helper, overhead)

if helper.empty:
    st.info("Sube al menos una factura y añade líneas de compra para que el PVP se calcule con costes reales.")
else:
    pr = pricing.copy()
    pr["IVA"] = pr["IVA"].map(lambda x: f"{x*100:.0f}%")
    pr["Margen aplicado"] = pr["Margen aplicado"].map(lambda x: f"{x*100:.0f}%")
    money_cols = ["Coste ingredientes","Overhead","Coste total","Precio sin IVA","PVP"]
    for c in money_cols:
        pr[c] = pr[c].map(lambda x: f"{x:.2f}{currency}" if pd.notna(x) else "")
    st.dataframe(pr.sort_values(["Sección","Producto"]), use_container_width=True)

