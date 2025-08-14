// @ts-ignore
import React, { useState } from 'react'
import { useAuthStore } from '../stores/authStore'
import { Button } from './ui/button'
import { SubscriptionModal } from './SubscriptionModal'
import { Bell, Settings, CreditCard } from 'lucide-react'

export function Header() {
  const { user } = useAuthStore()
  const [subscriptionModalOpen, setSubscriptionModalOpen] = useState(false)
  const [subscriptionModalTab, setSubscriptionModalTab] = useState<'subscriptions' | 'credits'>('subscriptions')

  const handleUpgrade = () => {
    setSubscriptionModalTab('subscriptions')
    setSubscriptionModalOpen(true)
  }

  const handleBuyCredits = () => {
    setSubscriptionModalTab('credits')
    setSubscriptionModalOpen(true)
  }

  return (
    <header className="border-b border-border/30 bg-gradient-to-r from-card/95 via-card to-card/95 px-6 py-4 backdrop-blur-xl shadow-lg relative overflow-hidden">
      {/* Subtle gradient overlay */}
      <div className="absolute inset-0 bg-gradient-to-r from-transparent via-primary/5 to-transparent"></div>
      
      <div className="relative flex items-center justify-between">
        <div className="flex items-center space-x-6">
          <div className="flex items-center space-x-3 group">
            <div className="relative">
              <div className="w-3 h-3 bg-status-online rounded-full animate-pulse shadow-lg shadow-status-online/50 status-indicator"></div>
              <div className="absolute inset-0 w-3 h-3 bg-status-online rounded-full animate-ping opacity-50"></div>
            </div>
            <span className="text-sm font-semibold text-status-online group-hover:scale-105 transition-transform duration-200">
              Online
            </span>
          </div>
        </div>

        <div className="flex items-center space-x-4">
          {/* Subscription Status */}
          {user?.subscription_plan === 'free' && (
            <Button
              variant="glow"
              size="sm"
              onClick={handleUpgrade}
              className="shimmer relative overflow-hidden"
            >
              <span className="relative z-10 flex items-center gap-2">
                ✨ Upgrade to Pro
              </span>
            </Button>
          )}

          {/* Credits */}
          <div className="flex items-center space-x-3 bg-gradient-to-r from-muted/20 to-muted/10 backdrop-blur-sm rounded-xl px-4 py-3 border border-border/20 shadow-lg group hover:shadow-xl transition-all duration-300">
            <div className="p-2 bg-gradient-to-br from-accent/30 to-accent/20 rounded-lg group-hover:scale-110 transition-transform duration-200">
              <CreditCard className="h-4 w-4 text-accent-foreground" />
            </div>
            <div className="flex flex-col">
              <span className="text-xs text-muted-foreground font-medium uppercase tracking-wide">Credits</span>
              <span className="text-sm font-bold bg-gradient-to-r from-foreground to-foreground/80 bg-clip-text text-transparent">
                {user?.credits || 0}
              </span>
            </div>
            <Button
              variant="ghost"
              size="sm"
              onClick={handleBuyCredits}
              className="text-xs font-semibold hover:bg-accent/30 hover:scale-105 transition-all duration-200"
            >
              + Buy
            </Button>
          </div>

          {/* Action Buttons */}
          <div className="flex items-center space-x-2">
            <Button 
              variant="ghost" 
              size="icon"
              className="relative hover:bg-accent/30 hover:scale-110 transition-all duration-200 group"
            >
              <Bell className="h-5 w-5 group-hover:animate-wiggle" />
              <div className="absolute -top-1 -right-1 w-2.5 h-2.5 bg-gradient-to-r from-primary to-primary/80 rounded-full animate-pulse-glow shadow-lg shadow-primary/50"></div>
            </Button>

            <Button 
              variant="ghost" 
              size="icon"
              className="hover:bg-accent/30 hover:scale-110 transition-all duration-200 group"
            >
              <Settings className="h-5 w-5 group-hover:rotate-90 transition-transform duration-300" />
            </Button>
          </div>
        </div>
      </div>

      <SubscriptionModal 
        isOpen={subscriptionModalOpen}
        onClose={() => setSubscriptionModalOpen(false)}
        initialTab={subscriptionModalTab}
      />
    </header>
  )
} 