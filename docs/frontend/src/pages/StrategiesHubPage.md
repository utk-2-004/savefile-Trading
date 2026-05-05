# StrategiesHubPage.jsx

## ELI5 Summary
This is the app store for trading strategies. It shows you a menu of different trading algorithms (like Trend Following or Breakouts). You can read about how they work, see their past win rates, and click on one to quickly set up a new bot using that specific strategy.

## Industry-Level Documentation

### 1. Overview
`StrategiesHubPage.jsx` serves as a catalog and discovery interface for the algorithmic strategies available on the platform. It presents pre-built templates with their fundamental logic, expected risk profiles, and historical performance metrics, acting as a funnel toward the bot deployment flow.

### 2. Nomenclature & Structure
- **Static Catalog**: Currently utilizes a hardcoded `DEFAULT_STRATEGIES` array. In future iterations, this is designed to be hydrated dynamically from a backend endpoint as the platform scales to support user-generated or marketplace strategies.

### 3. Dependencies & Imports
- **Icons**: `Sparkles`, `TrendingUp`, `BarChart2`, `Activity`, `Zap`, `Code` from `lucide-react`.
- **Routing**: `useNavigate` from `react-router-dom`.

### 4. Key Components / Functions / Classes

#### `DEFAULT_STRATEGIES`
- **Purpose**: A constant array of strategy objects containing UUIDs, titles, descriptions, aesthetic configuration (icons/colors), and KPI stats.

#### `StrategiesHubPage`
- **Purpose**: Maps over the available strategies and renders them as interactive cards.

### 5. Execution Flow / Logic
1. Renders a grid layout populated by the `DEFAULT_STRATEGIES` array.
2. Each strategy card features hover animations (border color changes, drop shadows) driven by inline React `onMouseEnter`/`onMouseLeave` event handlers manipulating the DOM element's `style` object.
3. Clicking a strategy card triggers `navigate('/bots/create', { state: { strategy: strategy.id } })`. This effectively routes the user to the `CreateBotPage` while injecting the selected strategy's ID into the React Router state, allowing the Create form to pre-populate.
4. Includes a disabled "Custom Script (Soon)" button indicating future roadmap capabilities for user-defined Python scripting.
