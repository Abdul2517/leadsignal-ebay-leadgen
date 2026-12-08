"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { formatDateTime } from "@/lib/utils";
import { ExternalLink, Mail, Phone, Linkedin, Globe, RefreshCw } from "lucide-react";
import { useParams } from "next/navigation";
import { useForm } from "react-hook-form";
import { toast } from "sonner";
import { z } from "zod";

import { AppShell } from "@/components/layout/app-shell";
import { ScoreRing } from "@/components/leads/score-ring";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { extractErrorMessage } from "@/lib/api";
import { gradeColor } from "@/lib/utils";
import {
  useGenerateEmail,
  useLead,
  useLeadEmails,
  useLeadScores,
  useRescoreLead,
} from "@/hooks/use-leads";

const emailSchema = z.object({
  sender_name: z.string().min(1, "Required"),
  sender_company: z.string().min(1, "Required"),
  value_proposition: z.string().min(1, "Describe what you're offering"),
  tone: z.enum(["professional", "friendly", "direct", "consultative"]),
});
type EmailFormValues = z.infer<typeof emailSchema>;

export default function LeadDetailPage() {
  const params = useParams<{ id: string }>();
  const leadId = params.id;

  const { data: lead, isLoading } = useLead(leadId);
  const { data: scores } = useLeadScores(leadId);
  const { data: emails } = useLeadEmails(leadId);
  const rescore = useRescoreLead(leadId);
  const generateEmail = useGenerateEmail(leadId);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<EmailFormValues>({
    resolver: zodResolver(emailSchema),
    defaultValues: { tone: "professional" },
  });

  const onGenerateEmail = async (values: EmailFormValues) => {
    try {
      await generateEmail.mutateAsync(values);
      toast.success("Email draft generated.");
    } catch (error) {
      toast.error(extractErrorMessage(error, "Could not generate the email."));
    }
  };

  const onRescore = async () => {
    try {
      await rescore.mutateAsync();
      toast.success("Lead re-scored.");
    } catch (error) {
      toast.error(extractErrorMessage(error, "Could not score this lead."));
    }
  };

  if (isLoading || !lead) {
    return (
      <AppShell title="Lead">
        <Skeleton className="h-40 w-full" />
      </AppShell>
    );
  }

  const latestScore = scores?.[0];

  return (
    <AppShell title={lead.store_name || lead.ebay_username}>
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between">
              <div>
                <CardTitle>{lead.store_name || lead.ebay_username}</CardTitle>
                <p className="text-xs text-base-muted font-mono mt-1">@{lead.ebay_username}</p>
              </div>
              {lead.ebay_store_url && (
                <a
                  href={lead.ebay_store_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-sm text-accent-teal hover:underline inline-flex items-center gap-1"
                >
                  View on eBay <ExternalLink className="h-3.5 w-3.5" />
                </a>
              )}
            </CardHeader>
            <CardContent className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-sm">
              <div>
                <p className="text-xs text-base-muted uppercase mb-1">Category</p>
                <p>{lead.category || "—"}</p>
              </div>
              <div>
                <p className="text-xs text-base-muted uppercase mb-1">Feedback score</p>
                <p className="font-mono">{lead.feedback_score ?? "—"}</p>
              </div>
              <div>
                <p className="text-xs text-base-muted uppercase mb-1">Positive %</p>
                <p className="font-mono">{lead.positive_feedback_percent ?? "—"}</p>
              </div>
              <div>
                <p className="text-xs text-base-muted uppercase mb-1">Location</p>
                <p>{lead.location || "—"}</p>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Public contact data</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3 text-sm">
              <ContactRow icon={Globe} label="Website" value={lead.website_url} isLink />
              <ContactRow icon={Mail} label="Email" value={lead.public_email} />
              <ContactRow icon={Phone} label="Phone" value={lead.public_phone} />
              <ContactRow icon={Linkedin} label="LinkedIn" value={lead.linkedin_url} isLink />
              <p className="text-xs text-base-muted pt-2 border-t border-base-border">
                Only publicly available data is shown. Missing fields mean nothing public was found — never
                guessed or fabricated.
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Cold email drafts</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <form onSubmit={handleSubmit(onGenerateEmail)} className="grid sm:grid-cols-2 gap-3">
                <div className="space-y-1.5">
                  <Label htmlFor="sender_name">Your name</Label>
                  <Input id="sender_name" {...register("sender_name")} />
                  {errors.sender_name && <p className="text-xs text-accent-rose">{errors.sender_name.message}</p>}
                </div>
                <div className="space-y-1.5">
                  <Label htmlFor="sender_company">Your company</Label>
                  <Input id="sender_company" {...register("sender_company")} />
                </div>
                <div className="space-y-1.5 sm:col-span-2">
                  <Label htmlFor="value_proposition">What are you offering?</Label>
                  <Input
                    id="value_proposition"
                    placeholder="e.g. 3PL fulfillment that cuts shipping costs 20%"
                    {...register("value_proposition")}
                  />
                </div>
                <div className="space-y-1.5">
                  <Label htmlFor="tone">Tone</Label>
                  <select
                    id="tone"
                    className="h-10 w-full rounded-lg border border-base-border bg-base-bg px-3 text-sm"
                    {...register("tone")}
                  >
                    <option value="professional">Professional</option>
                    <option value="friendly">Friendly</option>
                    <option value="direct">Direct</option>
                    <option value="consultative">Consultative</option>
                  </select>
                </div>
                <div className="flex items-end">
                  <Button type="submit" disabled={generateEmail.isPending} className="w-full">
                    {generateEmail.isPending ? "Generating…" : "Generate draft"}
                  </Button>
                </div>
              </form>

              <div className="space-y-3 pt-2">
                {emails && emails.length > 0 ? (
                  emails.map((email) => (
                    <div key={email.id} className="rounded-lg border border-base-border p-4">
                      <div className="flex items-center justify-between mb-2">
                        <p className="font-medium text-sm">{email.subject}</p>
                        <Badge>{email.tone}</Badge>
                      </div>
                      <p className="text-sm text-base-muted whitespace-pre-wrap">{email.body}</p>
                      <p className="text-xs text-base-muted mt-2">{formatDateTime(email.created_at)}</p>
                    </div>
                  ))
                ) : (
                  <p className="text-sm text-base-muted">No drafts yet — generate one above.</p>
                )}
              </div>
            </CardContent>
          </Card>
        </div>

        <div className="space-y-6">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between">
              <CardTitle>AI lead score</CardTitle>
              <Button size="sm" variant="secondary" onClick={onRescore} disabled={rescore.isPending}>
                <RefreshCw className={`h-3.5 w-3.5 ${rescore.isPending ? "animate-spin" : ""}`} />
                Re-score
              </Button>
            </CardHeader>
            <CardContent>
              {latestScore ? (
                <div className="flex items-center gap-4">
                  <ScoreRing score={latestScore.score} grade={latestScore.grade} size={64} />
                  <div>
                    <Badge className={gradeColor(latestScore.grade)}>Grade {latestScore.grade}</Badge>
                    <p className="text-sm text-base-muted mt-2">{latestScore.reasoning}</p>
                  </div>
                </div>
              ) : (
                <p className="text-sm text-base-muted">Not scored yet.</p>
              )}
            </CardContent>
          </Card>

          {scores && scores.length > 1 && (
            <Card>
              <CardHeader>
                <CardTitle>Score history</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                {scores.slice(1).map((s) => (
                  <div key={s.id} className="flex items-center justify-between text-sm">
                    <span className="text-base-muted">{formatDateTime(s.created_at)}</span>
                    <span className="font-mono">{s.score}</span>
                  </div>
                ))}
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </AppShell>
  );
}

function ContactRow({
  icon: Icon,
  label,
  value,
  isLink,
}: {
  icon: React.ComponentType<{ className?: string }>;
  label: string;
  value: string | null;
  isLink?: boolean;
}) {
  return (
    <div className="flex items-center gap-3">
      <Icon className="h-4 w-4 text-base-muted shrink-0" />
      <span className="text-xs text-base-muted w-16">{label}</span>
      {value ? (
        isLink ? (
          <a href={value} target="_blank" rel="noopener noreferrer" className="text-accent-teal hover:underline truncate">
            {value}
          </a>
        ) : (
          <span className="font-mono">{value}</span>
        )
      ) : (
        <span className="text-base-muted italic">Not publicly available</span>
      )}
    </div>
  );
}
