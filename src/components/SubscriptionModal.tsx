
import { useState, useEffect } from 'react'
import { X, Check, Loader2, CreditCard } from 'lucide-react'
import { Button } from './ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/card'
import { Badge } from './ui/badge'
import { api } from '../lib/api'
import { useAuthStore } from '../stores/authStore'

interface SubscriptionModalProps {
  isOpen: boolean
  onClose: () => void
  initialTab?: 'subscriptions' | 'credits'
}

interface SubscriptionPlan {
  name: string
  price_id: string
  amount: number
  currency: string
  interval: string
  features: string[]
}

interface CreditPackage {
  name: string
  credits: number
  price: number
  bonus_credits: number
}

export function SubscriptionModal({ isOpen, onClose, initialTab = 'subscriptions' }: SubscriptionModalProps) {
  const [activeTab, setActiveTab] = useState(initialTab)
  const [loading, setLoading] = useState(false)
  const [plans, setPlans] = useState<Record<string, SubscriptionPlan>>({})
  const [creditPackages, setCreditPackages] = useState<Record<string, CreditPackage>>({})
  const [subscriptionStatus, setSubscriptionStatus] = useState<any>(null)
  const { user } = useAuthStore()

  useEffect(() => {
    if (isOpen) {
      fetchPlans()
      fetchSubscriptionStatus()
    }
  }, [isOpen])

  const fetchPlans = async () => {
    try {
      const response = await api.get('/api/stripe/plans')
      setPlans(response.data.subscription_plans)
      setCreditPackages(response.data.credit_packages)
    } catch (error) {
      console.error('Failed to fetch plans:', error)
    }
  }

  const fetchSubscriptionStatus = async () => {
    try {
      const response = await api.get('/api/stripe/subscription-status')
      setSubscriptionStatus(response.data)
    } catch (error) {
      console.error('Failed to fetch subscription status:', error)
    }
  }

  const handleSubscriptionUpgrade = async (planKey: string) => {
    setLoading(true)
    try {
      const response = await api.post('/api/stripe/create-subscription-checkout', {
        plan: planKey
      })
      
      // Redirect to Stripe checkout
      window.location.href = response.data.checkout_url
    } catch (error: any) {
      console.error('Failed to create checkout:', error)
      alert(error.response?.data?.detail || 'Failed to create checkout session')
    } finally {
      setLoading(false)
    }
  }

  const handleCreditPurchase = async (packageKey: string) => {
    setLoading(true)
    try {
      const response = await api.post('/api/stripe/create-credits-checkout', {
        package: packageKey
      })
      
      // Redirect to Stripe checkout
      window.location.href = response.data.checkout_url
    } catch (error: any) {
      console.error('Failed to create checkout:', error)
      alert(error.response?.data?.detail || 'Failed to create checkout session')
    } finally {
      setLoading(false)
    }
  }

  const handleCancelSubscription = async () => {
    if (!confirm('Are you sure you want to cancel your subscription? It will remain active until the end of your current billing period.')) {
      return
    }

    setLoading(true)
    try {
      await api.post('/api/stripe/cancel-subscription')
      alert('Subscription will be canceled at the end of your current billing period')
      fetchSubscriptionStatus()
    } catch (error: any) {
      console.error('Failed to cancel subscription:', error)
      alert(error.response?.data?.detail || 'Failed to cancel subscription')
    } finally {
      setLoading(false)
    }
  }

  if (!isOpen) return null

  return (
    <div className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4">
      <div className="bg-card rounded-2xl shadow-2xl max-w-4xl w-full max-h-[90vh] overflow-y-auto">
        <div className="flex items-center justify-between p-6 border-b">
          <h2 className="text-2xl font-bold">Subscription & Credits</h2>
          <Button variant="ghost" size="icon" onClick={onClose}>
            <X className="h-5 w-5" />
          </Button>
        </div>

        {/* Tabs */}
        <div className="flex border-b">
          <button
            className={`px-6 py-3 font-medium transition-colors ${
              activeTab === 'subscriptions'
                ? 'text-primary border-b-2 border-primary'
                : 'text-muted-foreground hover:text-foreground'
            }`}
            onClick={() => setActiveTab('subscriptions')}
          >
            Subscription Plans
          </button>
          <button
            className={`px-6 py-3 font-medium transition-colors ${
              activeTab === 'credits'
                ? 'text-primary border-b-2 border-primary'
                : 'text-muted-foreground hover:text-foreground'
            }`}
            onClick={() => setActiveTab('credits')}
          >
            Buy Credits
          </button>
        </div>

        <div className="p-6">
          {activeTab === 'subscriptions' && (
            <div className="space-y-6">
              {/* Current Subscription Status */}
              {subscriptionStatus && (
                <Card>
                  <CardHeader>
                    <CardTitle>Current Subscription</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="flex items-center justify-between">
                      <div>
                        <Badge variant="outline" className="mb-2">
                          {subscriptionStatus.subscription_plan?.toUpperCase() || 'FREE'}
                        </Badge>
                        <p className="text-sm text-muted-foreground">
                          Status: {subscriptionStatus.subscription_status || 'inactive'}
                        </p>
                        {subscriptionStatus.current_period_end && (
                          <p className="text-sm text-muted-foreground">
                            {subscriptionStatus.cancel_at_period_end 
                              ? 'Cancels on: ' 
                              : 'Renews on: '
                            }
                            {new Date(subscriptionStatus.current_period_end).toLocaleDateString()}
                          </p>
                        )}
                      </div>
                      {subscriptionStatus.subscription_plan !== 'free' && !subscriptionStatus.cancel_at_period_end && (
                        <Button 
                          variant="outline" 
                          onClick={handleCancelSubscription}
                          disabled={loading}
                        >
                          Cancel Subscription
                        </Button>
                      )}
                    </div>
                  </CardContent>
                </Card>
              )}

              {/* Subscription Plans */}
              <div className="grid md:grid-cols-2 gap-6">
                {Object.entries(plans).map(([key, plan]) => (
                  <Card key={key} className="relative">
                    <CardHeader>
                      <CardTitle className="flex items-center justify-between">
                        {plan.name}
                        <Badge variant="secondary">
                          ${(plan.amount / 100).toFixed(2)}/{plan.interval}
                        </Badge>
                      </CardTitle>
                      <CardDescription>
                        Everything you need for professional trading
                      </CardDescription>
                    </CardHeader>
                    <CardContent className="space-y-4">
                      <ul className="space-y-2">
                        {plan.features.map((feature, index) => (
                          <li key={index} className="flex items-center space-x-2">
                            <Check className="h-4 w-4 text-green-500" />
                            <span className="text-sm">{feature}</span>
                          </li>
                        ))}
                      </ul>
                      <Button
                        className="w-full"
                        onClick={() => handleSubscriptionUpgrade(key)}
                        disabled={loading || subscriptionStatus?.subscription_plan === key}
                      >
                        {loading ? (
                          <Loader2 className="h-4 w-4 animate-spin mr-2" />
                        ) : (
                          <CreditCard className="h-4 w-4 mr-2" />
                        )}
                        {subscriptionStatus?.subscription_plan === key ? 'Current Plan' : 'Upgrade Now'}
                      </Button>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </div>
          )}

          {activeTab === 'credits' && (
            <div className="space-y-6">
              <div className="text-center">
                <h3 className="text-lg font-semibold mb-2">Current Credits: {user?.credits || 0}</h3>
                <p className="text-muted-foreground">
                  Credits are used for AI reports and premium features
                </p>
              </div>

              <div className="grid md:grid-cols-3 gap-4">
                {Object.entries(creditPackages).map(([key, pkg]) => (
                  <Card key={key} className="text-center">
                    <CardHeader>
                      <CardTitle>{pkg.name}</CardTitle>
                      <CardDescription>
                        <span className="text-2xl font-bold">${(pkg.price / 100).toFixed(2)}</span>
                      </CardDescription>
                    </CardHeader>
                    <CardContent className="space-y-4">
                      <div>
                        <div className="text-lg font-semibold">{pkg.credits} Credits</div>
                        {pkg.bonus_credits > 0 && (
                          <div className="text-sm text-green-600">
                            + {pkg.bonus_credits} Bonus Credits
                          </div>
                        )}
                        <div className="text-xs text-muted-foreground mt-2">
                          Total: {pkg.credits + pkg.bonus_credits} Credits
                        </div>
                      </div>
                      <Button
                        className="w-full"
                        onClick={() => handleCreditPurchase(key)}
                        disabled={loading}
                      >
                        {loading ? (
                          <Loader2 className="h-4 w-4 animate-spin mr-2" />
                        ) : (
                          <CreditCard className="h-4 w-4 mr-2" />
                        )}
                        Buy Now
                      </Button>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
