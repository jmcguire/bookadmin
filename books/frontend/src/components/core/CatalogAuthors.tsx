import { useEffect, useState } from "react";
import { Link } from "react-router";
import {
	type ListingColumn,
	ListingTable,
} from "@/components/listing/ListingTable";
import type { CatalogAuthorResponse } from "@/responses";

const columns: ListingColumn<CatalogAuthorResponse>[] = [
	{
		id: "id",
		header: "ID",
		width: "10%",
		align: "right",
		cell: (record) => (
			<Link
				to={`/catalog/authors/${record.id}`}
				className="after:absolute after:inset-0 font-mono tabular-nums text-muted-foreground"
			>
				#{record.id}
			</Link>
		),
	},
	{
		id: "name",
		header: "Name",
		width: "70%",
		cell: (record) => record.sort_name,
	},
	{
		id: "birth",
		header: "Birth",
		width: "20%",
		cell: (record) =>
			record.birthday
				? record.birthday
				: record.birthyear
					? record.birthyear
					: record.century_active
						? `${record.century_active} century`
						: "unknown",
	},
];

export function CatalogAuthors() {
	const [records, setRecords] = useState<CatalogAuthorResponse[]>([]);
	const [loading, setLoading] = useState(true);
	const [error, setError] = useState<string>();

	useEffect(() => {
		fetch("/books/api/catalog/authors")
			.then((response) => {
				if (!response.ok)
					throw new Error("Failed to load catalog author records");
				return response.json();
			})
			.then((data) => setRecords(data))
			.catch(() =>
				setError("Unable to load catalof author records. Please try again."),
			)
			.finally(() => setLoading(false));
	}, []);

	return (
		<ListingTable
			title="Catalog Author Records"
			records={records}
			columns={columns}
			recordKey={(record) => record.id}
			loading={loading}
			error={error}
		/>
	);
}
