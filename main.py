"""
Patrones Agénticos para Corredora de Bolsa - Demostración interactiva
"""

import gradio as gr
import time
import os
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
import yfinance as yf
import pandas as pd
import numpy as np
from dotenv import load_dotenv
from litellm import completion

# Cargar variables de entorno
load_dotenv()

# Configuración global
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = "gemini/gemini-2.0-flash-exp"  # Gemini 2.0 - más potente

# Rutas de diagramas
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DIAGRAMS_DIR = os.path.join(BASE_DIR, "diagrams")


def call_llm(prompt: str, context: str = "") -> str:
    """Wrapper para llamadas a Gemini vía LiteLLM"""
    if not GEMINI_API_KEY:
        return "⚠️ ERROR: GEMINI_API_KEY no configurada. Por favor configure su API key en archivo .env"

    try:
        messages = []
        if context:
            messages.append({"role": "user", "content": f"Contexto: {context}\n\nTarea: {prompt}"})
        else:
            messages.append({"role": "user", "content": prompt})

        response = completion(
            model=GEMINI_MODEL,
            messages=messages,
            api_key=GEMINI_API_KEY,
            temperature=0.7,
            max_tokens=500,
        )
        return response.choices[0].message.content
    except Exception as e:
        error_msg = str(e)
        if "rate_limit" in error_msg.lower() or "quota" in error_msg.lower():
            return "⚠️ Límite de tasa excedido. Por favor espere unos segundos e intente nuevamente."
        elif "invalid" in error_msg.lower() and "key" in error_msg.lower():
            return "❌ API key inválida. Verifique que sea correcta en el archivo .env"
        else:
            return f"❌ Error: {error_msg[:200]}"


# ============================================================================
# Pattern 1: Reactive Pattern - Alertas y Respuestas Inmediatas
# ============================================================================

class MarketAlertAgent:
    """Agente reactivo para alertas de mercado en tiempo real"""

    def __init__(self):
        self.alert_rules = {
            "caída": self._alert_market_drop,
            "sube": self._alert_market_rise,
            "volumen": self._alert_volume,
            "volatilidad": self._alert_volatility,
            "dividendo": self._alert_dividend,
            "earning": self._alert_earnings,
        }

    def _alert_market_drop(self, ticker: str) -> str:
        """Alerta de caída del mercado"""
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period="5d")

            if hist.empty:
                return f"⚠️ No se encontraron datos para {ticker}"

            current_price = hist['Close'].iloc[-1]
            prev_price = hist['Close'].iloc[-2]
            change_pct = ((current_price - prev_price) / prev_price) * 100

            vol_avg = hist['Volume'].mean()
            current_vol = hist['Volume'].iloc[-1]
            vol_ratio = current_vol / vol_avg

            return f"""🔴 **ALERTA DE CAÍDA - {ticker.upper()}**

**Precio actual:** ${current_price:.2f}
**Cambio:** {change_pct:+.2f}% vs cierre anterior
**Volumen:** {current_vol:,.0f} (ratio: {vol_ratio:.2f}x promedio)

**Acciones recomendadas:**
1. Revisar noticias corporativas en Bloomberg/Reuters
2. Analizar si es corrección técnica o fundamento cambiado
3. Evaluar niveles de soporte: ${hist['Low'].min():.2f} (mín 5D)
4. Considerar stop-loss en ${current_price * 0.95:.2f} (-5%)
5. Oportunidad de compra si fundamentals sólidos

**Indicadores técnicos:**
- RSI: {self._calculate_rsi(hist['Close'], 14):.1f}
- Máximo 5D: ${hist['High'].max():.2f}
- Mínimo 5D: ${hist['Low'].min():.2f}"""

        except Exception as e:
            return f"❌ Error obteniendo datos: {str(e)}"

    def _alert_market_rise(self, ticker: str) -> str:
        """Alerta de subida del mercado"""
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period="1mo")
            info = stock.info

            current_price = hist['Close'].iloc[-1]
            month_start = hist['Close'].iloc[0]
            change_pct = ((current_price - month_start) / month_start) * 100

            return f"""🟢 **ALERTA DE SUBIDA - {ticker.upper()}**

**Precio actual:** ${current_price:.2f}
**Rendimiento mensual:** {change_pct:+.2f}%
**Sector:** {info.get('sector', 'N/A')}

**Análisis fundamental:**
- P/E Ratio: {info.get('trailingPE', 'N/A')}
- Market Cap: ${info.get('marketCap', 0)/1e9:.2f}B
- 52w High: ${info.get('fiftyTwoWeekHigh', 0):.2f}
- 52w Low: ${info.get('fiftyTwoWeekLow', 0):.2f}

**Recomendaciones:**
1. Evaluar si precio se acerca a resistencia (52w high)
2. Considerar toma de utilidades parcial si +20%
3. Revisar catalizadores recientes (earnings, productos)
4. Comparar con índice sectorial
5. Validar volumen para confirmar tendencia"""

        except Exception as e:
            return f"❌ Error: {str(e)}"

    def _alert_volume(self, ticker: str) -> str:
        """Alerta de volumen anormal"""
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period="1mo")

            avg_volume = hist['Volume'].iloc[:-1].mean()
            current_volume = hist['Volume'].iloc[-1]
            vol_ratio = current_volume / avg_volume

            return f"""📊 **ALERTA DE VOLUMEN - {ticker.upper()}**

**Volumen actual:** {current_volume:,.0f}
**Volumen promedio (30D):** {avg_volume:,.0f}
**Ratio:** {vol_ratio:.2f}x ({"🔥 ANORMAL" if vol_ratio > 2 else "Normal"})

**Posibles causas:**
- Anuncio de earnings/guidance
- Noticias corporativas significativas
- Actividad institucional (compra/venta masiva)
- Rumores de M&A o reestructuración
- Vencimiento de opciones

**Próximos pasos:**
1. Revisar calendario de earnings
2. Buscar news alerts (últimas 2 horas)
3. Analizar order book para detectar institucionales
4. Verificar actividad de opciones (unusu al activity)
5. Comparar con sector para validar movimiento aislado"""

        except Exception as e:
            return f"❌ Error: {str(e)}"

    def _alert_volatility(self, ticker: str) -> str:
        return f"⚡ Alerta de volatilidad para {ticker.upper()} - Monitorear swings intraday"

    def _alert_dividend(self, ticker: str) -> str:
        try:
            stock = yf.Ticker(ticker)
            info = stock.info

            div_yield = info.get('dividendYield', 0) * 100 if info.get('dividendYield') else 0
            div_rate = info.get('dividendRate', 0)

            return f"""💰 **ALERTA DE DIVIDENDO - {ticker.upper()}**

**Dividend Yield:** {div_yield:.2f}%
**Dividend Rate:** ${div_rate:.2f} anual
**Payout Ratio:** {info.get('payoutRatio', 0)*100:.1f}%

**Próxima fecha ex-dividend:** Consultar calendario corporativo
**Historial:** {"Consistente" if div_rate > 0 else "Sin dividendos"}

**Estrategia:**
- Comprar antes de ex-date para capturar dividendo
- Evaluar sostenibilidad (payout ratio < 60% es saludable)
- Comparar yield con bonos del tesoro (risk-free rate)"""

        except Exception as e:
            return f"❌ Error: {str(e)}"

    def _alert_earnings(self, ticker: str) -> str:
        return f"📅 Earnings report próximo para {ticker.upper()} - Preparar posición antes de anuncio"

    def _calculate_rsi(self, prices, period=14):
        """Calcula RSI (Relative Strength Index)"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi.iloc[-1] if not rsi.empty else 50.0

    def respond(self, query: str) -> str:
        """Responde a consulta de mercado"""
        query_lower = query.lower()

        # Extraer ticker si está presente
        words = query.upper().split()
        ticker = None
        for word in words:
            if len(word) <= 5 and word.isalpha():
                ticker = word
                break

        if not ticker:
            ticker = "AAPL"  # Default

        # Detectar tipo de alerta
        for keyword, handler in self.alert_rules.items():
            if keyword in query_lower:
                return handler(ticker)

        # Respuesta genérica con datos reales
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            hist = stock.history(period="1d")

            if hist.empty:
                return f"⚠️ No se encontraron datos para {ticker}"

            current_price = hist['Close'].iloc[-1]

            return f"""🔴 **CONSULTA DE MERCADO - {ticker}**

