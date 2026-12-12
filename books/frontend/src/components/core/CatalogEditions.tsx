import { useEffect, useState } from "react";
import { Link } from "react-router";
import {
	type ListingColumn,
	ListingTable,
} from "@/components/listing/ListingTable";
import type { CatalogEditionResponse } from "@/responses";

const columns: ListingColumn<CatalogEditionResponse>[] = [
	{
		id: "id",
		header: "ID",
		width: "10%",
		align: "right",
		cell: (record) => (
			<Link
				to={`/catalog/editions/${record.id}`}
				className="after:absolute after:inset-0 font-mono tabular-nums text-muted-foreground"
			>
				#{record.id}
			</Link>
		),
	},
	{
		id: "title",
		header: "Title",
		width: "70%",
		cell: (record) => record.title,
	},
	{
		id: "year",
		header: "Year Published",
		width: "20%",
		cell: (record) => record.year_published,
	},
];

export function CatalogEditions() {
	const [records, setRecords] = useState<CatalogEditionResponse[]>([]);
	const [loading, setLoading] = useState(true);
	const [error, setError] = useState<string>();

	useEffect(() => {
		fetch("/books/api/catalog/editions")
			.then((response) => {
				if (!response.ok)
					throw new Error("Failed to load catalog edition records");
				return response.json();
			})
			.then((data) => setRecords(data))
			.catch(() =>
				setError("Unable to load catalof edition records. Please try again."),
			)
			.finally(() => setLoading(false));
	}, []);

	return (
		<ListingTable
			title="Catalog Edition Records"
			records={records}
			columns={columns}
			recordKey={(record) => record.id}
			loading={loading}
			error={error}
		/>
	);
}
