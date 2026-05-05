# BacktestList.jsx

## ELI5 Summary
This is like a report card view for all your past simulations. It shows a list of neat little boxes, each telling you how a specific trading strategy performed. You can see at a glance if it made money (green text) or lost money (red text), and you can click to see more details or delete it.

## Industry-Level Documentation

### 1. Overview
`BacktestList.jsx` is a React component that renders a paginated, filterable grid of historical backtest results. It handles data fetching, empty/loading/error states, and presents the simulations as interactive cards displaying key performance metrics (status, return percentage, strategy name, and market).

### 2. Nomenclature & Structure
- **Helper Functions**: 
  - `timeAgo(dateString)`: Formats timestamps into relative time (e.g., "2h ago").
- **Sub-components**: 
  - `ReturnBar`: A visual indicator (progress-bar style) that scales based on the absolute return percentage, colored red or green.

### 3. Dependencies & Imports
- **Routing**: `useNavigate` from `react-router-dom` to route users to the detail view.
- **API Hooks**: `useBacktests` (fetches paginated lists), `useDeleteBacktest` (mutation to delete a record) from `../api/backtests`.
- **Icons**: Extensive use of `lucide-react` icons (`CheckCircle2`, `Clock`, `TrendingUp`, etc.) to visually denote status and performance.

### 4. Key Components / Functions / Classes

#### `BacktestList({ searchQuery })`
- **Purpose**: Main component that displays the grid of backtest cards.
- **Parameters / Props**: 
  - `searchQuery` (string): Text input passed from the parent page to filter backtests by name, symbol, or strategy ID.
- **State**: `page` (integer) for offset-based pagination.

### 5. Execution Flow / Logic
1. The component requests backtest data via `useBacktests(limit, offset)` based on the current page state.
2. It handles UI fallbacks: If loading, it shows a custom spinner; if error, an error message; if empty, a zero-state view.
3. Once data is loaded, it filters the array locally using the `searchQuery` prop (matching against name, strategy, or symbol).
4. The filtered array is mapped over to render individual result cards.
5. Each card dynamically styles itself based on the backtest's status (`COMPLETED`, `RUNNING`, `ERROR`) and performance (`returnPct`).
6. The user can interact with the card:
   - Click the "Eye" icon to navigate to the detailed report (`/backtests/:id`).
   - Click the "Trash" icon to trigger a deletion confirmation and execute `deleteBacktest`.
7. A pagination footer allows navigation to the previous/next batch of results.