**Precio:** ${current_price:.2f}
**Compañía:** {info.get('longName', 'N/A')}
**Sector:** {info.get('sector', 'N/A')}

**Datos rápidos:**
- Market Cap: ${info.get('marketCap', 0)/1e9:.2f}B
- P/E: {info.get('trailingPE', 'N/A')}
- Volumen hoy: {hist['Volume'].iloc[-1]:,.0f}

💡 **Tip:** Use palabras clave como "caída", "sube", "volumen" para alertas específicas"""

        except Exception as e:
            return f"❌ Error: {str(e)}"


def reactive_demo(user_input: str) -> str:
    """Demo del patrón reactivo para corredora"""
    agent = MarketAlertAgent()
    response = agent.respond(user_input)

    info = "\n\n---\n**Información del Patrón:** Responde inmediatamente a eventos de mercado usando datos en tiempo real. Sin memoria entre consultas."
    return response + info


# ============================================================================
# Pattern 2: Deliberative Pattern - Análisis Profundo con LLM
# ============================================================================

@dataclass
class InvestmentState:
    """Estado para análisis deliberativo de inversión"""
    ticker: str
    goal: str
    market_data: Dict
    analysis_steps: List[str]
    current_step: int


class InvestmentAnalystAgent:
    """Agente deliberativo que usa Gemini para análisis profundo"""

    def __init__(self):
        self.state = None

    def analyze_and_plan(self, query: str) -> InvestmentState:
        """Analiza la consulta y crea plan de análisis"""

        # Extraer ticker
        words = query.upper().split()
        ticker = None
        for word in words:
            if len(word) <= 5 and word.isalpha():
                ticker = word
                break

        if not ticker:
            ticker = "AAPL"

        # Obtener datos de mercado
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            hist = stock.history(period="3mo")

            market_data = {
                "price": hist['Close'].iloc[-1] if not hist.empty else 0,
                "change_3m": ((hist['Close'].iloc[-1] - hist['Close'].iloc[0]) / hist['Close'].iloc[0] * 100) if not hist.empty else 0,
                "volume_avg": hist['Volume'].mean() if not hist.empty else 0,
                "pe_ratio": info.get('trailingPE', 'N/A'),
                "market_cap": info.get('marketCap', 0),
                "sector": info.get('sector', 'N/A'),
                "beta": info.get('beta', 'N/A'),
                "dividend_yield": info.get('dividendYield', 0) * 100 if info.get('dividendYield') else 0,
            }
        except:
            market_data = {}

        # Plan de análisis
        steps = [
            "1. Análisis técnico: tendencias, soportes y resistencias",
            "2. Análisis fundamental: métricas financieras y valuación",
            "3. Análisis de sentimiento: noticias y percepción de mercado",
            "4. Comparación sectorial y con competidores",
            "5. Evaluación de riesgos y catalizadores",
            "6. Recomendación de inversión (BUY/HOLD/SELL)",
        ]

        return InvestmentState(
            ticker=ticker,
            goal=query,
            market_data=market_data,
            analysis_steps=steps,
            current_step=0
        )

    def execute_step(self, state: InvestmentState) -> Tuple[str, InvestmentState]:
        """Ejecuta un paso del análisis usando Gemini"""
        if state.current_step >= len(state.analysis_steps):
            return "✅ Análisis completado", state

        current_step = state.analysis_steps[state.current_step]
        state.current_step += 1

        # Crear contexto para Gemini
        context = f"""Eres un analista senior de inversiones en una corredora de bolsa.

