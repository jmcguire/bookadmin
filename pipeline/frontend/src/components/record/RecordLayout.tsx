import type { ReactNode } from "react";
import { PageIcon } from "@/components/layout/PageIdentity";
import { usePageAppearance } from "@/components/layout/usePageAppearance";
import { Card, CardContent, CardHeader } from "@/components/ui/card";

type RecordLayoutProps = {
	type: string;
	name: string;
	id?: number;
	subtitle?: ReactNode;
	inputs?: ReactNode;
	outputs?: ReactNode;
	actions?: ReactNode;
	children?: ReactNode;
};

export function RecordLayout({
	type,
	name,
	id,
	subtitle,
	inputs,
	outputs,
	actions,
	children,
}: RecordLayoutProps) {
	const appearance = usePageAppearance();
	return (
		<div className="grid w-[1040px] shrink-0 grid-cols-[760px_248px] items-start gap-8">
			<Card className="min-w-0 gap-0 py-0 shadow-none ring-1 ring-border">
				<CardHeader className="p-7">
					<header className="flex min-w-0 items-start gap-4">
						<PageIcon />
						<div className="min-w-0">
							<p
								className={`mb-2 text-xs font-medium uppercase tracking-widest ${appearance.text}`}
							>
								{type}
							</p>
							<h1 className="break-words text-3xl font-semibold leading-tight tracking-tight text-foreground">
								{name}
							</h1>
							{(id != null || subtitle) && (
								<div className="mt-3 flex flex-wrap items-center gap-3 text-sm text-muted-foreground">
									{id != null && (
										<span className="font-mono text-xs tabular-nums">
											#{id}
										</span>
									)}
									{subtitle && <span>{subtitle}</span>}
								</div>
							)}
						</div>
					</header>
				</CardHeader>
				<CardContent className="gap-8 px-7 pb-7">
					{children}
					{actions && (
						<div className="flex flex-wrap gap-2 pt-1">{actions}</div>
					)}
				</CardContent>
			</Card>
			{(inputs || outputs) && (
				<aside aria-label="Related records" className="min-w-0 space-y-9 pt-7">
					{inputs}
					{outputs}
				</aside>
			)}
		</div>
	);
}
