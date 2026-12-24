import { GitBranch, Layers } from "lucide-react";
import { Link } from "react-router";

export type RelatedRecord = {
	id: number | null;
	name: string;
	type: string;
	href: string;
};

export function RelatedRecords({
	title,
	records,
	viewAllHref,
	totalCount = records.length,
}: {
	title: string;
	records: RelatedRecord[];
	viewAllHref?: string;
	totalCount?: number;
}) {
	const source = title.toLowerCase().includes("source");
	const Icon = source ? GitBranch : Layers;
	return (
		<section className="space-y-4">
			<header className="flex items-center justify-between gap-3">
				<h2 className="flex items-center gap-2 text-sm font-medium text-foreground">
					<Icon
						aria-hidden="true"
						className={`size-4 ${source ? "text-spot-violet" : "text-spot-teal"}`}
					/>
					{title}
				</h2>
				<span className="text-xs tabular-nums text-muted-foreground">
					{totalCount.toLocaleString()}
				</span>
			</header>
			{records.length === 0 ? (
				<p className="text-xs text-muted-foreground">No related records.</p>
			) : (
				<ul className="space-y-4">
					{records.slice(0, 5).map((record) => (
						<li key={record.href} className="space-y-1">
							<Link
								to={record.href}
								className="block break-words text-sm font-medium leading-relaxed text-link underline-offset-4 hover:underline focus-visible:rounded-sm focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring"
							>
								{record.name}
							</Link>
							<p className="text-xs text-muted-foreground">
								{record.type}
								{record.id != null && (
									<span className="ml-2 font-mono tabular-nums">
										#{record.id}
									</span>
								)}
							</p>
						</li>
					))}
				</ul>
			)}
			{totalCount > 5 &&
				(viewAllHref ? (
					<Link
						to={viewAllHref}
						className="inline-block text-sm font-medium text-link underline-offset-4 hover:underline"
					>
						View all {totalCount.toLocaleString()} →
					</Link>
				) : (
					<p className="text-xs text-muted-foreground">
						Showing {Math.min(5, records.length)} of{" "}
						{totalCount.toLocaleString()}
					</p>
				))}
		</section>
	);
}