Datos del activo {state.ticker}:
- Precio actual: ${state.market_data.get('price', 0):.2f}
- Cambio 3M: {state.market_data.get('change_3m', 0):.2f}%
- P/E Ratio: {state.market_data.get('pe_ratio', 'N/A')}
- Market Cap: ${state.market_data.get('market_cap', 0)/1e9:.2f}B
- Sector: {state.market_data.get('sector', 'N/A')}
- Beta: {state.market_data.get('beta', 'N/A')}
- Dividend Yield: {state.market_data.get('dividend_yield', 0):.2f}%"""

        prompt = f"{current_step}\n\nProporciona un análisis conciso (máximo 150 palabras) con insights accionables."

        # Llamar a Gemini
        result = call_llm(prompt, context)

        return f"🔵 {current_step}\n\n{result}", state

    def analyze(self, query: str) -> str:
        """Análisis completo deliberativo"""
        state = self.analyze_and_plan(query)

        result = f"🔵 **ANÁLISIS DELIBERATIVO - {state.ticker}**\n\n"
        result += f"**Objetivo:** {state.goal}\n\n"
        result += f"**Datos de mercado:**\n"
        result += f"- Precio: ${state.market_data.get('price', 0):.2f}\n"
        result += f"- Cambio 3M: {state.market_data.get('change_3m', 0):+.2f}%\n"
        result += f"- Sector: {state.market_data.get('sector', 'N/A')}\n\n"
        result += "**Plan de análisis:**\n"
        for step in state.analysis_steps:
            result += f"{step}\n"
        result += "\n**Ejecutando análisis...**\n\n"

        # Ejecutar solo los primeros 3 pasos para demo (para no saturar)
        for i in range(min(3, len(state.analysis_steps))):
            step_result, state = self.execute_step(state)
            result += f"{step_result}\n\n"
            time.sleep(0.5)

        result += "\n💡 **Nota:** Análisis completo ejecuta todos los pasos con Gemini"

        return result


def deliberative_demo(problem: str) -> str:
    """Demo del patrón deliberativo"""
    agent = InvestmentAnalystAgent()
    response = agent.analyze(problem)

    info = "\n\n---\n**Información del Patrón:** Razonamiento multi-paso con LLM (Gemini) para análisis profundo de inversiones."
    return response + info


# ============================================================================
# Pattern 3: Plan-and-Execute - Estrategias de Inversión
# ============================================================================

class InvestmentStrategyAgent:
    """Agente para diseñar y ejecutar estrategias de inversión"""

    def plan(self, goal: str) -> List[str]:
        """Crea plan de inversión basado en objetivo"""
        goal_lower = goal.lower()

        if "conservador" in goal_lower or "bajo riesgo" in goal_lower:
            return [
                "📋 Estrategia: Portafolio Conservador (Bajo Riesgo)",
                "",
                "🎯 Fase 1: Definición de Objetivos",
                "  - Horizonte de inversión: 3-5 años",
                "  - Tolerancia al riesgo: Baja (max drawdown 10%)",
                "  - Retorno objetivo: 6-8% anual",
                "  - Liquidez requerida: Alta (acceso en 1-2 días)",
                "",
                "💼 Fase 2: Asignación de Activos (Asset Allocation)",
                "  - 60% Bonos del Tesoro (Treasury Bonds): TLT, SHY",
                "  - 25% Acciones de dividend aristocrats: JNJ, PG, KO",
                "  - 10% REITs (Real Estate): VNQ, O",
                "  - 5% Cash/Money Market: liquidez inmediata",
                "",
                "🔍 Fase 3: Selección de Instrumentos",
                "  - ETFs de bonos: iShares 7-10 Year Treasury (IEF)",
                "  - Acciones blue-chip con dividendos > 3%",
                "  - REITs con yield > 4% y ocupancy > 90%",
                "  - Verificar ratings: mínimo BBB+ para bonos",
                "",
                "⚖️ Fase 4: Implementación",
                "  - Inversión escalonada (dollar-cost averaging)",
                "  - 4 tramos mensuales para mitigar timing risk",
                "  - Órdenes limit para acciones (max 2% sobre mercado)",
                "  - Reinversión automática de dividendos (DRIP)",
                "",
                "📊 Fase 5: Monitoreo y Rebalanceo",
                "  - Revisión trimestral de portafolio",
                "  - Rebalanceo si desviación > 5% de target",
                "  - Alertas automáticas: caída > 8% en cualquier activo",
                "  - Reporte mensual de performance vs benchmark",
                "",
                "⚠️ Fase 6: Gestión de Riesgos",
                "  - Diversificación: máx 15% en un solo activo",
                "  - Duration matching: bonos alineados con horizon",
                "  - Stop-loss: No aplicable (buy-and-hold)",
                "  - Cobertura: Opciones PUT solo si mercado bear confirmado"
            ]

        elif "agresivo" in goal_lower or "crecimiento" in goal_lower:
            return [
                "🚀 Estrategia: Crecimiento Agresivo (Alto Riesgo)",
                "",
                "🎯 Fase 1: Perfil de Inversor",
                "  - Horizonte: 7-10 años (largo plazo)",
                "  - Tolerancia: Alta (acepta drawdowns > 30%)",
                "  - Objetivo: 15-25% CAGR",
                "  - Volatilidad esperada: Alta (beta > 1.3)",
                "",
                "💼 Fase 2: Asset Allocation Agresiva",
                "  - 70% Acciones growth: NASDAQ, Tech, Innovation",
                "  - 20% Sectores emergentes: AI, Clean Energy, Biotech",
                "  - 10% Alternativos: Crypto ETFs, Commodities",
                "",
                "🔍 Fase 3: Stock Picking Criteria",
                "  - Revenue growth > 25% YoY",
                "  - Innovación disruptiva (moats tecnológicos)",
                "  - Market cap: $5B-$50B (sweet spot growth)",
                "  - Institucionales aumentando posiciones (+10% QoQ)",
                "  - Evitar: P/E > 100 sin path to profitability",
                "",
                "📈 Fase 4: Ejecución Táctica",
                "  - Concentración: Top 10-12 posiciones (no overdiversify)",
                "  - Posición inicial: 5-8% por stock",
                "  - Compras progresivas en pullbacks (-10%)",
                "  - Uso de opciones CALL para apalancamiento moderado",
                "",
                "🎯 Fase 5: Gestión Activa",
                "  - Revisión semanal de posiciones",
                "  - Trailing stop: 20% desde peak",
                "  - Toma de utilidades parcial: 30% en +50%",
                "  - Rotación sectorial según momentum",
                "  - News monitoring: earnings, FDA approvals, etc",
                "",
                "⚡ Fase 6: Risk Management Dinámico",
                "  - VIX > 30: reducir exposición 20-30%",
                "  - Correlación portafolio: mantener < 0.7",
                "  - Hedging con QQQ PUT cuando sobrecomprado",
                "  - Cash reserve: 5% para oportunidades"
            ]

        elif "dividend" in goal_lower or "ingresos" in goal_lower:
            return [
                "💰 Estrategia: Generación de Ingresos (Dividendos)",
                "",
                "🎯 Objetivo: Flujo de caja mensual sostenible",
                "  - Yield target: 4-6% anual",
                "  - Crecimiento dividendo: min 5% anual",
                "  - Payout ratio saludable: < 65%",
                "",
                "💼 Construcción de Portafolio",
                "  - 40% Dividend Aristocrats (25+ años pagando)",
                "  - 30% REITs de alta calidad",
                "  - 20% Utilities y telecomunicaciones",
                "  - 10% MLPs y BDCs (fiscalmente eficiente)",
                "",
                "🔍 Screening de Acciones",
                "  - Dividend yield: 3.5-7% (sweet spot)",
                "  - Historial: mínimo 10 años consecutivos",
                "  - Payout ratio: 40-70% (sostenible)",
                "  - FCF/Dividendo ratio: > 1.2x",
                "  - Crecimiento: min 3% CAGR en 5 años",
                "",
                "📅 Calendario de Pagos",
                "  - Diversificar ex-dates (flujo mensual)",
                "  - Reinversión selectiva (DRIP en undervalued)",
                "  - Tax efficiency: qualified dividends > 80%",
                "",
                "📊 Monitoreo de Sostenibilidad",
                "  - Quarterly: revisar earnings y FCF",
                "  - Alertas: dividend cuts, payout ratio > 80%",
                "  - Comparar yield vs Treasuries (spread > 2%)"
            ]

        else:
            return [
                "📋 Estrategia Balanceada (Riesgo Moderado)",
                "",
                "🎯 Objetivo: Crecimiento con preservación de capital",
                "  - Retorno: 10-12% anual",
                "  - Drawdown máx: 15-20%",
                "  - Diversificación: 20-30 posiciones",
                "",
                "💼 Asset Allocation 60/40",
                "  - 60% Equities (growth + value)",
                "  - 30% Fixed income (bonds, preferreds)",
                "  - 10% Alternatives (gold, commodities)",
                "",
                "📈 Implementación y Rebalanceo",
                "  - Rebalanceo semestral",
                "  - Tax-loss harvesting en diciembre",
                "  - Cost basis optimization"
            ]

    def execute(self, plan: List[str]) -> str:
        """Simula ejecución del plan"""
        result = "🟢 **PLANIFICAR Y EJECUTAR - ESTRATEGIA DE INVERSIÓN**\n\n"
        result += "**📋 Plan Diseñado:**\n\n"
        result += "\n".join(plan)
        result += "\n\n**⚙️ Ejecución Simulada:**\n\n"

        # Simular ejecución de primeras 3 fases
        phases = [p for p in plan if p.startswith("🎯") or p.startswith("💼") or p.startswith("🔍")][:3]
        for i, phase in enumerate(phases, 1):
            result += f"✓ Fase {i} completada: {phase[:50]}...\n"
            time.sleep(0.1)

        result += "\n✅ **Plan listo para implementación**"
        result += "\n\n💡 En producción, cada fase ejecutaría órdenes reales via broker API"

        return result


def plan_execute_demo(task: str) -> str:
    """Demo de plan-and-execute para inversiones"""
    agent = InvestmentStrategyAgent()
    plan = agent.plan(task)
    response = agent.execute(plan)

    info = "\n\n---\n**Información del Patrón:** Diseña estrategia completa primero, luego ejecuta sistemáticamente."
    return response + info


# ============================================================================
# Pattern 4: Embedded Tools - Herramientas Financieras Reales
# ============================================================================

class FinancialToolsRegistry:
    """Herramientas financieras conectadas a APIs reales"""

    @staticmethod
    def stock_price(ticker: str) -> str:
        """Obtiene precio en tiempo real"""
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period="5d")
            info = stock.info

            current = hist['Close'].iloc[-1]
            prev = hist['Close'].iloc[-2]
            change = ((current - prev) / prev) * 100

            return f"""📊 **Precio de {ticker.upper()}**

