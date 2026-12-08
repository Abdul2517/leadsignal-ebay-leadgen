import { cn } from "@/lib/utils";

interface ScoreRingProps {
  score: number | null | undefined;
  grade?: string | null;
  size?: number;
}

const GRADE_COLORS: Record<string, string> = {
  A: "#2DD4BF",
  B: "#34D399",
  C: "#F5A524",
  D: "#FB923C",
  F: "#F16A6A",
};

export function ScoreRing({ score, grade, size = 44 }: ScoreRingProps) {
  if (score === null || score === undefined) {
    return (
      <div
        className="flex items-center justify-center rounded-full border border-dashed border-base-border text-[10px] text-base-muted font-mono"
        style={{ width: size, height: size }}
      >
        N/A
      </div>
    );
  }

  const radius = (size - 6) / 2;
  const circumference = 2 * Math.PI * radius;
  const dash = (score / 100) * circumference;
  const color = GRADE_COLORS[grade || "F"] || GRADE_COLORS.F;

  return (
    <div className="relative inline-flex items-center justify-center" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90">
        <circle cx={size / 2} cy={size / 2} r={radius} stroke="#232A38" strokeWidth={4} fill="none" />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke={color}
          strokeWidth={4}
          fill="none"
          strokeDasharray={`${dash} ${circumference}`}
          strokeLinecap="round"
        />
      </svg>
      <span className={cn("absolute font-mono text-xs font-semibold")} style={{ color }}>
        {score}
      </span>
    </div>
  );
}
