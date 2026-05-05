# PortfolioPerformanceCard.jsx

## ELI5 Summary
This is the big chart on your dashboard that shows your total money over time. It draws a smooth, glowing mountain-shaped graph. It can also switch between showing "Paper Trading" (fake money) and "Live Trading" (real money) so you always know exactly where you stand.

## Industry-Level Documentation

### 1. Overview
`PortfolioPerformanceCard.jsx` is a complex data visualization component built on top of `recharts`. It renders an interactive area chart representing the user's equity curve over time. It features customized tooltips, buy/sell action annotations (dots on the line), and dynamic header controls for switching timeframes and trading modes (Paper vs Live).

### 2. Nomenclature & Structure
- **Sub-components**:
  - `CustomAnnotationDot`: Overrides the default scatter dot to render specific trade actions (e.g., a "BUY" label) directly onto the graph line.
  - `CustomTooltip`: Overrides the default hover tooltip to match the application's dark theme.

### 3. Dependencies & Imports
- **recharts**: `AreaChart`, `Area`, `XAxis`, `YAxis`, `CartesianGrid`, `Tooltip`, `ResponsiveContainer` for SVG-based charting.
- **Icons**: `Activity`, `TrendingUp` from `lucide-react`.

### 4. Key Components / Functions / Classes

#### `PortfolioPerformanceCard`
- **Purpose**: Displays the primary equity performance chart and overarching portfolio statistics.
- **Parameters / Props**:
  - `data` (array): Time-series data objects containing `name` (timestamp/label), `equity` (number), and optionally `action` (string).
  - `title`, `currentBalance`, `pnlPercent`, `rawPnl`: Top-line statistics.
  - `activeTimeframe`, `setActiveTimeframe`: State and setter for the 1H/4H/1D/1W toggle.
  - `mode`, `onModeChange`: Controls the Live vs. Paper network toggle.
  - `isError`, `errorMessage`: Renders fallback states if the data feed fails.
  - `compact`: A boolean that reduces padding when the component is placed in tighter grid layouts.

### 5. Execution Flow / Logic
1. The component parses the `rawPnl` to calculate whether the overarching theme should be green (profit) or red (loss) for the header statistic badges.
2. It conditionally renders the "Live / Paper" toggle buttons if the `onModeChange` prop is provided.
3. The `<ResponsiveContainer>` mounts the `recharts` SVG chart.
4. An `<AreaChart>` is constructed. A `<defs>` block defines a custom linear gradient (`#portfolioGrad`) to give the area under the curve a fading aesthetic.
5. `CustomAnnotationDot` inspects the data payload at each point; if an `action` exists, it renders an SVG circle and text label over the specific data point.
6. `CustomTooltip` intercepts mouse hover events to format the equity integer into a stylized currency string.
