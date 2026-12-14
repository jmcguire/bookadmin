import { useEffect, useState } from "react";
import { Link } from "react-router";
import {
	type ListingColumn,
	ListingTable,
} from "@/components/listing/ListingTable";
import {
	formattedDate,
	getFinalFilename,
	type ImportResponse,
	type ImportsResponse,
} from "../../responses";

const columns: ListingColumn<ImportResponse>[] = [
	{
		id: "id",
		header: "ID",
		width: "10%",
		align: "right",
		cell: (imp) => (
			<span className="font-mono tabular-nums text-muted-foreground">
				#{imp.id}
			</span>
		),
	},
	{
		id: "provider",
		header: "Provider",
		width: "20%",
		cell: (imp) => imp.provider,
	},
	{
		id: "filename",
		header: "Filename",
		width: "50%",
		cell: (imp) => (
			<Link
				to={`/imports/${imp.id}`}
				className="after:absolute after:inset-0 font-medium"
			>
				{getFinalFilename(imp.filename)}
			</Link>
		),
	},
	{
		id: "date",
		header: "Imported on",
		width: "20%",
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
