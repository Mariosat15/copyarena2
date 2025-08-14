import * as React from "react"
import { cva, type VariantProps } from "class-variance-authority"
import { cn } from "../../lib/utils"

const badgeVariants = cva(
  "inline-flex items-center rounded-full border px-3 py-1 text-xs font-bold transition-all duration-300 focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2 shadow-sm hover:shadow-md",
  {
    variants: {
      variant: {
        default:
          "border-transparent bg-gradient-to-r from-primary to-primary/90 text-primary-foreground hover:shadow-lg hover:shadow-primary/25 hover:scale-105",
        secondary:
          "border-transparent bg-gradient-to-r from-secondary to-secondary/90 text-secondary-foreground hover:shadow-lg hover:scale-105",
        destructive:
          "border-transparent bg-gradient-to-r from-destructive to-destructive/90 text-destructive-foreground hover:shadow-lg hover:shadow-destructive/25 hover:scale-105",
        outline: "text-foreground border-border/50 bg-background/50 backdrop-blur-sm hover:bg-accent hover:text-accent-foreground hover:scale-105",
        profit:
          "border-transparent bg-gradient-to-r from-trading-profit to-trading-profit-light text-white shadow-lg shadow-trading-profit/20 hover:shadow-trading-profit/30 hover:scale-105",
        loss:
          "border-transparent bg-gradient-to-r from-trading-loss to-trading-loss-light text-white shadow-lg shadow-trading-loss/20 hover:shadow-trading-loss/30 hover:scale-105",
        online:
          "border-transparent bg-gradient-to-r from-status-online to-status-online/90 text-white shadow-lg shadow-status-online/20 animate-pulse-glow hover:scale-105",
        offline:
          "border-transparent bg-gradient-to-r from-status-offline to-status-offline/90 text-white shadow-lg shadow-status-offline/20 hover:scale-105",
        warning:
          "border-transparent bg-gradient-to-r from-status-warning to-status-warning/90 text-white shadow-lg shadow-status-warning/20 hover:scale-105",
        pending:
          "border-transparent bg-gradient-to-r from-status-pending to-status-pending/90 text-white shadow-lg shadow-status-pending/20 animate-bounce-subtle hover:scale-105",
        glass:
          "border-white/20 bg-white/10 backdrop-blur-md text-white hover:bg-white/20 hover:scale-105",
      },
    },
    defaultVariants: {
      variant: "default",
    },
  }
)

export interface BadgeProps
  extends React.HTMLAttributes<HTMLDivElement>,
    VariantProps<typeof badgeVariants> {}

function Badge({ className, variant, ...props }: BadgeProps) {
  return (
    <div className={cn(badgeVariants({ variant }), className)} {...props} />
  )
}

export { Badge, badgeVariants } 