# MetricCard.jsx

## ELI5 Summary
This is a small, stylish box used on the dashboard to highlight a single important number—like your Total Balance or Daily Profit. It includes a neat icon, a glow effect when you hover over it, and a tiny arrow telling you if the number is going up or down.

## Industry-Level Documentation

### 1. Overview
`MetricCard.jsx` is a reusable, stateless presentational component designed to display Key Performance Indicators (KPIs) inside dashboard grids. It applies sophisticated CSS styling, including gradients, dynamic box-shadows (glow effects), and conditional rendering based on trend direction.

### 2. Nomenclature & Structure
- **Stateless Functional Component**: Relies entirely on props to render its view.
- **Glassmorphism & Gradients**: Uses inline CSS objects combined with Tailwind principles to render deep-dark layered effects.

### 3. Dependencies & Imports
- **Icons**: `TrendingUp`, `TrendingDown` from `lucide-react`.

### 4. Key Components / Functions / Classes

#### `MetricCard`
- **Purpose**: Displays a standardized KPI card.
- **Parameters / Props**:
  - `title` (string): The label of the metric (e.g., "Total Equity").
  - `value` (string/number): The primary large text (e.g., "$10,000").
  - `icon` (React Component): An SVG icon component rendered in the top-left corner.
  - `trend` (string): An optional percentage string (e.g., "+5.2%"). If provided, it dictates the color semantics of the card (green for positive, red for negative).

### 5. Execution Flow / Logic
1. The component evaluates the `trend` string to determine if it starts with a `+`.
2. This `isPositive` boolean is used to dynamically inject colors for the trend badge (green vs. red) and the decorative accent line at the bottom of the card.
3. An invisible radial gradient is layered inside the card to create a subtle glow.
4. `onMouseEnter` and `onMouseLeave` inline event handlers manipulate the DOM node's `style.boxShadow` and `borderColor` directly to achieve high-performance hover animations without triggering React re-renders.
