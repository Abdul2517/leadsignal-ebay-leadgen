import { forwardRef } from "react";

import { cn } from "@/lib/utils";

export const Input = forwardRef<HTMLInputElement, React.InputHTMLAttributes<HTMLInputElement>>(
  ({ className, ...props }, ref) => (
    <input
      ref={ref}
      className={cn(
        "flex h-10 w-full rounded-lg border border-base-border bg-base-bg px-3 text-sm text-base-text placeholder:text-base-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent-teal/50",
        className
      )}
      {...props}
    />
  )
);
Input.displayName = "Input";
