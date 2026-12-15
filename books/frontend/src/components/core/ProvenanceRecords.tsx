import { Link } from "react-router";
import {
	type ListingFilter,
	ListingFilters,
} from "@/components/listing/ListingFilters";
import { ListingPagination } from "@/components/listing/ListingPagination";
import {
	type ListingColumn,
	ListingTable,
} from "@/components/listing/ListingTable";
import { useListing } from "@/components/listing/useListing";
import type { ProvenanceRecordResponse } from "@/responses";

const columns: ListingColumn<ProvenanceRecordResponse>[] = [
	{
		id: "id",
		header: "ID",
		width: "10%",
		align: "right",
		sortKey: "id",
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
		sortKey: "record_type",
		cell: (record) => record.record_type,
	},
	{
		id: "external_id",
		header: "External ID",
		width: "40%",
		sortKey: "external_id",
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

const filters: ListingFilter[] = [
	{
		name: "q",
		placeholder: "Search...",
	},
	{
		name: "record_type",
		placeholder: "All record types",
		options: [
			{ value: "author", label: "Author" },
			{ value: "edition", label: "Edition" },
			{ value: "work", label: "Work" },
			{ value: "product", label: "Product" },
		],
	},
];

export function ProvenanceRecords() {
	const listing = useListing<ProvenanceRecordResponse>("/books/api/provenance");

	return (
		<ListingTable
			title="Provenance Records"
			records={listing.data.items}
			columns={columns}
			recordKey={(record) => record.id}
			totalCount={listing.data.count}
			loading={listing.loading}
			error={listing.error}
			sort={listing.sort}
			onSort={listing.setSorting}
			pagination={
				<ListingPagination
					count={listing.data.count}
					limit={listing.limit}
					offset={listing.offset}
					onChange={listing.setPagination}
				/>
			}
			toolbar={
				<ListingFilters
					filters={filters}
					params={listing.params}
					onApply={listing.setFilters}
				/>
			}
		/>
	);
}
