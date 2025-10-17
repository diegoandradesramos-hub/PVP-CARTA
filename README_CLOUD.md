# Despliegue en Streamlit Cloud (listo para iPhone)

## Qué necesitas
- Cuenta gratuita en GitHub
- Cuenta gratuita en Streamlit Cloud

## Pasos (5 minutos)
1. **Sube esta carpeta a GitHub** (botón "Add file" → "Upload files" → arrastra todo el contenido).
2. Entra en **https://share.streamlit.io** y pulsa **"Deploy an app"**.
3. Conecta con tu GitHub y elige el repo y la rama donde subiste la app.
4. Pon `app.py` como *Main file* y pulsa **Deploy**.
5. Te dará una **URL pública**. Ábrela desde tu **iPhone** (Safari/Chrome).

## Uso desde iPhone
- En la sección **"Subir facturas (foto)"**, toca *"Elegir archivos"* → selecciona **Cámara** o **Fototeca**.
- La app calcula precios **cuando existan costes** (tras subir facturas).
- Los datos se guardan en la carpeta `data/` del servidor (persisten mientras la app esté activa).

## Persistencia opcional (para no perder datos al reiniciar)
- Podemos conectar **Google Drive / Supabase / S3** para guardar `purchases.csv`, `ingredient_yields.csv`, etc.
- Dímelo y te preparo una versión con conexión segura (con `st.secrets`).

¡Listo!