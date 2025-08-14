// @ts-ignore
import React from 'react'
import { Link, useLocation } from 'react-router-dom'
import { useAuthStore } from '../stores/authStore'
import { cn } from '../lib/utils'
import {
  LayoutDashboard,
  Users,
  Trophy,
  User,
  FileText,
  LogOut,
  Zap,
  Cable,
  Copy
} from 'lucide-react'
import { Button } from './ui/button'
import { Badge } from './ui/badge'

const navigation = [
  { name: 'Dashboard', href: '/dashboard', icon: LayoutDashboard },
  { name: 'Marketplace', href: '/marketplace', icon: Users },
  { name: 'Copy Trading', href: '/copy-trading', icon: Copy },
  { name: 'Leaderboard', href: '/leaderboard', icon: Trophy },
  { name: 'MT5 Connection', href: '/mt5', icon: Cable },
  { name: 'Profile', href: '/profile', icon: User },
  { name: 'Reports', href: '/reports', icon: FileText },
]

export function Sidebar() {
  const location = useLocation()
  const { user, logout } = useAuthStore()

  return (
    <div className="w-64 bg-gradient-to-b from-card/98 via-card to-card/95 border-r border-border/30 flex flex-col backdrop-blur-xl shadow-2xl relative overflow-hidden">
      {/* Animated background pattern */}
      <div className="absolute inset-0 bg-gradient-to-br from-primary/5 via-transparent to-accent/5 opacity-50"></div>
      
      {/* Logo */}
      <div className="relative p-4 border-b border-border/30 flex-shrink-0">
        <h1 className="text-xl font-bold text-primary flex items-center gap-2.5 group cursor-pointer">
          <div className="p-2.5 bg-gradient-to-br from-primary/20 to-primary/10 rounded-lg group-hover:from-primary/30 group-hover:to-primary/20 transition-all duration-300 shadow-md shadow-primary/15 group-hover:shadow-primary/25 group-hover:scale-110 float">
            <Zap className="h-5 w-5 text-primary group-hover:rotate-12 transition-transform duration-300" />
          </div>
          <span className="bg-gradient-to-r from-primary via-primary to-primary/80 bg-clip-text text-transparent gradient-text">
            CopyArena
          </span>
        </h1>
      </div>

      {/* User Info */}
      {user && (
        <div className="relative p-4 border-b border-border/30 group flex-shrink-0">
          <div className="flex items-center space-x-3">
            <div className="relative">
              <div className="w-12 h-12 bg-gradient-to-br from-primary via-primary to-primary/70 rounded-xl flex items-center justify-center shadow-lg shadow-primary/20 group-hover:shadow-primary/30 transition-all duration-300 group-hover:scale-105">
                <span className="text-primary-foreground font-bold text-lg">
                  {user.username ? user.username.charAt(0).toUpperCase() : 'U'}
                </span>
              </div>
              <div className="absolute -bottom-0.5 -right-0.5 w-4 h-4 bg-gradient-to-r from-status-online to-status-online/80 rounded-full border-2 border-card shadow-md shadow-status-online/20 status-indicator"></div>
            </div>
            <div className="flex-1 min-w-0">
              <p className="font-bold text-base text-foreground truncate group-hover:scale-105 transition-transform duration-200">{user.username || 'Loading...'}</p>
              <div className="flex items-center space-x-1.5 mt-1">
                <Badge variant="glass" className="text-xs px-2 py-0.5">
                  Lv.{user.level ?? 1}
                </Badge>
                <Badge 
                  variant={user.subscription_plan === 'pro' ? 'default' : 'outline'}
                  className="text-xs capitalize px-2 py-0.5"
                >
                  {user.subscription_plan ?? 'free'}
                </Badge>
              </div>
            </div>
          </div>
          
          {/* Compact XP and Credits */}
          <div className="mt-3 grid grid-cols-2 gap-2">
            <div className="bg-gradient-to-br from-muted/15 to-muted/5 backdrop-blur-sm rounded-lg p-2 text-center border border-border/10 shadow-sm hover:shadow-md transition-all duration-300 hover:scale-105">
              <p className="text-xs text-muted-foreground uppercase tracking-wider font-medium">XP</p>
              <p className="font-bold text-sm bg-gradient-to-r from-primary to-primary/80 bg-clip-text text-transparent">
                {user.xp_points ? user.xp_points.toLocaleString() : '0'}
              </p>
            </div>
            <div className="bg-gradient-to-br from-muted/15 to-muted/5 backdrop-blur-sm rounded-lg p-2 text-center border border-border/10 shadow-sm hover:shadow-md transition-all duration-300 hover:scale-105">
              <p className="text-xs text-muted-foreground uppercase tracking-wider font-medium">Credits</p>
              <p className="font-bold text-sm bg-gradient-to-r from-accent-foreground to-accent-foreground/80 bg-clip-text text-transparent">
                {user.credits ?? 0}
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Navigation */}
      <nav className="relative flex-1 overflow-y-auto p-4 space-y-2 min-h-0">
        <div className="space-y-2">
          {navigation.map((item, index) => {
            const isActive = location.pathname === item.href
            return (
              <Link
                key={item.name}
                to={item.href}
                className={cn(
                  'group flex items-center space-x-4 px-4 py-3 rounded-2xl text-sm font-semibold transition-all duration-300 relative overflow-hidden',
                  isActive
                    ? 'bg-gradient-to-r from-primary to-primary/90 text-primary-foreground shadow-xl shadow-primary/30 scale-105'
                    : 'text-muted-foreground hover:text-foreground hover:bg-gradient-to-r hover:from-accent/30 hover:to-accent/10 hover:scale-105 hover:shadow-lg'
                )}
                style={{
                  animationDelay: `${index * 50}ms`
                }}
              >
                <div className={cn(
                  "p-2 rounded-xl transition-all duration-300 shadow-sm flex-shrink-0",
                  isActive 
                    ? "bg-primary-foreground/20 shadow-lg shadow-primary-foreground/20" 
                    : "group-hover:bg-accent/50 group-hover:scale-110 group-hover:shadow-md"
                )}>
                  <item.icon className={cn(
                    "h-5 w-5 transition-transform duration-300",
                    isActive ? "" : "group-hover:scale-110"
                  )} />
                </div>
                <span className="relative z-10 group-hover:translate-x-1 transition-transform duration-300 flex-1 truncate">
                  {item.name}
                </span>
                {isActive && (
                  <>
                    <div className="absolute inset-0 bg-gradient-to-r from-primary/20 via-primary/10 to-transparent rounded-2xl"></div>
                    <div className="absolute right-0 top-1/2 -translate-y-1/2 w-1 h-8 bg-primary-foreground rounded-l-full shadow-lg"></div>
                  </>
                )}
                {!isActive && (
                  <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/5 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300 rounded-2xl"></div>
                )}
              </Link>
            )
          })}
        </div>
      </nav>

      {/* Logout */}
      <div className="relative p-3 border-t border-border/30 flex-shrink-0">
        <Button
          variant="ghost"
          size="sm"
          className="w-full justify-start hover:bg-destructive/10 hover:text-destructive hover:scale-105 transition-all duration-300 group"
          onClick={logout}
        >
          <LogOut className="h-4 w-4 mr-2.5 group-hover:rotate-12 transition-transform duration-300" />
          <span className="font-medium text-sm">Logout</span>
        </Button>
      </div>
    </div>
  )
} 