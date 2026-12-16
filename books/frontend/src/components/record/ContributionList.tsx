import { BookCopy, BookOpen } from "lucide-react";
import { Link } from "react-router";
import type {
	CatalogContributionResult,
	CatalogEditionResponse,
} from "@/responses";

export function ContributionList({
	records,
	type,
}: {
	records: CatalogContributionResult[] | CatalogEditionResponse[];
	type: "works" | "editions";
}) {
	const Icon = type === "works" ? BookOpen : BookCopy;
	return records.length ? (
		<ul className="divide-y">
			{records.map((record) => (
				<li
					key={`${record.id}`}
					className="flex items-center gap-4 py-4 first:pt-0 last:pb-0"
				>
					<span
						className={`flex h-10 w-8 shrink-0 items-center justify-center rounded-md ${type === "works" ? "bg-spot-amber/10 text-spot-amber" : "bg-spot-teal/10 text-spot-teal"}`}
					>
						<Icon aria-hidden="true" className="size-4" />
					</span>
					<div className="min-w-0">
						<Link
							to={`/catalog/${type}/${record.id}`}
							className="break-words text-sm font-medium text-foreground underline-offset-4 hover:underline"
						>
							{record.title}{" "}
							{record.year_published && (
								<span className="ml-1 text-xs text-muted-foreground">
									({record.year_published})
								</span>
							)}
						</Link>

						<p className="mt-1 text-xs text-muted-foreground">
							{record.role}
							<span className="ml-2 font-mono">#{record.id}</span>
						</p>
					</div>
				</li>
			))}
		</ul>
	) : (
		<p className="py-5 text-sm text-muted-foreground">No {type} recorded.</p>
	);
}
