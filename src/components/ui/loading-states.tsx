import React from 'react'
import { motion } from 'framer-motion'
import { cn } from '../../lib/utils'
import { LoadingSpinner } from './animated'

// Skeleton loading components
interface SkeletonProps {
  className?: string
  variant?: 'text' | 'rect' | 'circle' | 'card'
}

export const Skeleton: React.FC<SkeletonProps> = ({ 
  className, 
  variant = 'rect' 
}) => {
  const baseClasses = 'loading-skeleton rounded-lg'
  
  const variantClasses = {
    text: 'h-4 w-3/4',
    rect: 'h-24 w-full',
    circle: 'h-12 w-12 rounded-full',
    card: 'h-48 w-full'
  }

  return (
    <div 
      className={cn(
        baseClasses,
        variantClasses[variant],
        className
      )}
    />
  )
}

// Enhanced loading screen
interface LoadingScreenProps {
  message?: string
  progress?: number
  className?: string
}

export const LoadingScreen: React.FC<LoadingScreenProps> = ({ 
  message = 'Loading...', 
  progress,
  className 
}) => {
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className={cn(
        'fixed inset-0 bg-background/80 backdrop-blur-sm flex items-center justify-center z-50',
        className
      )}
    >
      <div className="text-center space-y-6">
        <motion.div
          initial={{ scale: 0.8, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          transition={{ delay: 0.2 }}
          className="relative"
        >
          <div className="w-16 h-16 bg-gradient-to-br from-primary to-primary/80 rounded-2xl flex items-center justify-center shadow-xl shadow-primary/30 mx-auto">
            <LoadingSpinner size="md" className="text-primary-foreground" />
          </div>
          <div className="absolute inset-0 bg-primary/20 rounded-2xl blur-xl -z-10 animate-pulse"></div>
        </motion.div>
        
        <motion.div
          initial={{ y: 20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ delay: 0.4 }}
          className="space-y-2"
        >
          <h3 className="text-xl font-semibold text-foreground">{message}</h3>
          
          {progress !== undefined && (
            <div className="w-64 mx-auto">
              <div className="flex justify-between text-sm text-muted-foreground mb-2">
                <span>Loading</span>
                <span>{Math.round(progress * 100)}%</span>
              </div>
              <div className="h-2 bg-secondary/50 rounded-full overflow-hidden">
                <motion.div
                  className="h-full bg-gradient-to-r from-primary to-primary/80 rounded-full"
                  initial={{ width: 0 }}
                  animate={{ width: `${progress * 100}%` }}
                  transition={{ duration: 0.5, ease: 'easeOut' }}
                />
              </div>
            </div>
          )}
        </motion.div>
      </div>
    </motion.div>
  )
}

// Card loading state
export const CardSkeleton: React.FC<{ className?: string }> = ({ className }) => {
  return (
    <div className={cn('rounded-2xl border bg-card p-6 space-y-4', className)}>
      <div className="flex items-center space-x-3">
        <Skeleton variant="circle" className="h-10 w-10" />
        <div className="space-y-2 flex-1">
          <Skeleton variant="text" className="h-4 w-1/2" />
          <Skeleton variant="text" className="h-3 w-1/3" />
        </div>
      </div>
      <Skeleton variant="rect" className="h-32" />
      <div className="space-y-2">
        <Skeleton variant="text" className="h-3 w-full" />
        <Skeleton variant="text" className="h-3 w-3/4" />
        <Skeleton variant="text" className="h-3 w-1/2" />
      </div>
    </div>
  )
}

// Button loading state
interface LoadingButtonProps {
  loading?: boolean
  children: React.ReactNode
  className?: string
  onClick?: () => void
  disabled?: boolean
}

export const LoadingButton: React.FC<LoadingButtonProps> = ({
  loading = false,
  children,
  className,
  onClick,
  disabled,
  ...props
}) => {
  return (
    <button
      className={cn(
        'relative inline-flex items-center justify-center px-4 py-2 rounded-lg font-medium transition-all duration-200',
        'bg-primary text-primary-foreground hover:bg-primary/90',
        'disabled:opacity-50 disabled:cursor-not-allowed',
        className
      )}
      onClick={onClick}
      disabled={disabled || loading}
      {...props}
    >
      {loading && (
        <motion.div
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
          className="absolute inset-0 flex items-center justify-center"
        >
          <LoadingSpinner size="sm" className="text-current" />
        </motion.div>
      )}
      <span className={cn('flex items-center space-x-2', loading && 'opacity-0')}>
        {children}
      </span>
    </button>
  )
}

// Typing indicator
export const TypingIndicator: React.FC<{ className?: string }> = ({ className }) => {
  return (
    <div className={cn('flex items-center space-x-1', className)}>
      {[0, 1, 2].map((i) => (
        <motion.div
          key={i}
          className="w-2 h-2 bg-muted-foreground rounded-full"
          animate={{ scale: [1, 1.2, 1], opacity: [0.5, 1, 0.5] }}
          transition={{
            duration: 1.4,
            repeat: Infinity,
            delay: i * 0.2
          }}
        />
      ))}
    </div>
  )
}

// Success animation
export const SuccessAnimation: React.FC<{ 
  visible: boolean
  onComplete?: () => void
  className?: string 
}> = ({ visible, onComplete, className }) => {
  if (!visible) return null

  return (
    <motion.div
      initial={{ scale: 0, opacity: 0 }}
      animate={{ scale: 1, opacity: 1 }}
      exit={{ scale: 0, opacity: 0 }}
      onAnimationComplete={onComplete}
      className={cn(
        'fixed inset-0 flex items-center justify-center z-50 bg-background/80 backdrop-blur-sm',
        className
      )}
    >
      <motion.div
        initial={{ scale: 0 }}
        animate={{ scale: [0, 1.2, 1] }}
        transition={{ duration: 0.6, ease: [0.34, 1.56, 0.64, 1] }}
        className="relative"
      >
        <div className="w-24 h-24 bg-gradient-to-br from-trading-profit to-trading-profit-light rounded-full flex items-center justify-center shadow-xl shadow-trading-profit/30">
          <motion.svg
            initial={{ pathLength: 0 }}
            animate={{ pathLength: 1 }}
            transition={{ duration: 0.8, delay: 0.2 }}
            className="w-12 h-12 text-white"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            strokeWidth={2}
          >
            <motion.path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="M5 13l4 4L19 7"
            />
          </motion.svg>
        </div>
        <div className="absolute inset-0 bg-trading-profit/20 rounded-full blur-xl -z-10 animate-pulse"></div>
      </motion.div>
    </motion.div>
  )
}

// Error animation
export const ErrorAnimation: React.FC<{ 
  visible: boolean
  message?: string
  onClose?: () => void
  className?: string 
}> = ({ visible, message = 'Something went wrong', onClose, className }) => {
  if (!visible) return null

  return (
    <motion.div
      initial={{ scale: 0, opacity: 0 }}
      animate={{ scale: 1, opacity: 1 }}
      exit={{ scale: 0, opacity: 0 }}
      className={cn(
        'fixed inset-0 flex items-center justify-center z-50 bg-background/80 backdrop-blur-sm',
        className
      )}
    >
      <motion.div
        initial={{ scale: 0 }}
        animate={{ scale: [0, 1.1, 1] }}
        transition={{ duration: 0.5, ease: [0.34, 1.56, 0.64, 1] }}
        className="bg-card rounded-2xl p-8 max-w-sm mx-4 text-center shadow-xl border border-border/50"
      >
        <div className="w-16 h-16 bg-gradient-to-br from-trading-loss to-trading-loss-light rounded-full flex items-center justify-center shadow-lg shadow-trading-loss/30 mx-auto mb-4">
          <svg className="w-8 h-8 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
          </svg>
        </div>
        <h3 className="text-lg font-semibold text-foreground mb-2">Error</h3>
        <p className="text-muted-foreground mb-6">{message}</p>
        {onClose && (
          <button
            onClick={onClose}
            className="px-6 py-2 bg-primary text-primary-foreground rounded-lg hover:bg-primary/90 transition-colors"
          >
            Try Again
          </button>
        )}
      </motion.div>
    </motion.div>
  )
}
