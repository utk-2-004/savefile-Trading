import {
  Bot, Activity, TrendingUp, DollarSign,
  Plus, Sparkles, ArrowUpRight, ArrowDownRight, Zap,
} from 'lucide-react'
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { usePaperPortfolio, usePaperLedger } from '../api/paper'
import { getLivePortfolio } from '../api/live'
import MetricCard from '../components/MetricCard'
import PortfolioPerformanceCard from '../components/PortfolioPerformanceCard'

// Removed hardcoded RECENT_TRADES

const MARKET_TICKERS = [
  { symbol: 'BTC', price: '$64,230', change: '+2.4%', isUp: true  },
  { symbol: 'ETH', price: '$3,450',  change: '-1.2%', isUp: false },
  { symbol: 'SOL', price: '$145.20', change: '+5.7%', isUp: true  },
  { symbol: 'BNB', price: '$590.00', change: '+0.8%', isUp: true  },
]

export default function DashboardPage() {
  const navigate = useNavigate()
  
  const [activeTimeframe, setActiveTimeframe] = useState('1D')
  const [mode, setMode] = useState('PAPER')

  const { data: paperData = [], isError: paperError } = usePaperPortfolio(activeTimeframe);
  const { data: ledgerTrades = [] } = usePaperLedger();
  const { data: liveData = [], isError: liveError } = useQuery({
    queryKey: ['live', 'portfolio', activeTimeframe],
    queryFn: () => getLivePortfolio(activeTimeframe),
    refetchInterval: 60000,
  });

  const displayData = mode === 'PAPER' ? paperData : liveData;

  const currentBalance = displayData?.length > 0 ? displayData[displayData.length - 1].equity : 0.0;
  const rawPnl = displayData?.length > 0 && displayData[0].equity > 0 
    ? (currentBalance - displayData[0].equity) 
    : 0.0;
  const pnlPercent = displayData?.length > 0 && displayData[0].equity > 0
    ? ((rawPnl / displayData[0].equity) * 100).toFixed(2)
    : '0.00';

  return (
    <div style={{ maxWidth: '1400px', margin: '0 auto', padding: '32px 28px' }}>

      {/* ── Page Header ── */}
      <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', marginBottom: '32px', gap: '16px', flexWrap: 'wrap' }}>
        <div>
          <h1 style={{ fontSize: '26px', fontWeight: 700, color: 'white', letterSpacing: '-0.02em', lineHeight: 1 }}>
            Dashboard
          </h1>
          <p style={{ fontSize: '13px', color: '#64748b', marginTop: '6px' }}>
            Welcome back. Here is your real-time portfolio overview.
          </p>
        </div>

        {/* Action buttons */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexShrink: 0 }}>
          <button
            onClick={() => navigate('/paper-trading')}
            style={{
              display: 'flex', alignItems: 'center', gap: '7px',
              padding: '9px 16px', borderRadius: '12px',
              background: 'rgba(245, 158, 11, 0.1)',
              border: '1px solid rgba(245, 158, 11, 0.2)',
              color: '#fcd34d', fontSize: '13px', fontWeight: 600,
              cursor: 'pointer', transition: 'all 0.2s', whiteSpace: 'nowrap',
            }}
            onMouseEnter={(e) => { e.currentTarget.style.background = 'rgba(245, 158, 11, 0.18)'; e.currentTarget.style.borderColor = 'rgba(245, 158, 11, 0.35)' }}
            onMouseLeave={(e) => { e.currentTarget.style.background = 'rgba(245, 158, 11, 0.1)'; e.currentTarget.style.borderColor = 'rgba(245, 158, 11, 0.2)' }}
          >
            <Activity size={15} strokeWidth={2} />
            Paper Trading
          </button>
          <button
            onClick={() => navigate('/backtests')}
            style={{
              display: 'flex', alignItems: 'center', gap: '7px',
              padding: '9px 16px', borderRadius: '12px',
              background: 'rgba(129,140,248,0.1)',
              border: '1px solid rgba(129,140,248,0.2)',
              color: '#a5b4fc', fontSize: '13px', fontWeight: 600,
              cursor: 'pointer', transition: 'all 0.2s', whiteSpace: 'nowrap',
            }}
            onMouseEnter={(e) => { e.currentTarget.style.background = 'rgba(129,140,248,0.18)'; e.currentTarget.style.borderColor = 'rgba(129,140,248,0.35)' }}
            onMouseLeave={(e) => { e.currentTarget.style.background = 'rgba(129,140,248,0.1)'; e.currentTarget.style.borderColor = 'rgba(129,140,248,0.2)' }}
          >
            <Sparkles size={15} strokeWidth={2} />
            New Backtest
          </button>
          <button
            onClick={() => navigate('/bots/create')}
            style={{
              display: 'flex', alignItems: 'center', gap: '7px',
              padding: '9px 16px', borderRadius: '12px',
              background: 'rgba(129,140,248,0.1)',
              border: '1px solid rgba(129,140,248,0.2)',
              color: '#a5b4fc', fontSize: '13px', fontWeight: 600,
              cursor: 'pointer', transition: 'all 0.2s', whiteSpace: 'nowrap',
            }}
            onMouseEnter={(e) => { e.currentTarget.style.background = 'rgba(129,140,248,0.18)'; e.currentTarget.style.borderColor = 'rgba(129,140,248,0.35)' }}
            onMouseLeave={(e) => { e.currentTarget.style.background = 'rgba(129,140,248,0.1)'; e.currentTarget.style.borderColor = 'rgba(129,140,248,0.2)' }}
          >
            <Plus size={15} strokeWidth={2.5} />
            Create Bot
          </button>
          <button
            id="live-trading-btn"
            onClick={() => navigate('/live-trading')}
            style={{
              display: 'flex', alignItems: 'center', gap: '7px',
              padding: '9px 18px', borderRadius: '12px',
              background: 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
              border: 'none',
              color: 'white', fontSize: '13px', fontWeight: 700,
              cursor: 'pointer', transition: 'all 0.2s', whiteSpace: 'nowrap',
              boxShadow: '0 4px 18px rgba(16,185,129,0.4)',
            }}
            onMouseEnter={(e) => { e.currentTarget.style.opacity = '0.88' }}
            onMouseLeave={(e) => { e.currentTarget.style.opacity = '1' }}
          >
            <Zap size={15} strokeWidth={2.5} />
            Live Trading
          </button>
        </div>
      </div>

      {/* ── KPI Cards ── */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
          gap: '20px',
          marginBottom: '28px',
        }}
      >
        <MetricCard title="Active Bots"   value="7"      icon={Bot}       trend="+1"    />
        <MetricCard title="Total Trades"  value="342"    icon={Activity}  trend="+12"   />
        <MetricCard title="Win Rate"      value="73.4%"  icon={TrendingUp} trend="+2.1%" />
        <MetricCard title="Avg Return"    value="2.8%"   icon={DollarSign} trend="-0.4%" />
      </div>

      {/* ── Portfolio Chart ── */}
      <PortfolioPerformanceCard 
        data={displayData}
        title="Portfolio Performance"
        currentBalance={currentBalance}
        pnlPercent={pnlPercent}
        rawPnl={rawPnl}
        activeTimeframe={activeTimeframe}
        setActiveTimeframe={setActiveTimeframe}
        isError={mode === 'PAPER' ? paperError : false}
        mode={mode}
        onModeChange={setMode}
      />

      {/* ── Bottom Section ── */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'minmax(0,2fr) minmax(0,1fr)',
          gap: '20px',
        }}
        className="dashboard-bottom-grid"
      >
        {/* Recent Executions */}
        <div
          style={{
            background: 'linear-gradient(145deg, #131b2f 0%, #0f1729 100%)',
            border: '1px solid rgba(255,255,255,0.06)',
            borderRadius: '20px',
            padding: '24px 28px',
            boxShadow: '0 4px 24px rgba(0,0,0,0.25)',
          }}
        >
          <h3 style={{ fontSize: '15px', fontWeight: 600, color: 'white', marginBottom: '20px' }}>
            Recent Executions
          </h3>
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse' }}>
              <thead>
                <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                  {['Pair', 'Side', 'Time', 'Profit / Loss'].map((h, i) => (
                    <th
                      key={h}
                      style={{
                        paddingBottom: '12px',
                        fontSize: '10px', fontWeight: 700,
                        color: '#334155', letterSpacing: '0.1em', textTransform: 'uppercase',
                        textAlign: i === 3 ? 'right' : 'left',
                      }}
                    >
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {ledgerTrades.length === 0 && (
                  <tr>
                    <td colSpan="4" style={{ padding: '24px 0', textAlign: 'center', fontSize: '13px', color: '#64748b' }}>
                      No recent executions found
                    </td>
                  </tr>
                )}
                {ledgerTrades.slice(0, 5).map((trade, idx) => (
                  <tr
                    key={trade.id || idx}
                    style={{
                      borderBottom: idx < Math.min(ledgerTrades.length, 5) - 1 ? '1px solid rgba(255,255,255,0.04)' : 'none',
                      transition: 'background 0.15s',
                    }}
                    onMouseEnter={(e) => { e.currentTarget.style.background = 'rgba(255,255,255,0.02)' }}
                    onMouseLeave={(e) => { e.currentTarget.style.background = 'transparent' }}
                  >
                    <td style={{ padding: '14px 0', fontSize: '14px', fontWeight: 600, color: 'white' }}>
                      {trade.pair}
                    </td>
                    <td style={{ padding: '14px 0' }}>
                      <span style={{
                        padding: '3px 10px', borderRadius: '6px',
                        fontSize: '11px', fontWeight: 700, letterSpacing: '0.05em',
                        background: trade.side === 'BUY' ? 'rgba(16,185,129,0.1)' : 'rgba(244,63,94,0.1)',
                        color: trade.side === 'BUY' ? '#10b981' : '#f43f5e',
                        border: `1px solid ${trade.side === 'BUY' ? 'rgba(16,185,129,0.2)' : 'rgba(244,63,94,0.2)'}`,
                      }}>
                        {trade.side}
                      </span>
                    </td>
                    <td style={{ padding: '14px 0', fontSize: '13px', color: '#475569' }}>
                      {new Date(trade.time).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}
                    </td>
                    <td style={{
                      padding: '14px 0', textAlign: 'right',
                      fontSize: '14px', fontWeight: 700,
                      color: trade.isWin ? '#10b981' : '#f43f5e',
                    }}>
                      {trade.pnl >= 0 ? '+' : ''}${Math.abs(trade.pnl).toLocaleString(undefined, {minimumFractionDigits: 2})}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Market Overview */}
        <div
          style={{
            background: 'linear-gradient(145deg, #131b2f 0%, #0f1729 100%)',
            border: '1px solid rgba(255,255,255,0.06)',
            borderRadius: '20px',
            padding: '24px',
            boxShadow: '0 4px 24px rgba(0,0,0,0.25)',
          }}
        >
          <h3 style={{ fontSize: '15px', fontWeight: 600, color: 'white', marginBottom: '16px' }}>
            Market Overview
          </h3>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
            {MARKET_TICKERS.map((ticker) => (
              <div
                key={ticker.symbol}
                style={{
                  padding: '14px',
                  borderRadius: '14px',
                  border: '1px solid rgba(255,255,255,0.05)',
                  background: ticker.isUp ? 'rgba(16,185,129,0.03)' : 'rgba(244,63,94,0.03)',
                  transition: 'all 0.2s',
                  cursor: 'default',
                }}
                onMouseEnter={(e) => {
                  e.currentTarget.style.borderColor = ticker.isUp ? 'rgba(16,185,129,0.15)' : 'rgba(244,63,94,0.15)'
                  e.currentTarget.style.background = ticker.isUp ? 'rgba(16,185,129,0.07)' : 'rgba(244,63,94,0.06)'
                }}
                onMouseLeave={(e) => {
                  e.currentTarget.style.borderColor = 'rgba(255,255,255,0.05)'
                  e.currentTarget.style.background = ticker.isUp ? 'rgba(16,185,129,0.03)' : 'rgba(244,63,94,0.03)'
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                  <span style={{ fontSize: '11px', fontWeight: 700, color: '#64748b' }}>{ticker.symbol}</span>
                  {ticker.isUp
                    ? <ArrowUpRight size={14} style={{ color: '#10b981' }} />
                    : <ArrowDownRight size={14} style={{ color: '#f43f5e' }} />
                  }
                </div>
                <p style={{ fontSize: '15px', fontWeight: 700, color: 'white', lineHeight: 1, marginBottom: '4px' }}>
                  {ticker.price}
                </p>
                <p style={{ fontSize: '11px', fontWeight: 700, color: ticker.isUp ? '#10b981' : '#f43f5e' }}>
                  {ticker.change}
                </p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Responsive bottom grid fix */}
      <style>{`
        @media (max-width: 900px) {
          .dashboard-bottom-grid {
            grid-template-columns: 1fr !important;
          }
        }
      `}</style>
    </div>
  )
}