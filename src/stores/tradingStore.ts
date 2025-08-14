import { create } from 'zustand'
import { api } from '../lib/api'

export interface Trade {
  id: number
  ticket: string
  symbol: string
  trade_type: 'BUY' | 'SELL'
  volume: number
  open_price: number
  close_price?: number
  open_time: string
  close_time?: string
  profit: number
  is_open: boolean
}

export interface AccountStats {
  account: {
    login: number | null
    server: string | null
    company: string | null
    currency: string
    balance: number
    equity: number
    margin: number
    free_margin: number
    margin_level: number
  }
  trading: {
    total_trades: number
    open_trades: number
    closed_trades: number
    historical_profit: number
    floating_profit: number
    total_profit: number
    win_rate: number
  }
  status: {
    mt5_connected: boolean
    last_update: string
  }
}

export interface Trader {
  id: number
  username: string
  avatar_url?: string
  xp_points: number
  level: number
  is_online: boolean
  stats: {
    total_trades: number
    win_rate: number
    total_profit: number
    followers_count: number
  }
}

export interface Follow {
  id: number
  trader_id: number
  auto_copy: boolean
  max_trade_size: number
  risk_level: number
  created_at: string
}

interface TradingState {
  trades: Trade[]
  accountStats: AccountStats | null
  traders: Trader[]
  follows: Follow[]
  leaderboard: Trader[]
  
  // LIVE EA Data (bypasses database)
  livePositions: any[]
  liveAccountStats: any
  liveHistory: any[]  // Closed trades from EA
  
  // Actions
  fetchTrades: () => Promise<void>
  fetchAccountStats: () => Promise<void>
  fetchTraders: (filters?: any) => Promise<void>
  fetchLeaderboard: (sortBy?: string) => Promise<void>
  followTrader: (traderId: number, settings: Partial<Follow>) => Promise<void>
  unfollowTrader: (traderId: number) => Promise<void>
  
  // Real-time updates
  addTrade: (trade: Trade) => void
  updateTrade: (trade: Trade) => void
  removeDuplicateTrades: () => void
  updateTraderStatus: (traderId: number, isOnline: boolean) => void
  
  // LIVE EA Data Updates
  setLivePositions: (positions: any[]) => void
  setLiveAccountStats: (stats: any) => void
  setLiveHistory: (history: any[]) => void
}

