# CreateBotPage.jsx

## ELI5 Summary
This is the launchpad. When you're ready to set a trading bot loose on the market, you come here. You give it a name, tell it what coin to trade, pick a strategy, and set safety rules (like "stop trading if I lose $200"). Then, you hit "Launch Bot" and it starts working for you automatically.

## Industry-Level Documentation

### 1. Overview
`CreateBotPage.jsx` is a complex form wizard responsible for configuring and deploying new instances of live or paper trading bots. It natively supports receiving initial configurations via router state (e.g., when a user clicks "Deploy to Live" from a backtest result). It dynamically renders strategy parameters and risk management (circuit breaker) controls.

### 2. Nomenclature & Structure
- **State Hydration**: Uses `location.state` (if available) to pre-hydrate the form, allowing seamless transitions from backtesting to live deployment.
- **Dynamic Parameter UI**: Parses the selected strategy's JSON Schema to construct the exact input fields required for that algorithm.

### 3. Dependencies & Imports
- **Routing**: `useNavigate`, `useLocation`.
- **API**: `useCreateBot` (mutation), `useStrategies` (query).
- **Icons**: `ArrowLeft`, `Rocket`, `Settings2`, `ShieldAlert`.

### 4. Key Components / Functions / Classes

#### `CreateBotPage`
- **Purpose**: Render the deployment configuration form.
- **State**:
  - `asset` (string): The trading pair (e.g., 'BTC/USDT').
  - `isTestnet` (boolean): Master toggle for Paper vs. Live execution.
  - `strategyId` (string): The selected algorithm template.
  - `parameters` (object): The dynamic JSON payload of the strategy's specific parameters.
  - `takeProfit`, `stopLoss` (string/number): Circuit breaker thresholds.
  - `requiresPermission` (boolean): Flag for human-in-the-loop execution.

#### `handleParamChange(key, value, type)`
- **Purpose**: An updater function that ensures parameter values are correctly cast to numbers or strings according to the underlying strategy schema before saving to state.

#### `handleSubmit(e)`
- **Purpose**: Constructs the comprehensive payload and triggers the creation mutation. It injects a UUID idempotency key to prevent double deployments on network stutters.

### 5. Execution Flow / Logic
1. **Mounting**: The component checks `location.state` for pre-existing configurations (like `symbol` or `strategy`). If absent, it defaults to the first available strategy and asset.
2. **Dynamic Effect**: Whenever `strategyId` changes (and the user isn't using an imported backtest state), a `useEffect` scans the strategy's schema and generates a default `parameters` object, immediately updating the UI.
3. **Form Segments**:
   - Environment Toggle: Buttons to swap `isTestnet` boolean.
   - Core Settings: Inputs for Bot Name, Asset, and Strategy Selection.
   - Dynamic Parameters: Auto-generated inputs based on the `parameters` state.
   - Risk Management: Inputs for daily Take Profit and Stop Loss (circuit breakers).
   - Execution Model: A checkbox to toggle the `requires_permission` flag for human-in-the-loop manual approval.
4. **Submission**: Upon clicking "Launch Bot", `handleSubmit` packages the state, triggers `createBot`, and redirects the user to the bot dashboard on success.