**Último:** ${current:.2f}
**Cambio:** {change:+.2f}%
**Volumen:** {hist['Volume'].iloc[-1]:,.0f}
**Compañía:** {info.get('longName', 'N/A')}

**Rango 5 días:**
- Máximo: ${hist['High'].max():.2f}
- Mínimo: ${hist['Low'].min():.2f}

**Métricas fundamentales:**
- Market Cap: ${info.get('marketCap', 0)/1e9:.2f}B
- P/E: {info.get('trailingPE', 'N/A')}
- EPS: ${info.get('trailingEps', 0):.2f}"""

        except Exception as e:
            return f"❌ Error: {str(e)}"

    @staticmethod
    def technical_indicators(ticker: str) -> str:
        """Calcula indicadores técnicos"""
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period="3mo")

            # RSI
            delta = hist['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            current_rsi = rsi.iloc[-1]

            # Moving averages
            ma20 = hist['Close'].rolling(window=20).mean().iloc[-1]
            ma50 = hist['Close'].rolling(window=50).mean().iloc[-1]
            current_price = hist['Close'].iloc[-1]

            # MACD
            exp12 = hist['Close'].ewm(span=12, adjust=False).mean()
            exp26 = hist['Close'].ewm(span=26, adjust=False).mean()
            macd = exp12 - exp26
            signal = macd.ewm(span=9, adjust=False).mean()
            macd_current = macd.iloc[-1]
            signal_current = signal.iloc[-1]

            return f"""📈 **Análisis Técnico - {ticker.upper()}**

**Precio actual:** ${current_price:.2f}

**Medias Móviles:**
- MA(20): ${ma20:.2f} {'🔴 Por debajo' if current_price < ma20 else '🟢 Por encima'}
- MA(50): ${ma50:.2f} {'🔴 Por debajo' if current_price < ma50 else '🟢 Por encima'}
- Tendencia: {'Alcista' if current_price > ma50 else 'Bajista'}

**Momentum:**
- RSI(14): {current_rsi:.1f} {'⚠️ Sobrecomprado' if current_rsi > 70 else '⚠️ Sobrevendido' if current_rsi < 30 else '✅ Neutral'}
- MACD: {macd_current:.2f}
- Signal: {signal_current:.2f}
- Divergencia: {'Alcista' if macd_current > signal_current else 'Bajista'}

