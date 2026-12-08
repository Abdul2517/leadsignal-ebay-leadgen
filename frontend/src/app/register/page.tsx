"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { Radar } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { toast } from "sonner";
import { z } from "zod";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { extractErrorMessage } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

const schema = z.object({
  full_name: z.string().min(1, "Name is required"),
  email: z.string().email("Enter a valid email address"),
  password: z.string().min(8, "Password must be at least 8 characters"),
});
type FormValues = z.infer<typeof schema>;

export default function RegisterPage() {
  const { register: registerUser } = useAuth();
  const [isSubmitting, setIsSubmitting] = useState(false);
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<FormValues>({ resolver: zodResolver(schema) });

  const onSubmit = async (values: FormValues) => {
    setIsSubmitting(true);
    try {
      await registerUser(values.email, values.password, values.full_name);
    } catch (error) {
      toast.error(extractErrorMessage(error, "Could not create your account."));
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center px-4">
      <div className="w-full max-w-sm">
        <div className="flex items-center gap-2 justify-center mb-8">
          <Radar className="h-6 w-6 text-accent-teal" />
          <span className="text-lg font-semibold tracking-tight">LeadSignal</span>
        </div>
        <div className="rounded-xl border border-base-border bg-base-surface p-6 shadow-soft">
          <h1 className="text-base font-semibold mb-1">Create your workspace</h1>
          <p className="text-sm text-base-muted mb-6">Start finding public eBay business sellers.</p>
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <div className="space-y-1.5">
              <Label htmlFor="full_name">Full name</Label>
              <Input id="full_name" placeholder="Jordan Rivera" {...register("full_name")} />
              {errors.full_name && <p className="text-xs text-accent-rose">{errors.full_name.message}</p>}
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="email">Email</Label>
              <Input id="email" type="email" placeholder="you@company.com" {...register("email")} />
              {errors.email && <p className="text-xs text-accent-rose">{errors.email.message}</p>}
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="password">Password</Label>
              <Input id="password" type="password" placeholder="At least 8 characters" {...register("password")} />
              {errors.password && <p className="text-xs text-accent-rose">{errors.password.message}</p>}
            </div>
            <Button type="submit" className="w-full" disabled={isSubmitting}>
              {isSubmitting ? "Creating account…" : "Create account"}
            </Button>
          </form>
        </div>
        <p className="text-center text-sm text-base-muted mt-4">
          Already have an account?{" "}
          <Link href="/login" className="text-accent-teal hover:underline">
            Log in
          </Link>
        </p>
      </div>
    </div>
  );
}
