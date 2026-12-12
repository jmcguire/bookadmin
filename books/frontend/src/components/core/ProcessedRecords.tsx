import { useEffect, useState } from "react";
import { Link } from "react-router";
import {
	type ListingColumn,
	ListingTable,
} from "@/components/listing/ListingTable";
import type { ProcessedRecordResponse } from "@/responses";

const columns: ListingColumn<ProcessedRecordResponse>[] = [
	{
		id: "id",
		header: "ID",
		width: "10%",
		align: "right",
		cell: (record) => (
			<Link
				to={`/processed/${record.type}/${record.id}`}
				className="after:absolute after:inset-0 font-mono tabular-nums text-muted-foreground"
			>
				#{record.id}
			</Link>
		),
	},
	{
		id: "type",
		header: "Type",
		width: "20%",
		cell: (record) => record.type,
	},
	{
		id: "record_title",
		header: "Title",
		width: "50%",
		cell: (record) => record.record_title,
	},
	{
		id: "status",
		header: "Status",
		width: "20%",
		align: "right",
		cell: (record) => (
			<span
				className={record.identity ? "text-primary" : "text-muted-foreground"}
			>
				{record.identity ? "Identified" : "Not identified"}
			</span>
		),
	},
];

export function ProcessedRecords() {
	const [records, setRecords] = useState<ProcessedRecordResponse[]>([]);
	const [loading, setLoading] = useState(true);
	const [error, setError] = useState<string>();

	useEffect(() => {
		fetch("/books/api/processed")
			.then((response) => {
				if (!response.ok) throw new Error("Failed to load processed records");
				return response.json();
			})
			.then((data) => setRecords(data))
			.catch(() =>
				setError("Unable to load processed records. Please try again."),
			)
			.finally(() => setLoading(false));
	}, []);

	return (
		<ListingTable
			title="Processed Records"
			records={records}
			columns={columns}
			recordKey={(record) => record.id}
			loading={loading}
			error={error}
		/>
	);
}
