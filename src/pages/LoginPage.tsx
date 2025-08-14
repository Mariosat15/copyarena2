// @ts-ignore
import React, { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { useAuthStore } from '../stores/authStore'
import { Button } from '../components/ui/button'
import { Input } from '../components/ui/input'
import { useToast } from '../hooks/use-toast'
import { Eye, EyeOff, LogIn, Mail, Lock, Sparkles, TrendingUp, Shield } from 'lucide-react'

export function LoginPage() {
  const navigate = useNavigate()
  const { login } = useAuthStore()
  const { toast } = useToast()
  
  const [formData, setFormData] = useState({
    email: '',
    password: ''
  })
  const [loading, setLoading] = useState(false)
  const [showPassword, setShowPassword] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!formData.email || !formData.password) {
      toast({
        title: "Validation Error",
        description: "Please fill in all fields",
        variant: "destructive"
      })
      return
    }

    if (!formData.email.includes('@')) {
      toast({
        title: "Validation Error", 
        description: "Please enter a valid email address",
        variant: "destructive"
      })
      return
    }

    setLoading(true)
    
    try {
      await login(formData.email, formData.password)
      
      toast({
        title: "Welcome back!",
        description: "You have been logged in successfully",
      })
      
      navigate('/dashboard')
    } catch (error: any) {
      toast({
        title: "Login Failed",
        description: error.message || "Invalid email or password",
        variant: "destructive"
      })
    } finally {
      setLoading(false)
    }
  }

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    })
  }

  return (
    <div className="min-h-screen relative overflow-hidden flex items-center justify-center px-4 pb-24">
      {/* Dark Theme Gradient Background */}
      <div className="absolute inset-0 bg-gradient-to-br from-[hsl(222.2,84%,4.9%)] via-[hsl(217.2,32.6%,8%)] to-[hsl(222.2,84%,4.9%)]">
        <div className="absolute inset-0 bg-gradient-to-tr from-[hsl(142.1,76.2%,36.3%)]/20 via-transparent to-[hsl(217.2,32.6%,17.5%)]/30"></div>
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_50%_50%,hsl(142.1,76.2%,36.3%,0.15),transparent)]"></div>
      </div>

      {/* Animated Background Elements */}
      <div className="absolute inset-0 overflow-hidden">
        {/* Large flowing shape */}
        <div className="absolute top-0 right-0 w-[800px] h-[800px] opacity-30">
          <div className="w-full h-full bg-gradient-to-br from-[hsl(142.1,76.2%,36.3%)]/25 via-[hsl(217.2,32.6%,17.5%)]/20 to-transparent rounded-full blur-3xl animate-float"></div>
        </div>
        
        {/* Smaller floating elements */}
        <div className="absolute top-1/4 left-1/6 w-32 h-32 bg-[hsl(142.1,76.2%,36.3%)]/15 rounded-full blur-2xl animate-float" style={{animationDelay: '1s'}}></div>
        <div className="absolute bottom-1/3 left-1/4 w-20 h-20 bg-[hsl(217.2,32.6%,17.5%)]/25 rounded-full blur-xl animate-float" style={{animationDelay: '2.5s'}}></div>
        <div className="absolute top-1/2 right-1/5 w-16 h-16 bg-[hsl(142.1,76.2%,36.3%)]/20 rounded-full blur-lg animate-float" style={{animationDelay: '0.5s'}}></div>
        
        {/* Flowing abstract shape like in the image */}
        <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 w-[600px] h-[400px] opacity-40">
          <div className="w-full h-full bg-gradient-to-r from-[hsl(142.1,76.2%,36.3%)]/20 via-[hsl(217.2,32.6%,17.5%)]/30 to-[hsl(142.1,76.2%,36.3%)]/20 rounded-[50%] blur-3xl animate-pulse" style={{
            clipPath: 'ellipse(80% 60% at 50% 40%)',
            transform: 'rotate(-15deg) scale(1.2)'
          }}></div>
        </div>
      </div>

      {/* Content Container */}
      <div className="relative z-10 w-full max-w-6xl mx-auto grid lg:grid-cols-2 gap-8 items-center">
        
        {/* Left Side - Welcome Content */}
        <div className="hidden lg:block text-foreground space-y-8 pl-8">
          <div className="space-y-6">
            <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-card/50 backdrop-blur-sm border border-border">
              <Sparkles className="w-4 h-4 text-primary" />
              <span className="text-sm font-medium text-muted-foreground">Professional Trading Platform</span>
            </div>
            
            <h1 className="text-6xl font-bold leading-tight text-foreground">
              Welcome.
            </h1>
            
            <p className="text-xl text-muted-foreground leading-relaxed max-w-md">
              Join thousands of traders using AI-powered copy trading to maximize their profits.
            </p>
            
            <div className="space-y-4 pt-4">
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 rounded-full bg-gradient-to-r from-primary to-primary/80 flex items-center justify-center">
                  <TrendingUp className="w-4 h-4 text-primary-foreground" />
                </div>
                <span className="text-muted-foreground">AI-Powered Trading Insights</span>
              </div>
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 rounded-full bg-gradient-to-r from-primary/80 to-secondary flex items-center justify-center">
                  <Shield className="w-4 h-4 text-primary-foreground" />
                </div>
                <span className="text-muted-foreground">Copy Top 1% Elite Traders</span>
              </div>
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 rounded-full bg-gradient-to-r from-secondary to-primary flex items-center justify-center">
                  <Sparkles className="w-4 h-4 text-primary-foreground" />
                </div>
                <span className="text-muted-foreground">Average 3x Higher Returns</span>
              </div>
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 rounded-full bg-gradient-to-r from-primary to-secondary/80 flex items-center justify-center">
                  <TrendingUp className="w-4 h-4 text-primary-foreground" />
                </div>
                <span className="text-muted-foreground">Start with $100 Minimum</span>
              </div>
            </div>
          </div>
          
          <div className="text-sm text-muted-foreground">
            Not a member? <Link to="/register" className="text-primary font-semibold hover:text-primary/80 transition-colors">Sign up here</Link>
          </div>
        </div>

        {/* Right Side - Login Form */}
        <div className="flex items-center justify-center lg:justify-end pr-8">
          <div className="w-full max-w-md bg-card/80 backdrop-blur-xl rounded-3xl shadow-2xl border border-border p-8 relative">
            {/* Subtle inner glow */}
            <div className="absolute inset-0 rounded-3xl bg-gradient-to-r from-primary/5 via-card/50 to-primary/5 blur-xl -z-10"></div>
            
            {/* Form Header */}
            <div className="text-center mb-8">
              <div className="w-16 h-16 bg-gradient-to-r from-primary to-primary/80 rounded-2xl mx-auto mb-4 flex items-center justify-center shadow-lg">
                <LogIn className="w-8 h-8 text-primary-foreground" />
              </div>
              <h2 className="text-2xl font-bold text-foreground mb-2">Sign In</h2>
              <p className="text-muted-foreground">Welcome back to CopyArena</p>
            </div>
            
            {/* Login Form */}
            <form onSubmit={handleSubmit} className="space-y-6">
              {/* Email Field */}
              <div className="space-y-2">
                <label htmlFor="email" className="text-sm font-semibold text-foreground">
                  Email Address
                </label>
                <div className="relative group">
                  <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
                    <Mail className="h-5 w-5 text-muted-foreground group-focus-within:text-primary transition-colors" />
                  </div>
                  <Input
                    id="email"
                    name="email"
                    type="email"
                    placeholder="Enter your email"
                    value={formData.email}
                    onChange={handleChange}
                    className="pl-12 h-12 bg-input border-border rounded-xl focus:border-primary focus:ring-2 focus:ring-primary/20 transition-all duration-200 text-foreground"
                    required
                    disabled={loading}
                  />
                </div>
              </div>

              {/* Password Field */}
              <div className="space-y-2">
                <label htmlFor="password" className="text-sm font-semibold text-foreground">
                  Password
                </label>
                <div className="relative group">
                  <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
                    <Lock className="h-5 w-5 text-muted-foreground group-focus-within:text-primary transition-colors" />
                  </div>
                  <Input
                    id="password"
                    name="password"
                    type={showPassword ? "text" : "password"}
                    placeholder="Enter your password"
                    value={formData.password}
                    onChange={handleChange}
                    className="pl-12 pr-12 h-12 bg-input border-border rounded-xl focus:border-primary focus:ring-2 focus:ring-primary/20 transition-all duration-200 text-foreground"
                    required
                    disabled={loading}
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword(!showPassword)}
                    className="absolute inset-y-0 right-0 pr-4 flex items-center text-muted-foreground hover:text-primary transition-colors"
                    disabled={loading}
                  >
                    {showPassword ? (
                      <EyeOff className="h-5 w-5" />
                    ) : (
                      <Eye className="h-5 w-5" />
                    )}
                  </button>
                </div>
              </div>

              {/* Submit Button */}
              <Button 
                type="submit" 
                size="lg"
                className="w-full h-12 bg-gradient-to-r from-primary to-primary/80 hover:from-primary/90 hover:to-primary/70 text-primary-foreground font-semibold rounded-xl shadow-lg hover:shadow-xl transform hover:scale-[1.02] transition-all duration-200 relative overflow-hidden group" 
                disabled={loading}
              >
                <span className="relative z-10 flex items-center justify-center gap-2">
                  {loading ? (
                    <>
                      <div className="w-5 h-5 border-2 border-current border-t-transparent rounded-full animate-spin"></div>
                      Signing in...
                    </>
                  ) : (
                    <>
                      <LogIn className="h-5 w-5 group-hover:rotate-12 transition-transform duration-300" />
                      Sign In
                    </>
                  )}
                </span>
                <div className="absolute inset-0 bg-gradient-to-r from-primary/90 to-primary/70 opacity-0 group-hover:opacity-100 transition-opacity duration-200"></div>
              </Button>
            </form>

            {/* Mobile Login Link */}
            <div className="mt-6 text-center lg:hidden">
              <p className="text-sm text-muted-foreground">
                Don't have an account?{' '}
                <Link 
                  to="/register" 
                  className="font-semibold text-primary hover:text-primary/80 transition-colors"
                >
                  Sign up here
                </Link>
              </p>
            </div>

            {/* Welcome Message */}
            <div className="mt-6 p-4 bg-gradient-to-r from-muted/20 to-muted/10 rounded-xl border border-border relative overflow-hidden">
              <div className="absolute inset-0 bg-gradient-to-r from-primary/5 to-primary/5"></div>
              <p className="text-sm text-muted-foreground text-center relative z-10">
                <span className="text-lg">🚀</span> <strong className="text-foreground">New to CopyArena?</strong> Create an account to start copy trading with AI-powered insights!
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Bottom Legal Disclaimer */}
      <div className="absolute bottom-0 left-0 right-0 p-4 bg-background/80 backdrop-blur-sm border-t border-border/30">
        <div className="max-w-6xl mx-auto">
          <p className="text-xs text-muted-foreground/70 text-center leading-relaxed">
            CopyArena is a trading platform that facilitates copy trading services. Trading forex, cryptocurrencies and CFDs involves significant risk of loss and may not be suitable for all investors. 
            Past performance is not indicative of future results. Please consider your investment objectives, level of experience, and risk appetite before trading. 
            By using our platform, you acknowledge that you have read and understood our Terms of Service and Risk Disclosure Statement.
          </p>
        </div>
      </div>
    </div>
  )
}