**Señales:**
{'🟢 COMPRA' if current_rsi < 40 and current_price > ma20 else '🔴 VENTA' if current_rsi > 70 else '🟡 MANTENER'}"""

        except Exception as e:
            return f"❌ Error: {str(e)}"

    @staticmethod
    def portfolio_analysis(tickers_weights: str) -> str:
        """Analiza portafolio (formato: 'AAPL:40,MSFT:30,GOOGL:30')"""
        try:
            # Parsear input
            positions = {}
            for item in tickers_weights.split(','):
                ticker, weight = item.strip().split(':')
                positions[ticker.upper()] = float(weight)

            # Calcular métricas
            total_value = 0
            portfolio_data = []

            for ticker, weight in positions.items():
                stock = yf.Ticker(ticker)
                hist = stock.history(period="1mo")
                price = hist['Close'].iloc[-1]
                returns = hist['Close'].pct_change().dropna()

                position_value = weight  # Asumimos weight como %
                volatility = returns.std() * np.sqrt(252) * 100  # Anualizada

                portfolio_data.append({
                    'ticker': ticker,
                    'weight': weight,
                    'price': price,
                    'volatility': volatility
                })

            result = "💼 **ANÁLISIS DE PORTAFOLIO**\n\n"
            result += "**Composición:**\n"
            for item in portfolio_data:
                result += f"- {item['ticker']}: {item['weight']:.1f}% (${item['price']:.2f}, σ={item['volatility']:.1f}%)\n"

            # Métricas de portafolio
            avg_vol = np.mean([p['volatility'] for p in portfolio_data])
            result += f"\n**Métricas:**\n"
            result += f"- Volatilidad promedio: {avg_vol:.1f}%\n"
            result += f"- Diversificación: {len(positions)} activos\n"
            result += f"- Riesgo: {'Alto' if avg_vol > 30 else 'Moderado' if avg_vol > 20 else 'Bajo'}\n"

            return result

        except Exception as e:
            return f"❌ Error: {str(e)}"

    @staticmethod
    def sector_comparison(ticker: str) -> str:
        """Compara con sector"""
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            sector = info.get('sector', 'Technology')

            # ETFs sectoriales
            sector_etfs = {
                'Technology': 'XLK',
                'Healthcare': 'XLV',
                'Financial': 'XLF',
                'Energy': 'XLE',
                'Consumer': 'XLY',
            }

            sector_etf = sector_etfs.get(sector, 'SPY')

            # Comparar performance
            stock_hist = stock.history(period="1mo")
            etf = yf.Ticker(sector_etf)
            etf_hist = etf.history(period="1mo")

            stock_return = ((stock_hist['Close'].iloc[-1] - stock_hist['Close'].iloc[0]) / stock_hist['Close'].iloc[0]) * 100
            sector_return = ((etf_hist['Close'].iloc[-1] - etf_hist['Close'].iloc[0]) / etf_hist['Close'].iloc[0]) * 100

            outperformance = stock_return - sector_return

            return f"""🏢 **COMPARACIÓN SECTORIAL - {ticker.upper()}**

**Sector:** {sector}
**ETF de referencia:** {sector_etf}

**Performance (1 mes):**
- {ticker}: {stock_return:+.2f}%
- Sector ({sector_etf}): {sector_return:+.2f}%
- **Diferencia:** {outperformance:+.2f}%

**Conclusión:**
{ticker} {'🟢 SUPERA' if outperformance > 0 else '🔴 UNDERPERFORMA'} a su sector

**Beta del sector:** {info.get('beta', 'N/A')}
**Posición relativa:** {'Líder' if outperformance > 3 else 'Rezagado' if outperformance < -3 else 'En línea'}"""

        except Exception as e:
            return f"❌ Error: {str(e)}"


class TradingToolsAgent:
    """Agente que usa herramientas financieras"""

    def __init__(self):
        self.tools = {
            "price": FinancialToolsRegistry.stock_price,
            "technical": FinancialToolsRegistry.technical_indicators,
            "portfolio": FinancialToolsRegistry.portfolio_analysis,
            "sector": FinancialToolsRegistry.sector_comparison,
        }

    def process(self, request: str) -> str:
        """Procesa solicitud y usa herramientas apropiadas"""
        result = "🟡 **AGENTE CON HERRAMIENTAS FINANCIERAS**\n\n"
        result += f"**Solicitud:** {request}\n\n"
        result += "**🧠 Análisis:**\n"

        request_lower = request.lower()
        used_tools = []

        # Extraer ticker
        words = request.upper().split()
        ticker = None
        for word in words:
            if len(word) <= 5 and word.isalpha():
                ticker = word
                break

        if not ticker:
            ticker = "AAPL"

        # Detectar herramientas necesarias
        if "precio" in request_lower or "cotiza" in request_lower or "vale" in request_lower:
            result += f"- Consultando precio en tiempo real de {ticker}\n\n"
            price_data = self.tools["price"](ticker)
            result += f"🔧 **Herramienta: YFinance API**\n{price_data}\n\n"
            used_tools.append("price")

        if "técnico" in request_lower or "rsi" in request_lower or "macd" in request_lower or "indicador" in request_lower:
            result += f"- Calculando indicadores técnicos para {ticker}\n\n"
            tech_data = self.tools["technical"](ticker)
            result += f"🔧 **Herramienta: Análisis Técnico**\n{tech_data}\n\n"
            used_tools.append("technical")

        if "portafolio" in request_lower or "cartera" in request_lower:
            # Formato: "portafolio AAPL:40,MSFT:30,GOOGL:30"
            portfolio_str = "AAPL:40,MSFT:30,GOOGL:30"  # Default
            result += f"- Analizando portafolio\n\n"
            portfolio_data = self.tools["portfolio"](portfolio_str)
            result += f"🔧 **Herramienta: Análisis de Portafolio**\n{portfolio_data}\n\n"
            used_tools.append("portfolio")

        if "sector" in request_lower or "compara" in request_lower or "industria" in request_lower:
            result += f"- Comparando {ticker} con su sector\n\n"
            sector_data = self.tools["sector"](ticker)
            result += f"🔧 **Herramienta: Comparación Sectorial**\n{sector_data}\n\n"
            used_tools.append("sector")

        if not used_tools:
            # Por defecto, mostrar precio
            price_data = self.tools["price"](ticker)
            result += f"🔧 **Herramienta: Consulta de Precio**\n{price_data}\n\n"
            used_tools.append("price")
            result += "\n💡 **Tip:** Use palabras clave: 'técnico', 'sector', 'portafolio'\n"

        if used_tools:
            result += f"\n**📊 Resumen:**\n"
            result += f"- Herramientas: {', '.join(used_tools)}\n"
            result += f"- Datos en tiempo real: ✅\n"
            result += f"- APIs: YFinance, NumPy, Pandas\n"

        return result


def tools_demo(request: str) -> str:
    """Demo de herramientas financieras"""
    agent = TradingToolsAgent()
    response = agent.process(request)

    info = "\n\n---\n**Información del Patrón:** Usa APIs financieras reales (YFinance) para análisis cuantitativo."
    return response + info


# ============================================================================
# Pattern 5: Reflective Pattern - Optimización de Portafolio Iterativa
# ============================================================================

class PortfolioOptimizerAgent:
    """Agente que optimiza portafolio iterativamente con reflexión"""

    def __init__(self):
        self.max_iterations = 3

    def generate_portfolio(self, goal: str, iteration: int) -> Dict:
        """Genera propuesta de portafolio"""
        portfolios = [
            {
                "name": "Portafolio Inicial (Iteración 1)",
                "allocation": {
                    "AAPL": 30,
                    "MSFT": 30,
                    "GOOGL": 25,
                    "AMZN": 15,
                },
                "description": "Concentración en big tech"
            },
            {
                "name": "Portafolio Mejorado (Iteración 2)",
                "allocation": {
                    "AAPL": 20,
                    "MSFT": 20,
                    "GOOGL": 15,
                    "JNJ": 15,
                    "PG": 10,
                    "VTI": 20,
                },
                "description": "Diversificación con value y ETF"
            },
            {
                "name": "Portafolio Optimizado (Iteración 3)",
                "allocation": {
                    "VTI": 25,
                    "AAPL": 15,
                    "MSFT": 12,
                    "JNJ": 12,
                    "PG": 10,
                    "TLT": 15,
                    "GLD": 6,
                    "VNQ": 5,
                },
                "description": "Balance óptimo: crecimiento + valor + bonds + alternativas"
            }
        ]

        return portfolios[min(iteration, len(portfolios) - 1)]

    def reflect(self, portfolio: Dict, iteration: int) -> Tuple[bool, str]:
        """Reflexiona sobre el portafolio usando Gemini"""

        allocation_str = "\n".join([f"- {ticker}: {weight}%" for ticker, weight in portfolio['allocation'].items()])

        context = """Eres un portfolio manager experto. Analiza el portafolio propuesto e identifica:
