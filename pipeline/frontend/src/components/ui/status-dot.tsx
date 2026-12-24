import type { ReactNode } from "react";

const tones = {
	success: "bg-spot-green",
	neutral: "bg-muted-foreground/60",
	warning: "bg-spot-amber",
	error: "bg-destructive",
	running: "bg-spot-blue",
};
export function StatusDot({
	children,
	tone = "neutral",
}: {
	children: ReactNode;
	tone?: keyof typeof tones;
}) {
	return (
		<span className="inline-flex items-center gap-2 text-xs text-body">
			<span
				aria-hidden="true"
				className={`size-1.5 shrink-0 rounded-full ${tones[tone]}`}
			/>
			{children}
		</span>
	);
}
