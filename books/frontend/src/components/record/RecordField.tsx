import type { ReactNode } from "react";

export function RecordField({
	label,
	children,
	fullWidth = false,
}: {
	label: string;
	children: ReactNode;
	fullWidth?: boolean;
}) {
	return (
		<div
			className={`min-w-0 space-y-1.5 text-sm ${fullWidth ? "col-span-2" : ""}`}
		>
			<dt className="text-xs text-muted-foreground">{label}</dt>
			<dd className="min-w-0 break-words leading-relaxed text-body [&_a]:text-link [&_a]:underline-offset-4 [&_a:hover]:underline [&_pre]:max-w-full [&_pre]:overflow-x-auto">
				{children ?? <span className="text-muted-foreground">—</span>}
			</dd>
		</div>
	);
}