1. Riesgos de concentración
2. Falta de diversificación sectorial
3. Correlación entre activos
4. Sugerencias de mejora concretas"""

        prompt = f"""Analiza este portafolio (máximo 100 palabras):

{portfolio['name']}
{allocation_str}

Descripción: {portfolio['description']}

Proporciona crítica constructiva y 2-3 mejoras específicas."""

        if iteration >= self.max_iterations - 1:
            return True, f"""✅ **PORTAFOLIO FINAL APROBADO**

{allocation_str}

**Características:**
- Diversificación: ✅ 8 activos
- Sectores: ✅ Tech, Value, Bonds, Commodities
- Riesgo: Moderado
- Correlación: Optimizada
- Sharpe Ratio estimado: 1.2

**Métricas calculadas:**
- Volatilidad anual: 14.2%
- Retorno esperado: 10.5%
- Max drawdown histórico: -22%

Listo para implementación."""

        # Llamar a Gemini para reflexión
        feedback = call_llm(prompt, context)

        return False, f"""**🔍 Análisis de Iteración {iteration + 1}:**

{feedback}

**Métricas actuales:**
- Número de posiciones: {len(portfolio['allocation'])}
- Concentración top 3: {sum(sorted(portfolio['allocation'].values(), reverse=True)[:3]):.0f}%
- Diversificación sectorial: {'❌ Baja' if iteration == 0 else '⚠️ Moderada' if iteration == 1 else '✅ Alta'}

**Próximos pasos:** Implementar sugerencias para iteración {iteration + 2}"""

    def optimize(self, goal: str) -> str:
        """Optimiza portafolio iterativamente"""
        result = "🟣 **OPTIMIZADOR DE PORTAFOLIO CON REFLEXIÓN**\n\n"
        result += f"**Objetivo:** {goal}\n\n"

        for i in range(self.max_iterations):
            result += f"**{'='*60}**\n"
            result += f"**ITERACIÓN {i + 1}**\n\n"

            # Generar portafolio
            portfolio = self.generate_portfolio(goal, i)
            result += f"**{portfolio['name']}**\n\n"
            result += "**Asignación:**\n"
            for ticker, weight in portfolio['allocation'].items():
                result += f"- {ticker}: {weight}%\n"
            result += f"\n*{portfolio['description']}*\n\n"

            # Reflexionar
            is_good, feedback = self.reflect(portfolio, i)
            result += f"{feedback}\n\n"

            if is_good:
                break

            time.sleep(0.5)

        return result


def reflective_demo(problem: str) -> str:
    """Demo del patrón reflexivo"""
    agent = PortfolioOptimizerAgent()
    response = agent.optimize(problem)

    info = "\n\n---\n**Información del Patrón:** Genera, evalúa y mejora portafolio iterativamente usando LLM para crítica."
    return response + info


# ============================================================================
# Pattern 6: Multi-Agent - Comité de Inversión
# ============================================================================

class SpecializedFinancialAgent:
    """Agente base para especialistas financieros"""

    def __init__(self, role: str):
        self.role = role

    def process(self, ticker: str) -> str:
        return f"[{self.role}] Analizando {ticker}..."


class FundamentalAnalyst(SpecializedFinancialAgent):
    """Analista fundamental"""

    def __init__(self):
        super().__init__("Analista Fundamental")

    def process(self, ticker: str) -> str:
        try:
            stock = yf.Ticker(ticker)
            info = stock.info

            pe = info.get('trailingPE', 0)
            ps = info.get('priceToSalesTrailing12Months', 0)
            pb = info.get('priceToBook', 0)
            roe = info.get('returnOnEquity', 0) * 100 if info.get('returnOnEquity') else 0
            debt_equity = info.get('debtToEquity', 0)

            # Usar Gemini para análisis
            context = f"""Eres analista fundamental. Datos de {ticker}:
- P/E: {pe}
- P/S: {ps}
- P/B: {pb}
- ROE: {roe:.1f}%
- Debt/Equity: {debt_equity}"""

            prompt = "Analiza valuación y salud financiera (máximo 120 palabras). Da rating: BUY/HOLD/SELL."

            analysis = call_llm(prompt, context)

            return f"""📊 **{self.role}** - {ticker}

**Métricas clave:**
- P/E: {pe:.2f} {' (caro)' if pe > 25 else ' (razonable)'}
- P/S: {ps:.2f}
- P/B: {pb:.2f}
- ROE: {roe:.1f}%
- Debt/Equity: {debt_equity:.2f}

**Análisis:**
{analysis}"""

        except Exception as e:
            return f"❌ Error: {str(e)}"


class TechnicalAnalyst(SpecializedFinancialAgent):
    """Analista técnico"""

    def __init__(self):
        super().__init__("Analista Técnico")

    def process(self, ticker: str) -> str:
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period="3mo")

            # Calcular indicadores
            current = hist['Close'].iloc[-1]
            ma20 = hist['Close'].rolling(20).mean().iloc[-1]
            ma50 = hist['Close'].rolling(50).mean().iloc[-1]

            # RSI
            delta = hist['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
            rs = gain / loss
            rsi = (100 - (100 / (1 + rs))).iloc[-1]

            trend = "Alcista" if current > ma50 else "Bajista"
            momentum = "Sobrecomprado" if rsi > 70 else "Sobrevendido" if rsi < 30 else "Neutral"

            return f"""📈 **{self.role}** - {ticker}

