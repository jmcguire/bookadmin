import { useEffect, useState } from "react";
import { Link } from "react-router";
import {
	type ListingColumn,
	ListingTable,
} from "@/components/listing/ListingTable";
import type { CatalogWorkResponse } from "@/responses";

const columns: ListingColumn<CatalogWorkResponse>[] = [
	{
		id: "id",
		header: "ID",
		width: "10%",
		align: "right",
		cell: (record) => (
			<Link
				to={`/catalog/works/${record.id}`}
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
		header: "First Published",
		width: "20%",
		cell: (record) =>
			record.first_published_date
				? record.first_published_date
				: record.first_published_year
					? record.first_published_year
					: record.first_published_century
						? `${record.first_published_century} century`
						: "unknown",
	},
];

export function CatalogWorks() {
	const [records, setRecords] = useState<CatalogWorkResponse[]>([]);
	const [loading, setLoading] = useState(true);
	const [error, setError] = useState<string>();

	useEffect(() => {
		fetch("/books/api/catalog/works")
			.then((response) => {
				if (!response.ok)
					throw new Error("Failed to load catalog works records");
				return response.json();
			})
			.then((data) => setRecords(data))
			.catch(() =>
				setError("Unable to load catalof works records. Please try again."),
			)
			.finally(() => setLoading(false));
	}, []);

	return (
		<ListingTable
			title="Catalog Work Records"
			records={records}
			columns={columns}
			recordKey={(record) => record.id}
			loading={loading}
			error={error}
		/>
	);
}
