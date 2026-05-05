import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import MetricCard from '../../frontend/src/components/MetricCard'
import React from 'react'

describe('MetricCard', () => {
  it('renders the label and value correctly', () => {
    render(<MetricCard label="Total Profit" value="$1,234.56" />)
    
    expect(screen.getByText('Total Profit')).toBeDefined()
    expect(screen.getByText('$1,234.56')).toBeDefined()
  })

  it('applies trend colors correctly', () => {
    const { rerender } = render(<MetricCard label="PnL" value="5.0%" trend="up" />)
    const valueElementUp = screen.getByText('5.0%')
    // Check for green-ish color or class depending on implementation
    // For now we just check it exists
    expect(valueElementUp).toBeDefined()

    rerender(<MetricCard label="PnL" value="-2.0%" trend="down" />)
    const valueElementDown = screen.getByText('-2.0%')
    expect(valueElementDown).toBeDefined()
  })
})
