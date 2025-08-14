
// @ts-ignore
import React from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './stores/authStore'
import { useWebSocket } from './hooks/useWebSocket'
import { LoginPage } from './pages/LoginPage'
import { RegisterPage } from './pages/RegisterPage'
import { DashboardPage } from './pages/DashboardPage'
import { MarketplacePage } from './pages/MarketplacePage'
import { LeaderboardPage } from './pages/LeaderboardPage'
import ProfilePage from './pages/ProfilePage'
import { ReportsPage } from './pages/ReportsPage'
import MT5ConnectionPage from './pages/MT5ConnectionPage'
import CopyTradingPage from './pages/CopyTradingPage'
import { Layout } from './components/Layout'
import { Toaster } from './components/ui/toaster'
import { useEffect, useState } from 'react'


function App() {
  const { user, initializeAuth } = useAuthStore()
  const [sessionInitialized, setSessionInitialized] = useState(false)
  
  // Initialize session and auth state on app load
  useEffect(() => {
    const initializeApp = async () => {
      try {
        // ONLY use auth store - no more session service conflicts
        await initializeAuth()
        setSessionInitialized(true)
      } catch (error) {
        console.error('Failed to initialize auth:', error)
        setSessionInitialized(true)
      }
    }
    
    initializeApp()
  }, [initializeAuth])

  // Setup WebSocket connection for authenticated users
  useWebSocket(user?.id)

  // Show loading while session is initializing
  if (!sessionInitialized) {
    return (
      <div className="min-h-screen relative overflow-hidden flex items-center justify-center">
        {/* Enhanced background */}
        <div className="absolute inset-0 bg-gradient-to-br from-background via-background/95 to-background"></div>
        <div className="absolute inset-0 bg-gradient-to-tr from-primary/10 via-transparent to-accent/10"></div>
        
        {/* Floating elements */}
        <div className="absolute top-1/4 left-1/4 w-32 h-32 bg-primary/20 rounded-full blur-3xl animate-float"></div>
        <div className="absolute bottom-1/4 right-1/4 w-40 h-40 bg-accent/20 rounded-full blur-3xl animate-float" style={{animationDelay: '2s'}}></div>
        
        <div className="text-center relative z-10 animate-fade-in-up">
          <div className="relative mb-6">
            <div className="w-20 h-20 bg-gradient-to-br from-primary to-primary/80 rounded-2xl flex items-center justify-center shadow-xl shadow-primary/30 mx-auto animate-pulse-glow">
              <div className="w-8 h-8 border-3 border-current border-t-transparent rounded-full animate-spin text-primary-foreground"></div>
            </div>
            <div className="absolute inset-0 bg-primary/20 rounded-2xl blur-xl -z-10 animate-pulse"></div>
          </div>
          <h2 className="text-2xl font-bold bg-gradient-to-r from-foreground via-foreground to-foreground/80 bg-clip-text text-transparent mb-2">
            CopyArena
          </h2>
          <p className="text-lg text-muted-foreground/90 animate-pulse">
            Initializing your trading session...
          </p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-background">
      <Routes>
        {/* Public routes */}
        <Route path="/login" element={!user ? <LoginPage /> : <Navigate to="/dashboard" />} />
        <Route path="/register" element={!user ? <RegisterPage /> : <Navigate to="/dashboard" />} />
        
        {/* Protected routes */}
        <Route path="/" element={user ? <Layout /> : <Navigate to="/login" />}>
          <Route index element={<Navigate to="/dashboard" />} />
          <Route path="dashboard" element={<DashboardPage />} />
          <Route path="marketplace" element={<MarketplacePage />} />
          <Route path="copy-trading" element={<CopyTradingPage />} />
          <Route path="leaderboard" element={<LeaderboardPage />} />
          <Route path="profile" element={<ProfilePage />} />
          <Route path="reports" element={<ReportsPage />} />
          <Route path="mt5" element={<MT5ConnectionPage />} />
        </Route>
        
        {/* Fallback */}
        <Route path="*" element={<Navigate to={user ? "/dashboard" : "/login"} />} />
      </Routes>
      
      <Toaster />
    </div>
  )
}

export default App 