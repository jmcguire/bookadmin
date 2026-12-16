import { Link } from "react-router";
import { RecordField } from "@/components/record/RecordField";
import type { CatalogContributionResult } from "@/responses";

export function RecordContributors({
	contributors,
	type,
	label,
}: {
	contributors: CatalogContributionResult[];
	type: string;
	label: string;
}) {
	return (
		<RecordField label={label} fullWidth>
			<div className="max-h-48 space-y-1 overflow-y-auto">
				{contributors
					.toSorted((a, b) => a.title.localeCompare(b.title))
					.map((contributor) => (
						<div
							key={`${contributor.id}-${contributor.role}`}
							className="text-sm"
						>
							<Link
								to={`/catalog/${type}/${contributor.id}`}
								className="hover:underline"
							>
								{contributor.title}
							</Link>
							<span className="ml-2 text-xs text-muted-foreground">
								{contributor.role}
							</span>
						</div>
					))}
			</div>
		</RecordField>
	);
}