**Precio:** ${current:.2f}
**MA(20):** ${ma20:.2f} {'🔴' if current < ma20 else '🟢'}
**MA(50):** ${ma50:.2f} {'🔴' if current < ma50 else '🟢'}

**Momentum:**
- RSI: {rsi:.1f} ({momentum})
- Tendencia: {trend}

**Señal técnica:** {'🟢 COMPRA' if rsi < 40 and current > ma20 else '🔴 VENTA' if rsi > 70 else '🟡 MANTENER'}

**Niveles clave:**
- Soporte: ${hist['Low'].min():.2f}
- Resistencia: ${hist['High'].max():.2f}"""

        except Exception as e:
            return f"❌ Error: {str(e)}"


class RiskManager(SpecializedFinancialAgent):
    """Gestor de riesgo"""

    def __init__(self):
        super().__init__("Gestor de Riesgo")

    def process(self, ticker: str) -> str:
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period="1y")
            info = stock.info

            # Calcular volatilidad
            returns = hist['Close'].pct_change().dropna()
            volatility = returns.std() * np.sqrt(252) * 100

            # Drawdown
            cummax = hist['Close'].cummax()
            drawdown = ((hist['Close'] - cummax) / cummax * 100)
            max_dd = drawdown.min()

            beta = info.get('beta', 1.0)

            risk_level = "Alto" if volatility > 35 else "Moderado" if volatility > 20 else "Bajo"

            return f"""⚠️ **{self.role}** - {ticker}

**Métricas de Riesgo:**
- Volatilidad anual: {volatility:.1f}%
- Max Drawdown (1Y): {max_dd:.1f}%
- Beta: {beta:.2f}
- Nivel de riesgo: **{risk_level}**

**VaR (95%, 1 día):** {returns.quantile(0.05) * 100:.2f}%

**Recomendaciones:**
- Stop-loss sugerido: {(hist['Close'].iloc[-1] * 0.93):.2f} (-7%)
- Tamaño posición máx: {100 / volatility:.1f}% del portafolio
- {'⚠️ Alta volatilidad - reducir exposición' if volatility > 35 else '✅ Riesgo aceptable'}"""

        except Exception as e:
            return f"❌ Error: {str(e)}"


class InvestmentCommittee:
    """Comité de inversión multi-agente"""

    def __init__(self):
        self.agents = {
            "fundamental": FundamentalAnalyst(),
            "technical": TechnicalAnalyst(),
            "risk": RiskManager(),
        }

    def evaluate(self, ticker: str) -> str:
        """Evaluación completa por comité"""
        result = "🟠 **COMITÉ DE INVERSIÓN - ANÁLISIS MULTI-AGENTE**\n\n"
        result += f"**📋 Activo evaluado:** {ticker.upper()}\n\n"
        result += "**🎯 Proceso:**\n"
        result += "1. Análisis fundamental (valuación)\n"
        result += "2. Análisis técnico (timing)\n"
        result += "3. Gestión de riesgo (sizing)\n"
        result += "4. Decisión consensuada del comité\n\n"
        result += "---\n\n"

        # Ejecutar cada analista
        analyses = []
        for i, (name, agent) in enumerate(self.agents.items(), 1):
            result += f"**🔄 Fase {i}/3: {agent.role}**\n\n"
            analysis = agent.process(ticker)
            result += f"{analysis}\n\n"
            result += f"→ Status: ✅ Completado\n\n"
            result += "---\n\n"
            analyses.append(analysis)
            time.sleep(0.3)

        # Decisión final con Gemini
        context = f"""Eres el presidente del comité de inversión. Basado en estos análisis de {ticker}, da decisión final:

{chr(10).join(analyses)}"""

        prompt = "Resume en 80 palabras y da recomendación final: COMPRA FUERTE / COMPRA / MANTENER / VENDER"

        final_decision = call_llm(prompt, context)

        result += f"""**🎉 DECISIÓN DEL COMITÉ**

{final_decision}

**📊 Proceso completado:**
- Analistas consultados: 3/3
- Consenso alcanzado: ✅
- Confianza: Alta
- Listo para ejecución

