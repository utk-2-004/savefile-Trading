# DashboardPage.jsx

## ELI5 Summary
This is the main home screen of the platform after you log in. It gives you a quick snapshot of everything: how much money you have, a chart of your performance, recent trades you've made, and quick buttons to start a new simulation or create a new trading bot.

## Industry-Level Documentation

### 1. Overview
`DashboardPage.jsx` is the primary authenticated landing view. It aggregates data from various domains (portfolio performance, recent executions, market tickers) and orchestrates them into a responsive grid layout. It includes a mock data generator for demonstration purposes and hooks into the paper trading API.

### 2. Nomenclature & Structure
- **Mock Data Constants**: `RECENT_TRADES` and `MARKET_TICKERS` provide static fallback UI states.
- **Data Generator**: `getLiveMockData` generates synthetic equity curves based on the selected timeframe.

### 3. Dependencies & Imports
- **Icons**: Extensive use of `lucide-react` for visual hierarchy (`Bot`, `Activity`, `TrendingUp`, `Plus`, `Sparkles`, etc.).
- **Routing**: `useNavigate` from `react-router-dom` to handle navigation actions from quick-access buttons.
- **API**: `usePaperPortfolio` from `../api/paper` to fetch real paper-trading balances.
- **Components**: `MetricCard` and `PortfolioPerformanceCard` are imported to construct the data visualization widgets.

### 4. Key Components / Functions / Classes

#### `DashboardPage`
- **Purpose**: Assembles the dashboard view.
- **State**:
  - `activeTimeframe` (string): e.g., '1D', '1W'. Dictates the data scale of the portfolio chart.
  - `mode` (string): 'PAPER' or 'LIVE'. Dictates whether the page requests data from the paper API or uses the live data source (currently mocked).

### 5. Execution Flow / Logic
1. On render, the component establishes local state for the active timeframe and trading mode.
2. It attempts to fetch paper trading data via `usePaperPortfolio`.
3. It derives `currentBalance`, `rawPnl`, and `pnlPercent` dynamically from the active data set (either paper or the mock live feed) by comparing the first and last elements of the equity array.
4. The UI is constructed in three main rows:
   - **Row 1 (Header)**: Displays the page title alongside four call-to-action buttons (Paper Trading, New Backtest, Create Bot, Live Trading) that route to their respective pages.
   - **Row 2 (KPIs)**: A responsive grid of four `<MetricCard>` components showing high-level stats.
   - **Row 3 (Chart)**: Mounts the `<PortfolioPerformanceCard>`, passing down the derived metrics, current mode, and state setters.
   - **Row 4 (Bottom Grid)**: A 2-column layout showing an HTML table of recent executions and a grid of market tickers.
