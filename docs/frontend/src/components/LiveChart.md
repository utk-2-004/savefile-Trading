# LiveChart.jsx

## ELI5 Summary
This is the beautiful real-time graph you see on the trading screen. It takes live price data—where the price opened, closed, its highest, and lowest points (called candlesticks)—and draws them on a dark, sleek chart that updates instantly as new data comes in.

## Industry-Level Documentation

### 1. Overview
`LiveChart.jsx` is a high-performance React component wrapping the TradingView `lightweight-charts` library. It renders a real-time, interactive candlestick chart. The component handles its own mounting/unmounting lifecycle to avoid memory leaks and exposes an imperative API handle to allow parent components to append real-time tick data via WebSockets without triggering full React re-renders.

### 2. Nomenclature & Structure
- **Imperative Handle**: Uses `forwardRef` and `useImperativeHandle` to expose a specific function (`updateCandle`) to the parent.
- **OHLC**: Expects data structured as Open, High, Low, Close with a Unix timestamp in seconds.

### 3. Dependencies & Imports
- **React**: `useEffect`, `useImperativeHandle`, `useRef`, `forwardRef`.
- **lightweight-charts**: `createChart`, `CrosshairMode`, `LineStyle`, `ColorType`, `CandlestickSeries` for canvas-based financial charting.

### 4. Key Components / Functions / Classes

#### `LiveChart`
- **Purpose**: Instantiates and manages the lifecycle of the TradingView canvas chart.
- **Parameters / Props**: 
  - `initialData` (array): Historical OHLC data to seed the chart on mount.
  - `symbol` (string): The ticker symbol (e.g., "BTCUSDT") to display on the overlay badge.
- **Exposed Ref Methods**:
  - `updateCandle(ohlc)`: Appends or updates a candle dynamically on the existing `seriesRef`.

### 5. Execution Flow / Logic
1. **Mount Phase**: 
   - A `div` container reference is captured.
   - `createChart` is initialized with extensive visual configurations tailored to the application's dark aesthetic (grid lines, crosshairs, fonts, and colors).
   - A `CandlestickSeries` is added to the chart instance.
   - If `initialData` is provided, it is populated into the series via `.setData()`, and the timescale is scaled to fit the content.
   - A `ResizeObserver` is attached to dynamically adjust the chart width when the browser window changes.
2. **Update Phase (Props)**: 
   - If the `initialData` prop changes (e.g., the user switches the active asset), a `useEffect` hook wipes the series and reloads the new dataset.
3. **Update Phase (Real-time)**: 
   - Parent components (like `LiveTradingPage`) receive WebSocket streams. Instead of changing React state, they call `chartRef.current.updateCandle(tick)`. This bypasses React's diffing engine, writing directly to the canvas for extreme performance.
4. **Unmount Phase**: 
   - The `ResizeObserver` is disconnected and `chartInstance.remove()` is called to destroy the canvas and free memory.
