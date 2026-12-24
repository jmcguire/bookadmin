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
import type { CatalogWorkResponse } from "@/responses";

const columns: ListingColumn<CatalogWorkResponse>[] = [
	{
		id: "id",
		header: "ID",
		width: "10%",
		align: "right",
		sortKey: "id",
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
		width: "60%",
		sortKey: "title",
		cell: (record) => record.title,
	},
	{
		id: "year",
		header: "First Published",
		width: "15%",
		sortKey: "first_published_year",
		cell: (record) =>
			record.first_published_date
				? record.first_published_date
				: record.first_published_year
					? record.first_published_year
					: record.first_published_century
						? `${record.first_published_century} century`
						: "unknown",
	},
	{
		id: "sources",
		header: "Sources",
		width: "15%",
		sortKey: "num_sources",
		cell: (record) => record.num_sources ?? "—",
	},
];

const filters: ListingFilter[] = [
	{
		name: "q",
		placeholder: "Search...",
	},
];

export function CatalogWorks() {
	const listing = useListing<CatalogWorkResponse>(
		"/pipeline/api/catalog/works",
	);

	return (
		<ListingTable
			title="Catalog Work Records"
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