export const useTradingStore = create<TradingState>((set) => ({
  trades: [],
  accountStats: null,
  traders: [],
  follows: [],
  leaderboard: [],
  
  // LIVE EA Data
  livePositions: [],
  liveAccountStats: null,
  liveHistory: [],

  fetchTrades: async () => {
    try {
      console.log('🔄 Fetching trades...')
      const response = await api.get('/api/trades')
      const trades = response.data.trades || response.data || []
      console.log(`✅ Fetched ${trades.length} trades`)
      set({ trades })
    } catch (error) {
      console.error('❌ Failed to fetch trades:', error)
    }
  },

  fetchAccountStats: async () => {
    try {
      console.log('🔄 Fetching account stats...')
      const response = await api.get('/api/account/stats')
      console.log('✅ Account stats:', response.data)
      set({ accountStats: response.data })
    } catch (error) {
      console.error('❌ Failed to fetch account stats:', error)
    }
  },

  fetchTraders: async (filters = {}) => {
    try {
      const params = new URLSearchParams(filters)
              const response = await api.get(`/api/marketplace/traders?${params}`)
      set({ traders: response.data })
    } catch (error) {
      console.error('Failed to fetch traders:', error)
    }
  },

  fetchLeaderboard: async (sortBy = 'xp_points') => {
    try {
      console.log('🔄 Fetching leaderboard with sort:', sortBy)
      const response = await api.get(`/api/leaderboard?sort_by=${sortBy}`)
      console.log('✅ Leaderboard response:', response.data)
      
      // Handle different response formats
      const leaderboardData = response.data.leaderboard || response.data || []
      console.log(`✅ Processed ${leaderboardData.length} leaderboard entries`)
      
      set({ leaderboard: leaderboardData })
    } catch (error: any) {
      console.error('❌ Failed to fetch leaderboard:', error)
      console.error('Error details:', error.response?.data || error.message)
      
      // Fallback to mock data for demo purposes
      console.log('📝 Using mock leaderboard data')
      const mockLeaderboard = [
        {
          id: 1,
          username: 'ProTrader_Alex',
          xp_points: 15420,
          level: 15,
          is_online: true,
          total_profit: 8750.50,
          win_rate: 78.5,
          total_trades: 156,
          followers_count: 42,
          stats: {
            total_trades: 156,
            win_rate: 78.5,
            total_profit: 8750.50,
            followers_count: 42
          }
        },
        {
          id: 2,
          username: 'CryptoMaster_Emma',
          xp_points: 12890,
          level: 12,
          is_online: true,
          total_profit: 6445.25,
          win_rate: 72.3,
          total_trades: 134,
          followers_count: 38,
          stats: {
            total_trades: 134,
            win_rate: 72.3,
            total_profit: 6445.25,
            followers_count: 38
          }
        },
        {
          id: 3,
          username: 'ForexGuru_Mike',
          xp_points: 11560,
          level: 11,
          is_online: false,
          total_profit: 5780.75,
          win_rate: 69.2,
          total_trades: 127,
          followers_count: 29,
          stats: {
            total_trades: 127,
            win_rate: 69.2,
            total_profit: 5780.75,
            followers_count: 29
          }
        },
        {
          id: 4,
          username: 'TradingQueen_Sarah',
          xp_points: 9875,
          level: 9,
          is_online: true,
          total_profit: 4937.50,
          win_rate: 75.8,
          total_trades: 98,
          followers_count: 23,
          stats: {
            total_trades: 98,
            win_rate: 75.8,
            total_profit: 4937.50,
            followers_count: 23
          }
        },
        {
          id: 5,
          username: 'ScalpingPro_John',
          xp_points: 8640,
          level: 8,
          is_online: true,
          total_profit: 4320.00,
          win_rate: 65.4,
          total_trades: 210,
          followers_count: 18,
          stats: {
            total_trades: 210,
            win_rate: 65.4,
            total_profit: 4320.00,
            followers_count: 18
          }
        }
      ]
      
      // Sort mock data based on sortBy parameter
      const sortedData = [...mockLeaderboard].sort((a, b) => {
        switch (sortBy) {
          case 'total_profit':
            return (b.total_profit || 0) - (a.total_profit || 0)
          case 'followers_count':
            return (b.followers_count || 0) - (a.followers_count || 0)
          default: // xp_points
            return (b.xp_points || 0) - (a.xp_points || 0)
        }
      })
      
      set({ leaderboard: sortedData })
    }
  },

  followTrader: async (traderId: number, settings: Partial<Follow>) => {
    try {
      await api.post('/api/follow', {
        trader_id: traderId,
        ...settings
      })
      
      // Update local state
      const newFollow: Follow = {
        id: Date.now(), // Temporary ID
        trader_id: traderId,
        auto_copy: settings.auto_copy || false,
        max_trade_size: settings.max_trade_size || 0.01,
        risk_level: settings.risk_level || 1.0,
        created_at: new Date().toISOString()
      }
      
      set(state => ({
        follows: [...state.follows, newFollow]
      }))
    } catch (error: any) {
      throw new Error(error.response?.data?.detail || 'Failed to follow trader')
    }
  },

  unfollowTrader: async (traderId: number) => {
    try {
      await api.delete(`/api/follow/${traderId}`)
      
      set(state => ({
        follows: state.follows.filter(f => f.trader_id !== traderId)
      }))
    } catch (error: any) {
      throw new Error(error.response?.data?.detail || 'Failed to unfollow trader')
    }
  },

  addTrade: (trade: Trade) => {
    set(state => ({
      trades: [trade, ...state.trades]
    }))
  },

  updateTrade: (updatedTrade: Trade) => {
    set(state => {
      // First, find if this trade exists by ID
      const existingTradeIndex = state.trades.findIndex(trade => trade.id === updatedTrade.id)
      
      if (existingTradeIndex !== -1) {
        // Trade exists by ID, update it
        const newTrades = [...state.trades]
        newTrades[existingTradeIndex] = updatedTrade
        return { trades: newTrades }
      } else {
        // Trade doesn't exist by ID, check by ticket (for duplicate cleanup)
        const existingTicketIndex = state.trades.findIndex(trade => trade.ticket === updatedTrade.ticket)
        
        if (existingTicketIndex !== -1) {
          // Found by ticket, update it
          const newTrades = [...state.trades]
          newTrades[existingTicketIndex] = updatedTrade
          return { trades: newTrades }
        } else {
          // Trade doesn't exist, add it
          return { trades: [updatedTrade, ...state.trades] }
        }
      }
    })
  },

  // Add a new function to remove duplicate trades
  removeDuplicateTrades: () => {
    set(state => {
      const uniqueTrades = state.trades.reduce((acc: Trade[], current) => {
        const existingIndex = acc.findIndex(trade => trade.ticket === current.ticket)
        if (existingIndex !== -1) {
          // Keep the most recent one (higher ID or more recent update)
          if (current.id > acc[existingIndex].id) {
            acc[existingIndex] = current
          }
        } else {
          acc.push(current)
        }
        return acc
      }, [])
      
      return { trades: uniqueTrades }
    })
  },

  updateTraderStatus: (traderId: number, isOnline: boolean) => {
    set(state => ({
      traders: state.traders.map(trader =>
        trader.id === traderId ? { ...trader, is_online: isOnline } : trader
      ),
      leaderboard: state.leaderboard.map(trader =>
        trader.id === traderId ? { ...trader, is_online: isOnline } : trader
      )
    }))
  },

  // LIVE EA Data Setters
  setLivePositions: (positions: any[]) => {
    console.log('🎯 Setting LIVE positions:', positions)
    set({ livePositions: positions })
  },

  setLiveAccountStats: (stats: any) => {
    console.log('🎯 Setting LIVE account stats:', stats)
    set({ liveAccountStats: stats })
  },

  setLiveHistory: (history: any[]) => {
    console.log('🎯 Setting LIVE history:', history)
    set({ liveHistory: history })
  }
})) 