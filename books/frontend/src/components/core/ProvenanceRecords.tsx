import { useEffect, useState } from "react";
import { Link } from "react-router";
import {
	type ListingColumn,
	ListingTable,
} from "@/components/listing/ListingTable";
import type { ProvenanceRecordResponse } from "@/responses";

const columns: ListingColumn<ProvenanceRecordResponse>[] = [
	{
		id: "id",
		header: "ID",
		width: "10%",
		align: "right",
		cell: (record) => (
			<Link
				to={`/provenance/${record.id}`}
				className="after:absolute after:inset-0 font-mono tabular-nums text-muted-foreground"
			>
				#{record.id}
			</Link>
		),
	},
	{
		id: "record_type",
		header: "Record Type",
		width: "20%",
		cell: (record) => record.record_type,
	},
	{
		id: "external_id",
		header: "External ID",
		width: "40%",
		cell: (record) => record.external_id,
	},
	{
		id: "Import ID",
		header: "import_id",
		width: "10%",
		align: "right",
		cell: (record) => (
			<span className="font-mono tabular-nums text-muted-foreground">
				#{record.import_id}
			</span>
		),
	},
	{
		id: "status",
		header: "Status",
		width: "20%",
		align: "right",
		cell: (record) => (
			<span
				className={
					record.is_processed ? "text-primary" : "text-muted-foreground"
				}
			>
				{record.is_processed ? "Processed" : "Not processed"}
			</span>
		),
	},
];

export function ProvenanceRecords() {
	const [records, setRecords] = useState<ProvenanceRecordResponse[]>([]);
	const [loading, setLoading] = useState(true);
	const [error, setError] = useState<string>();

	useEffect(() => {
		fetch("/books/api/provenance")
			.then((response) => {
				if (!response.ok) throw new Error("Failed to load provenance records");
				return response.json();
			})
			.then((data) => setRecords(data))
			.catch(() =>
				setError("Unable to load provenance records. Please try again."),
			)
			.finally(() => setLoading(false));
	}, []);

	return (
		<ListingTable
			title="Provenance Records"
			records={records}
			columns={columns}
			recordKey={(record) => record.id}
			loading={loading}
			error={error}
		/>
	);
}
