# Patrones Agénticos para Corredora de Bolsa

Demostración interactiva de los 6 patrones agénticos principales aplicados al dominio de trading e inversiones financieras.

Basado en *"Patrones agénticos principales en agentes LLM (2025)"*.

## 📊 Vista General

Esta aplicación presenta cada patrón agéntico con ejemplos prácticos del mundo real aplicados a una corredora de bolsa:

1. **🔴 Patrón Reactivo** - Alertas de mercado en tiempo real
2. **🔵 Patrón Deliberativo** - Análisis profundo de inversiones con LLM
3. **🟢 Patrón Plan-and-Execute** - Diseño de estrategias de inversión
4. **🟡 Patrón Herramientas Embebidas** - APIs financieras (YFinance, análisis técnico)
5. **🟣 Patrón Reflexivo** - Optimización iterativa de portafolios
6. **🟠 Patrón Multi-Agente** - Comité de inversión (fundamental + técnico + riesgo)

## 🚀 Inicio Rápido

### Prerequisitos

- Python 3.12 o superior
- [uv](https://docs.astral.sh/uv/) para manejo de dependencias
- Gemini API Key (obtener en [Google AI Studio](https://ai.google.dev/))

### Instalación

```bash
# Clonar el repositorio
git clone <repo-url>
cd agentic-patterns-examples

# Configurar API key
cp .env.example .env
# Editar .env y agregar tu GEMINI_API_KEY

# Instalar dependencias
uv sync

# Ejecutar la aplicación
uv run python main.py
```

La aplicación se abrirá en tu navegador en `http://localhost:7860`

## 📈 Descripción de Patrones

### 🔴 Patrón Reactivo - Alertas de Mercado
- **Caso de uso**: Sistema de alertas automáticas para traders
- **Características**: Respuesta inmediata, sin memoria, basado en eventos
- **Ejemplo**: Alertas de caída, subida, volumen anormal con datos reales de YFinance
- **Diagrama**: Arquitectura de detección de eventos y respuesta

### 🔵 Patrón Deliberativo - Análisis de Inversión
- **Caso de uso**: Análisis completo para decisiones de inversión
- **Características**: Razonamiento multi-paso con Gemini, mantiene estado
- **Ejemplo**: Análisis técnico + fundamental + sentimiento + sectorial + riesgos
- **Diagrama**: Pipeline de 6 pasos con integración LLM

### 🟢 Patrón Plan-and-Execute - Estrategias de Inversión
- **Caso de uso**: Diseño de portafolios completos
- **Características**: Planificación explícita antes de ejecución
- **Ejemplo**: Estrategias conservadoras, agresivas, de dividendos con asset allocation
- **Diagrama**: Fases de planificación e implementación

### 🟡 Patrón Herramientas - APIs Financieras
- **Caso de uso**: Análisis cuantitativo con datos reales
- **Características**: Integración con YFinance, NumPy, Pandas
- **Herramientas**:
  - `stock_price()`: Precios en tiempo real
  - `technical_indicators()`: RSI, MACD, medias móviles
  - `portfolio_analysis()`: Volatilidad, diversificación
  - `sector_comparison()`: Benchmarking sectorial
- **Diagrama**: Arquitectura de selección y ejecución de tools

### 🟣 Patrón Reflexivo - Optimización de Portafolio
- **Caso de uso**: Portfolio management con autocrítica
- **Características**: Genera → Evalúa con Gemini → Mejora
- **Ejemplo**: Optimización iterativa en 3 pasos desde big tech hasta portafolio balanceado
- **Diagrama**: Loop de generación, reflexión y mejora

### 🟠 Patrón Multi-Agente - Comité de Inversión
- **Caso de uso**: Decisiones de inversión consensuadas
- **Características**: 3 agentes especializados + orquestador
- **Agentes**:
  - Analista Fundamental: P/E, ROE, valuación + análisis Gemini
  - Analista Técnico: RSI, MA, señales
  - Gestor de Riesgo: VaR, volatilidad, beta
- **Diagrama**: Arquitectura de colaboración multi-agente

## 🛠 Stack Tecnológico

- **UI Framework**: Gradio 5.0+
- **LLM**: Gemini 2.0 Flash Experimental (vía LiteLLM)
- **Market Data**: YFinance API
- **Análisis**: Pandas, NumPy
- **Diagramas**: Mermaid → PNG (generados con mermaid-cli)
- **Python**: 3.12
- **Package Manager**: uv

## 📁 Estructura del Proyecto

```
agentic-patterns-examples/
├── main.py                 # Aplicación principal Gradio
├── diagrams/              # Diagramas PNG de arquitectura
│   ├── 1-reactive.png
│   ├── 2-deliberative.png
│   ├── 3-plan-execute.png
│   ├── 4-tools.png
│   ├── 5-reflective.png
│   └── 6-multiagent.png
├── .env                   # API keys (no versionado)
├── .env.example          # Template de configuración
├── pyproject.toml        # Dependencias del proyecto
└── README.md
```

## 🎓 Uso Educacional

Este proyecto está diseñado para enseñanza y aprendizaje de patrones agénticos en contexto financiero. Cada tab incluye:

- Descripción del patrón y características clave
- Diagrama visual de arquitectura (PNG)
- Cuándo usar el patrón
- Ejemplo funcional con datos reales
- Renderizado Markdown para legibilidad

## ⚙️ Configuración

### Variables de Entorno

Crea un archivo `.env` en la raíz del proyecto:

```bash
GEMINI_API_KEY=your_api_key_here
```

### Generar Diagramas (Opcional)

Si necesitas regenerar los diagramas PNG:

```bash
# Instalar mermaid-cli
npm install -g @mermaid-js/mermaid-cli

# Generar imágenes
cd diagrams
for file in *.mmd; do
    mmdc -i "$file" -o "${file%.mmd}.png" -b transparent -w 1200
done
```

## 💡 Características Destacadas

- **Datos reales**: Integración con YFinance para precios, indicadores y fundamentales
- **LLM integration**: Gemini 2.0 para análisis cualitativo y decisiones
- **Visualizaciones**: Diagramas de arquitectura en cada patrón
- **Markdown rendering**: Outputs formateados para mejor legibilidad
- **Interfaz profesional**: Tema Gradio Soft optimizado para presentaciones

## ⚠️ Advertencia

Los datos de mercado son reales, pero las recomendaciones generadas son **solo para fines educativos**. No constituyen asesoría financiera.

## 📚 Referencias

Basado en el documento: *"Patrones agénticos principales en agentes LLM (2025)"*

## 🤝 Contribuciones

Este es un proyecto educacional. Sugerencias y mejoras son bienvenidas.

## 📄 Licencia

Proyecto educacional - uso libre para enseñanza y aprendizaje.