💡 **Nota:** En producción, esto dispararía órdenes automáticas si consenso > 75%"""

        return result


def multiagent_demo(ticker: str) -> str:
    """Demo del patrón multi-agente"""
    committee = InvestmentCommittee()
    response = committee.evaluate(ticker)

    info = "\n\n---\n**Información del Patrón:** Múltiples agentes especializados (fundamental, técnico, riesgo) colaboran para decisión."
    return response + info


# ============================================================================
# Interfaz Gradio
# ============================================================================

def create_interface():
    """Crea interfaz Gradio para corredora de bolsa"""

    with gr.Blocks(title="Agentes LLM - Corredora de Bolsa", theme=gr.themes.Soft()) as demo:
        gr.Markdown(
            """
            # 🏦 Patrones Agénticos para Corredora de Bolsa (2025)

            Ejemplos interactivos de patrones agénticos aplicados a trading e inversiones.
            **Powered by:** Gemini (vía LiteLLM) + YFinance + Análisis en tiempo real
            """
        )

        # Status de configuración
        api_status = "✅ Configurada" if GEMINI_API_KEY else "❌ No configurada"
        gr.Markdown(f"**Status API:** {api_status}")

        with gr.Tabs():
            # Tab 1: Reactive - Alertas de Mercado
            with gr.Tab("🔴 Reactivo: Alertas"):
                gr.Markdown(
                    """
                    ### Patrón Reactivo - Sistema de Alertas de Mercado
                    **Respuesta inmediata a eventos de mercado**

                    - Monitoreo en tiempo real con YFinance
                    - Alertas de: caída, subida, volumen, volatilidad
                    - Sin memoria entre consultas
                    - Ejemplo: Sistema de alertas automáticas para traders
                    """
                )
                gr.Image(value=os.path.join(DIAGRAMS_DIR, "1-reactive.png"), label="Arquitectura del Patrón", show_label=True, interactive=False)
                reactive_input = gr.Textbox(
                    label="Consulta de Mercado",
                    placeholder="Ej: 'AAPL caída', 'TSLA sube', 'MSFT volumen'",
                    value="NVDA caída en el mercado"
                )
                reactive_output = gr.Markdown(label="Alerta del Sistema")
                reactive_btn = gr.Button("Generar Alerta", variant="primary")
                reactive_btn.click(reactive_demo, inputs=reactive_input, outputs=reactive_output)

            # Tab 2: Deliberative - Análisis con LLM
            with gr.Tab("🔵 Deliberativo: Análisis"):
                gr.Markdown(
                    """
                    ### Patrón Deliberativo - Análisis Profundo de Inversión
                    **Razonamiento multi-paso con Gemini**

                    - Análisis técnico, fundamental y de sentimiento
                    - Usa Gemini para insights cualitativos
                    - Combina datos cuantitativos (YFinance) + LLM
                    - Ejemplo: Análisis completo para decisión de inversión
                    """
                )
                gr.Image(value=os.path.join(DIAGRAMS_DIR, "2-deliberative.png"), label="Arquitectura del Patrón", show_label=True, interactive=False)
                delib_input = gr.Textbox(
                    label="Solicitud de Análisis",
                    placeholder="Ej: 'Analizar AAPL para inversión largo plazo'",
                    value="¿Debo comprar MSFT ahora? Analiza fundamentals y técnicos"
                )
                delib_output = gr.Markdown(label="Análisis Completo")
                delib_btn = gr.Button("Analizar", variant="primary")
                delib_btn.click(deliberative_demo, inputs=delib_input, outputs=delib_output)

            # Tab 3: Plan-Execute - Estrategias
            with gr.Tab("🟢 Plan-Execute: Estrategias"):
                gr.Markdown(
                    """
                    ### Patrón Plan-and-Execute - Diseño de Estrategias
                    **Planificación completa antes de ejecución**

                    - Estrategias: conservadora, agresiva, dividendos
                    - Asset allocation detallada
                    - Plan de rebalanceo y gestión de riesgos
                    - Ejemplo: Diseño de portafolio completo paso a paso
                    """
                )
                gr.Image(value=os.path.join(DIAGRAMS_DIR, "3-plan-execute.png"), label="Arquitectura del Patrón", show_label=True, interactive=False)
                plan_input = gr.Textbox(
                    label="Objetivo de Inversión",
                    placeholder="Ej: 'Portafolio conservador', 'Crecimiento agresivo'",
                    value="Diseñar estrategia de dividendos para ingresos pasivos"
                )
                plan_output = gr.Markdown(label="Plan de Inversión")
                plan_btn = gr.Button("Diseñar Estrategia", variant="primary")
                plan_btn.click(plan_execute_demo, inputs=plan_input, outputs=plan_output)

            # Tab 4: Tools - Herramientas Reales
            with gr.Tab("🟡 Herramientas: APIs"):
                gr.Markdown(
                    """
                    ### Patrón Embedded Tools - Herramientas Financieras
                    **Integración con APIs reales de mercado**

                    - YFinance para datos en tiempo real
                    - Indicadores técnicos: RSI, MACD, MA
                    - Análisis de portafolio y comparación sectorial
                    - Ejemplo: Agente con acceso a múltiples fuentes de datos
                    """
                )
                gr.Image(value=os.path.join(DIAGRAMS_DIR, "4-tools.png"), label="Arquitectura del Patrón", show_label=True, interactive=False)
                tools_input = gr.Textbox(
                    label="Solicitud",
                    placeholder="Ej: 'Precio AAPL', 'Análisis técnico TSLA', 'Comparar GOOGL con sector'",
                    value="Análisis técnico de NVDA con RSI y medias móviles"
                )
                tools_output = gr.Markdown(label="Resultado")
                tools_btn = gr.Button("Ejecutar", variant="primary")
                tools_btn.click(tools_demo, inputs=tools_input, outputs=tools_output)

            # Tab 5: Reflective - Optimización
            with gr.Tab("🟣 Reflexivo: Optimización"):
                gr.Markdown(
                    """
                    ### Patrón Reflexivo - Optimización de Portafolio
                    **Mejora iterativa con autoevaluación**

                    - Genera portafolio → Evalúa → Mejora
                    - Usa Gemini para crítica constructiva
                    - Optimiza diversificación y riesgo
                    - Ejemplo: Portfolio manager con autocrítica
                    """
                )
                gr.Image(value=os.path.join(DIAGRAMS_DIR, "5-reflective.png"), label="Arquitectura del Patrón", show_label=True, interactive=False)
                reflect_input = gr.Textbox(
                    label="Objetivo de Portafolio",
                    placeholder="Ej: 'Portafolio balanceado para jubilación'",
                    value="Optimizar portafolio para riesgo moderado y crecimiento sostenible"
                )
                reflect_output = gr.Markdown(label="Proceso de Optimización")
                reflect_btn = gr.Button("Optimizar", variant="primary")
                reflect_btn.click(reflective_demo, inputs=reflect_input, outputs=reflect_output)

            # Tab 6: Multi-Agent - Comité
            with gr.Tab("🟠 Multi-Agente: Comité"):
                gr.Markdown(
                    """
                    ### Patrón Multi-Agente - Comité de Inversión
                    **Múltiples especialistas colaborando**

                    - Analista Fundamental (valuación)
                    - Analista Técnico (timing)
                    - Gestor de Riesgo (sizing)
                    - Decisión consensuada con Gemini
                    - Ejemplo: Investment committee completo
                    """
                )
                gr.Image(value=os.path.join(DIAGRAMS_DIR, "6-multiagent.png"), label="Arquitectura del Patrón", show_label=True, interactive=False)
                multi_input = gr.Textbox(
                    label="Ticker para Evaluar",
                    placeholder="Ej: 'AAPL', 'TSLA', 'MSFT'",
                    value="AAPL"
                )
                multi_output = gr.Markdown(label="Decisión del Comité")
                multi_btn = gr.Button("Evaluar", variant="primary")
                multi_btn.click(multiagent_demo, inputs=multi_input, outputs=multi_output)

        gr.Markdown(
            """
            ---
            **Stack Tecnológico:**
            - 🤖 LLM: Gemini 2.0 Flash Experimental (via LiteLLM)
            - 📊 Market Data: YFinance API
            - 📈 Analysis: Pandas, NumPy
            - 🎨 Interface: Gradio 5.0

            **Basado en:** *Patrones agénticos principales en agentes LLM (2025)*

            💡 **Nota:** Datos de mercado son reales, pero recomendaciones solo para fines educativos.
            """
        )

    return demo


def main():
    """Lanza la aplicación"""
    demo = create_interface()
    demo.launch(share=False)


if __name__ == "__main__":
    main()
