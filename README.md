# Mini‑app PVP (La Terraza 2025)

- Productos **agrupados por secciones** tal y como en tu carta.
- **Margen por sección** editable (hoja `data/category_margins.csv` o en la propia app).
- Cálculo de **PVP** solo cuando cargues **facturas** → se estiman costes netos (sin IVA) y mermas.
- IVA por artículo editable (10% servicio, 21% retail si aplica).

## Ejecutar
```
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Flujo rápido
1) **Sube fotos de facturas** → confirma proveedor, IVA, líneas (ingrediente, cantidad, coste con IVA).
2) **Edita mermas** en `Ingredientes` si lo deseas.
3) **Revisa márgenes por sección** (sidebar) o cámbialos uno a uno.
4) **Precios**: verás coste por ración (con merma), precio sin IVA para margen objetivo y **PVP** con IVA.
