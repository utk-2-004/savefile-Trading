# BacktestForm.jsx

## ELI5 Summary
This is the "Start a Simulation" pop-up window. Imagine you're playing a video game and picking your character, the map, and your starting money before a race. This form lets you pick a trading strategy, set how much fake money to test it with, and hit "Start" to see how it would have performed in the past.

## Industry-Level Documentation

### 1. Overview
`BacktestForm.jsx` is a React modal component responsible for collecting user input to configure and initiate a new trading strategy backtest. It dynamically renders input fields based on the selected strategy's JSON Schema parameters, handles form validation, and triggers the mutation to submit the backtest payload to the backend.

### 2. Nomenclature & Structure
- **Styled Components**: Uses lightweight inline-styled functional components (`Field`, `StyledInput`, `StyledSelect`) to maintain a glassmorphism design aesthetic without external UI libraries.
- **Dynamic Schema Resolution**: Inspects the `parameter_schema` of the selected strategy to automatically generate specific configuration inputs (e.g., number fields with min/max, dropdowns).

### 3. Dependencies & Imports
- **React**: `useState`, `useMemo` for state and derived state management.
- **API Hooks**: `useStrategies` (fetches available strategies), `useRunBacktest` (mutates/submits new backtests) from `../api/*`.
- **Icons**: `Play`, `X` from `lucide-react`.
- **Notifications**: `react-hot-toast` for success/error feedback.

### 4. Key Components / Functions / Classes

#### `BacktestForm({ onClose })`
- **Purpose**: The main form component displayed as an overlay modal.
- **Parameters / Props**: 
  - `onClose` (function): Callback to close the modal.
- **State**: Manages numerous form fields including `selectedStrategyId`, `name`, `symbol`, `interval`, `initialCash`, and dynamically populated `strategyConfigValues`.

#### `handleStrategyChange(id)`
- **Purpose**: Updates the selected strategy and pre-fills default parameter values derived from the strategy's JSON schema.

#### `renderSchemaField(key, prop)`
- **Purpose**: A factory function that dynamically returns the correct React input element (text, number, select) based on the JSON schema property type.

#### `handleSubmit(e)`
- **Purpose**: Intercepts the form submission, validates required fields, constructs the exact payload required by the FastAPI backend, and triggers the `runBacktest.mutate` function.

### 5. Execution Flow / Logic
1. Upon mounting, the component fetches available strategies via `useStrategies`.
2. The user selects a strategy from the dropdown. `handleStrategyChange` parses the strategy's parameter schema and populates default configuration values.
3. The UI dynamically renders specific input fields for the strategy's parameters.
4. The user fills out global simulation parameters (Symbol, Dates, Initial Cash, Spread).
5. On submit, `handleSubmit` compiles the form state into a structured JSON payload.
6. The `useRunBacktest` mutation is executed. On success, a toast is shown, and the modal is dismissed via `onClose()`.
