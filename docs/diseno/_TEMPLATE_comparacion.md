---
domain: tech
type: reference
proyecto: chatbot
estilo: <estilo>
---

# Comparación: estilo <estilo> vs Chatbot de datos

## Resumen

## Tokens: Chatbot hoy vs estilo <estilo>

| Token | Chatbot (de facto) | <estilo> | Delta | Comentario |
|---|---|---|---|---|
| `--color-primary` | … | … | … | … |
(las 56 filas del contrato, en el orden de `knowledge/estilos/README.md` de Sue)

## Diferencias por dimensión

### Tipografía
### Color
### Contraste
### Espaciado
### Layout
### Componentes
(bullets fijos, en este orden: título + caption del dataset · expander de ejemplos · mensaje de usuario
(`st.chat_message("user")`) · mensaje del asistente (`st.chat_message("assistant")`) · gráfico (PNG
matplotlib: paleta, título, ejes, grilla, figsize) · texto de la explicación · `st.chat_input` ·
spinner "Analizando..." · avisos (`st.warning` / `st.error`) · contenedor y ancho de página
(`layout="centered"`) · fondo y superficie secundaria)

## Recomendaciones

### REC-<estilo>-01 — <título corto>
- **Qué cambiar:** …
- **Archivos:** `.streamlit/config.toml` | `app.py` | `src/chatbot/ui_theme.py` | `src/chatbot/charts.py` (uno o más, relativos a la raíz del repo)
- **Esfuerzo:** S
- **Impacto:** productor=alto · evaluador=medio · grafico=bajo · chat=ninguno
- **Dimensión:** tipografía
- **Riesgo:** …
(mínimo 5, máximo 12 RECs, numeradas consecutivas con dos dígitos; `Esfuerzo` ∈ {S, M, L}; cada valor de
`Impacto` ∈ {alto, medio, bajo, ninguno}; `Dimensión` ∈ {tipografía, color, contraste, espaciado, layout,
componentes}; `Archivos` solo dentro de la superficie de HANK-ADR-021)

## Aptitud del estilo para el Chatbot

**Puntaje:** N/5

(justificación contra los objetivos: productor / evaluador / gráfico + explicación / hilo de chat / superficie HANK-ADR-021)

## Fuentes leídas
