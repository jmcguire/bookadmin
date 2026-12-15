import { ListFilter, X } from "lucide-react";
import { Link, useSearchParams } from "react-router";
import { Button } from "@/components/ui/button";

export function RelationshipFilterNotice() {
	const [params, setParams] = useSearchParams();
	const catalogId = params.get("catalog_id");
	const catalogType = params.get("catalog_type");
	const importId = params.get("import_id");
	const provenanceId = params.get("provenance_record_id");
	const catalogCategory = {
		author: "authors",
		work: "works",
		edition: "editions",
	}[catalogType ?? ""];
	const contexts = [
		...(catalogId
			? [
					{
						label: `Mapped to catalog ${catalogType || "record"} #${catalogId}`,
						href: catalogCategory
							? `/catalog/${catalogCategory}/${encodeURIComponent(catalogId)}`
							: "/catalog",
						keys: ["catalog_id", "catalog_type"],
					},
				]
			: []),
		...(importId
			? [
					{
						label: `From import #${importId}`,
						href: `/imports/${encodeURIComponent(importId)}`,
						keys: ["import_id"],
					},
				]
			: []),
		...(provenanceId
			? [
					{
						label: `From provenance #${provenanceId}`,
						href: `/provenance/${encodeURIComponent(provenanceId)}`,
						keys: ["provenance_record_id"],
					},
				]
			: []),
	];
	if (!contexts.length) return null;
	return (
		<aside
			aria-label="Active relationship filters"
			className="flex items-start gap-3 rounded-lg bg-spot-blue/5 px-4 py-3 text-sm"
		>
			<ListFilter
				className="mt-0.5 size-4 shrink-0 text-spot-blue"
				aria-hidden="true"
			/>
			<div className="min-w-0 flex-1 space-y-2">
				<p className="text-xs font-medium text-foreground">
					Relationship filter
				</p>
				{contexts.map((context) => (
					<div
						key={context.keys[0]}
						className="flex items-center justify-between gap-4"
					>
						<Link
							to={context.href}
							className="text-link underline-offset-4 hover:underline"
						>
							{context.label}
						</Link>
						<Button
							variant="ghost"
							size="xs"
							aria-label={`Remove filter: ${context.label}`}
							onClick={() => {
								const next = new URLSearchParams(params);
								for (const key of context.keys) next.delete(key);
								next.set("offset", "0");
								setParams(next);
							}}
						>
							<X aria-hidden="true" />
							Remove
						</Button>
					</div>
				))}
			</div>
		</aside>
	);
}
