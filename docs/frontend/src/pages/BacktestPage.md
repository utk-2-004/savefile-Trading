# BacktestPage.jsx

## ELI5 Summary
This is the control center for all your past simulations. It shows a list of tests you’ve run, gives you a search bar to find an old test quickly, and has a big button that pops open a window to let you start a brand new simulation.

## Industry-Level Documentation

### 1. Overview
`BacktestPage.jsx` is the primary routed view for the backtesting module. It acts as a compositional layout wrapper, assembling the `BacktestList` (the grid of past runs) and the `BacktestForm` (the modal for creating new runs), while managing the shared search state.

### 2. Nomenclature & Structure
- **Compositional Component**: Very little raw logic exists here; its primary purpose is layout orchestration and state lifting (managing the `searchQuery` string so it can be passed down to the list component).

### 3. Dependencies & Imports
- **Components**: `BacktestList`, `BacktestForm`.
- **Icons**: `Plus`, `Search`, `SlidersHorizontal` from `lucide-react`.

### 4. Key Components / Functions / Classes

#### `BacktestPage`
- **Purpose**: To render the backtest management layout.
- **State**:
  - `showForm` (boolean): Controls the mounting and unmounting of the `<BacktestForm />` modal overlay.
  - `searchQuery` (string): Bound to the search input field and passed as a prop to `<BacktestList />`.

### 5. Execution Flow / Logic
1. Component mounts and renders the page header with a title and the "New Simulation" call-to-action button.
2. Clicking "New Simulation" toggles `showForm` to true, mounting the `<BacktestForm />` modal on top of the DOM.
3. An input field captures user keystrokes, updating `searchQuery`.
4. The `<BacktestList searchQuery={searchQuery} />` component is rendered beneath the header. It receives the search string and is responsible for filtering its own fetched data.
5. If the user closes the modal (or successfully submits a backtest), the modal triggers a callback setting `showForm` to false.
