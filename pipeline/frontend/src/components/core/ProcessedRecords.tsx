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
import { StatusDot } from "@/components/ui/status-dot";
import type { ProcessedRecordResponse } from "@/responses";

const columns: ListingColumn<ProcessedRecordResponse>[] = [
	{
		id: "id",
		header: "ID",
		width: "10%",
		align: "right",
		sortKey: "id",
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
		sortKey: "type",
		cell: (record) => record.type,
	},
	{
		id: "record_title",
		header: "Title",
		width: "50%",
		sortKey: "record_title",
		cell: (record) => record.record_title,
	},
	{
		id: "status",
		header: "Status",
		width: "20%",
		align: "right",
		cell: (record) => (
			<StatusDot tone={record.is_identified ? "success" : "neutral"}>
				{record.is_identified ? "Identified" : "Not identified"}
			</StatusDot>
		),
	},
];

const filters: ListingFilter[] = [
	{
		name: "q",
		placeholder: "Search...",
	},
	{
		name: "type",
		placeholder: "All types",
		options: [
			{ value: "author", label: "Author" },
			{ value: "edition", label: "Edition" },
			{ value: "work", label: "Work" },
		],
	},
];

export function ProcessedRecords() {
	const listing = useListing<ProcessedRecordResponse>(
		"/pipeline/api/processed",
	);

	return (
		<ListingTable
			title="Processed Records"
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
