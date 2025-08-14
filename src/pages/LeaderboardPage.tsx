// @ts-ignore
import React, { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { useTradingStore } from '../stores/tradingStore'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card'
import { Button } from '../components/ui/button'
import { Badge } from '../components/ui/badge'
import { Trophy, Medal, Award, TrendingUp, Users, Target, RefreshCw, AlertCircle } from 'lucide-react'
import { formatCurrency } from '../lib/utils'
import { AnimatedDiv, StaggeredContainer } from '../components/ui/animated'

type SortOption = 'xp_points' | 'total_profit' | 'followers_count'

export function LeaderboardPage() {
  const { leaderboard, fetchLeaderboard } = useTradingStore()
  const [sortBy, setSortBy] = useState<SortOption>('xp_points')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const loadLeaderboard = async (sort: SortOption) => {
    setLoading(true)
    setError(null)
    try {
      await fetchLeaderboard(sort)
    } catch (err) {
      // Don't show error since we have fallback data
      console.log('Using fallback leaderboard data due to API error:', err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadLeaderboard(sortBy)
  }, [sortBy])

  const handleSortChange = (newSort: SortOption) => {
    setSortBy(newSort)
  }

  const handleRefresh = () => {
    loadLeaderboard(sortBy)
  }

  const getRankIcon = (rank: number) => {
    switch (rank) {
      case 1:
        return <Trophy className="h-6 w-6 text-yellow-500" />
      case 2:
        return <Medal className="h-6 w-6 text-gray-400" />
      case 3:
        return <Award className="h-6 w-6 text-orange-500" />
      default:
        return <span className="text-lg font-bold text-muted-foreground">#{rank}</span>
    }
  }

  const getSortLabel = (sort: SortOption) => {
    switch (sort) {
      case 'xp_points':
        return 'XP Points'
      case 'total_profit':
        return 'Total Profit'
      case 'followers_count':
        return 'Followers'
    }
  }

  const getSortValue = (trader: any, sort: SortOption) => {
    switch (sort) {
      case 'xp_points':
        return trader.xp_points?.toLocaleString() || '0'
      case 'total_profit':
        return formatCurrency(trader.total_profit || 0)
      case 'followers_count':
        return (trader.followers_count || trader.stats?.followers_count || 0).toString()
    }
  }

  return (
    <StaggeredContainer className="space-y-6">
      {/* Header */}
      <AnimatedDiv variant="fadeInUp">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold bg-gradient-to-r from-foreground to-foreground/80 bg-clip-text text-transparent">
              🏆 Leaderboard
            </h1>
            <p className="text-muted-foreground mt-1">
              See how you rank against other traders in the community.
            </p>
          </div>
          <Button
            variant="ghost"
            size="icon"
            onClick={handleRefresh}
            disabled={loading}
            className="hover:bg-accent/50"
          >
            <RefreshCw className={`h-5 w-5 ${loading ? 'animate-spin' : ''}`} />
          </Button>
        </div>
      </AnimatedDiv>

      {/* Sort Options */}
      <AnimatedDiv variant="fadeInUp" delay={0.1}>
        <Card className="card-hover">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Target className="h-5 w-5 text-primary" />
              Sort By
            </CardTitle>
            <CardDescription>Choose how to rank traders</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="flex flex-wrap gap-3">
              {(['xp_points', 'total_profit', 'followers_count'] as SortOption[]).map((option) => (
                <Button
                  key={option}
                  variant={sortBy === option ? "default" : "outline"}
                  onClick={() => handleSortChange(option)}
                  disabled={loading}
                  className="flex items-center space-x-2 transition-all duration-200"
                >
                  {option === 'xp_points' && <TrendingUp className="h-4 w-4" />}
                  {option === 'total_profit' && <Target className="h-4 w-4" />}
                  {option === 'followers_count' && <Users className="h-4 w-4" />}
                  <span>{getSortLabel(option)}</span>
                </Button>
              ))}
            </div>
          </CardContent>
        </Card>
      </AnimatedDiv>

      {/* Leaderboard */}
      <AnimatedDiv variant="fadeInUp" delay={0.2}>
        <Card className="card-hover">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Trophy className="h-5 w-5 text-primary" />
              Rankings
            </CardTitle>
            <CardDescription>
              Ranked by {getSortLabel(sortBy).toLowerCase()}
            </CardDescription>
          </CardHeader>
          <CardContent>
            {error && (
              <motion.div
                initial={{ opacity: 0, y: -20 }}
                animate={{ opacity: 1, y: 0 }}
                className="bg-destructive/10 border border-destructive/20 rounded-lg p-4 mb-6 flex items-center gap-3"
              >
                <AlertCircle className="h-5 w-5 text-destructive flex-shrink-0" />
                <div>
                  <p className="text-sm font-medium text-destructive">{error}</p>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={handleRefresh}
                    className="mt-2 h-7 text-xs"
                  >
                    Try Again
                  </Button>
                </div>
              </motion.div>
            )}

            {loading ? (
              <div className="space-y-4">
                {[...Array(5)].map((_, i) => (
                  <div key={i} className="flex items-center justify-between p-4 rounded-xl border bg-muted/20 animate-pulse">
                    <div className="flex items-center space-x-4">
                      <div className="w-12 h-8 bg-muted rounded"></div>
                      <div className="w-10 h-10 bg-muted rounded-full"></div>
                      <div className="space-y-2">
                        <div className="w-24 h-4 bg-muted rounded"></div>
                        <div className="w-16 h-3 bg-muted rounded"></div>
                      </div>
                    </div>
                    <div className="text-right space-y-2">
                      <div className="w-20 h-5 bg-muted rounded"></div>
                      <div className="w-16 h-3 bg-muted rounded"></div>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="space-y-3">
                {leaderboard.map((trader, index) => {
                  const rank = index + 1
                  return (
                    <motion.div
                      key={trader.id}
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: index * 0.05 }}
                      className={`flex items-center justify-between p-4 rounded-xl border transition-all duration-200 hover:shadow-md hover:scale-[1.02] ${
                        rank <= 3 
                          ? 'bg-gradient-to-r from-primary/5 to-accent/5 border-primary/20' 
                          : 'bg-card hover:bg-accent/10'
                      }`}
                    >
                      <div className="flex items-center space-x-4">
                        {/* Rank */}
                        <div className="flex-shrink-0 w-12 flex justify-center">
                          {getRankIcon(rank)}
                        </div>

                        {/* Trader Info */}
                        <div className="flex items-center space-x-3">
                          <div className="relative">
                            <div className="w-12 h-12 bg-gradient-to-br from-primary to-primary/80 rounded-xl flex items-center justify-center shadow-lg shadow-primary/20">
                              <span className="text-primary-foreground font-bold text-lg">
                                {trader.username?.charAt(0).toUpperCase() || 'U'}
                              </span>
                            </div>
                            <div className={`absolute -bottom-1 -right-1 w-4 h-4 rounded-full border-2 border-card ${
                              trader.is_online ? 'bg-status-online' : 'bg-status-offline'
                            }`} />
                          </div>
                          <div>
                            <div className="flex items-center space-x-2">
                              <h3 className="font-bold text-base">{trader.username}</h3>
                            </div>
                            <div className="flex items-center space-x-2 mt-1">
                              <Badge variant="glass" className="text-xs">
                                Level {trader.level || 1}
                              </Badge>
                              {rank <= 3 && (
                                <Badge variant="default" className="text-xs">
                                  🏆 Top {rank}
                                </Badge>
                              )}
                            </div>
                          </div>
                        </div>
                      </div>

                      {/* Stats */}
                      <div className="text-right">
                        <div className="text-lg font-bold bg-gradient-to-r from-foreground to-foreground/80 bg-clip-text text-transparent">
                          {getSortValue(trader, sortBy)}
                        </div>
                        <div className="text-sm text-muted-foreground">
                          {sortBy === 'xp_points' && `Level ${trader.level || 1}`}
                          {sortBy === 'total_profit' && `${trader.stats?.total_trades || 0} trades`}
                          {sortBy === 'followers_count' && 'followers'}
                        </div>
                      </div>
                    </motion.div>
                  )
                })}
              </div>
            )}

            {!loading && !error && leaderboard.length === 0 && (
              <motion.div
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                className="text-center py-16"
              >
                <div className="relative mb-6">
                  <Trophy className="h-16 w-16 text-muted-foreground/50 mx-auto" />
                  <div className="absolute inset-0 bg-gradient-to-t from-background to-transparent"></div>
                </div>
                <h3 className="text-xl font-bold mb-2">No rankings available</h3>
                <p className="text-muted-foreground mb-4">
                  Be the first to start trading and climb the leaderboard!
                </p>
                <Button variant="outline" onClick={handleRefresh}>
                  <RefreshCw className="h-4 w-4 mr-2" />
                  Refresh
                </Button>
              </motion.div>
            )}
          </CardContent>
        </Card>
      </AnimatedDiv>

      {/* Achievement Info */}
      <AnimatedDiv variant="fadeInUp" delay={0.3}>
        <Card className="card-hover">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Award className="h-5 w-5 text-primary" />
              How Rankings Work
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 text-sm">
              <motion.div 
                className="flex items-start space-x-3 p-4 rounded-xl bg-gradient-to-br from-primary/5 to-primary/2 border border-primary/10"
                whileHover={{ scale: 1.02 }}
                transition={{ duration: 0.2 }}
              >
                <TrendingUp className="h-6 w-6 text-primary mt-0.5 flex-shrink-0" />
                <div>
                  <h4 className="font-bold text-base mb-1">XP Points</h4>
                  <p className="text-muted-foreground text-sm">
                    Earned from profitable trades. 1 USD profit = 10 XP.
                  </p>
                </div>
              </motion.div>
              <motion.div 
                className="flex items-start space-x-3 p-4 rounded-xl bg-gradient-to-br from-accent/5 to-accent/2 border border-accent/10"
                whileHover={{ scale: 1.02 }}
                transition={{ duration: 0.2 }}
              >
                <Target className="h-6 w-6 text-accent mt-0.5 flex-shrink-0" />
                <div>
                  <h4 className="font-bold text-base mb-1">Total Profit</h4>
                  <p className="text-muted-foreground text-sm">
                    Cumulative profit from all completed trades.
                  </p>
                </div>
              </motion.div>
              <motion.div 
                className="flex items-start space-x-3 p-4 rounded-xl bg-gradient-to-br from-secondary/5 to-secondary/2 border border-secondary/10"
                whileHover={{ scale: 1.02 }}
                transition={{ duration: 0.2 }}
              >
                <Users className="h-6 w-6 text-secondary-foreground mt-0.5 flex-shrink-0" />
                <div>
                  <h4 className="font-bold text-base mb-1">Followers</h4>
                  <p className="text-muted-foreground text-sm">
                    Number of traders copying your strategies.
                  </p>
                </div>
              </motion.div>
            </div>
          </CardContent>
        </Card>
      </AnimatedDiv>
    </StaggeredContainer>
  )
} 