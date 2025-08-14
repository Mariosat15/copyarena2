import * as React from "react"
import { Slot } from "@radix-ui/react-slot"
import { cva, type VariantProps } from "class-variance-authority"
import { cn } from "../../lib/utils"

const buttonVariants = cva(
  "relative inline-flex items-center justify-center whitespace-nowrap rounded-xl text-sm font-semibold ring-offset-background transition-all duration-300 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50 active:scale-95 group overflow-hidden",
  {
    variants: {
      variant: {
        default: "bg-gradient-to-r from-primary via-primary to-primary/90 text-primary-foreground shadow-lg shadow-primary/25 hover:shadow-xl hover:shadow-primary/40 hover:scale-105 before:absolute before:inset-0 before:bg-gradient-to-r before:from-transparent before:via-white/10 before:to-transparent before:translate-x-[-200%] hover:before:translate-x-[200%] before:transition-transform before:duration-700",
        destructive:
          "bg-gradient-to-r from-destructive via-destructive to-destructive/90 text-destructive-foreground shadow-lg shadow-destructive/25 hover:shadow-xl hover:shadow-destructive/40 hover:scale-105",
        outline:
          "border-2 border-input bg-background/50 backdrop-blur-sm hover:bg-accent hover:text-accent-foreground hover:border-accent hover:scale-105 hover:shadow-lg",
        secondary:
          "bg-gradient-to-r from-secondary via-secondary to-secondary/90 text-secondary-foreground shadow-lg hover:shadow-xl hover:scale-105",
        ghost: "hover:bg-accent/80 hover:text-accent-foreground hover:scale-105 hover:backdrop-blur-sm",
        link: "text-primary underline-offset-4 hover:underline hover:scale-105",
        profit: "bg-gradient-to-r from-trading-profit via-trading-profit to-trading-profit-light text-white shadow-lg shadow-trading-profit/25 hover:shadow-xl hover:shadow-trading-profit/40 hover:scale-105",
        loss: "bg-gradient-to-r from-trading-loss via-trading-loss to-trading-loss-light text-white shadow-lg shadow-trading-loss/25 hover:shadow-xl hover:shadow-trading-loss/40 hover:scale-105",
        glow: "bg-gradient-to-r from-primary to-primary/90 text-primary-foreground shadow-glow hover:shadow-xl hover:shadow-primary/50 hover:scale-105 animate-glow-pulse",
        glass: "bg-white/5 backdrop-blur-lg border border-white/10 text-foreground hover:bg-white/10 hover:scale-105 shadow-lg"
      },
      size: {
        default: "h-11 px-6 py-2",
        sm: "h-9 rounded-lg px-4 text-xs",
        lg: "h-12 rounded-xl px-8 text-base",
        xl: "h-14 rounded-2xl px-10 text-lg",
        icon: "h-11 w-11",
        "icon-sm": "h-9 w-9",
        "icon-lg": "h-12 w-12",
      },
    },
    defaultVariants: {
      variant: "default",
      size: "default",
    },
  }
)

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {
  asChild?: boolean
}

const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, size, asChild = false, ...props }, ref) => {
    const Comp = asChild ? Slot : "button"
    return (
      <Comp
        className={cn(buttonVariants({ variant, size, className }))}
        ref={ref}
        {...props}
      />
    )
  }
)
Button.displayName = "Button"

export { Button, buttonVariants } 