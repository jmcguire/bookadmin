import { useEffect, useState } from "react";
import { Link } from "react-router";
import {
	type ListingColumn,
	ListingTable,
} from "@/components/listing/ListingTable";
import {
	finalFilename,
	formattedDate,
	type ImportResponse,
	type ImportsResponse,
} from "../../responses";

const columns: ListingColumn<ImportResponse>[] = [
	{
		id: "filename",
		header: "Filename",
		width: "46%",
		cell: (imp) => (
			<Link
				to={`/imports/${imp.id}`}
				className="after:absolute after:inset-0 font-medium"
			>
				{finalFilename(imp)}
			</Link>
		),
	},
	{
		id: "provider",
		header: "Provider",
		width: "21%",
		cell: (imp) => imp.provider,
	},
	{
		id: "id",
		header: "ID",
		width: "12%",
		align: "right",
		cell: (imp) => (
			<span className="font-mono tabular-nums text-muted-foreground">
				#{imp.id}
			</span>
		),
	},
	{
		id: "date",
		header: "Imported on",
		width: "21%",
		align: "right",
		cell: (imp) => <span className="tabular-nums">{formattedDate(imp)}</span>,
	},
];

export function Imports() {
	const [imports, setImports] = useState<ImportsResponse>({ imports: [] });
	const [loading, setLoading] = useState(true);
	const [error, setError] = useState<string>();

	useEffect(() => {
		fetch("/books/api/imports")
			.then((response) => {
				if (!response.ok) throw new Error("Failed to load imports");
				return response.json();
			})
			.then((data) => setImports(data))
			.catch(() => setError("Unable to load imports. Please try again."))
			.finally(() => setLoading(false));
	}, []);

	return (
		<ListingTable
			title="Imports"
			records={imports.imports}
			columns={columns}
			recordKey={(imp) => imp.id}
			loading={loading}
			error={error}
		/>
	);
}
