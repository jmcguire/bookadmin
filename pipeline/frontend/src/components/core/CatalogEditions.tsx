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
import type { CatalogEditionResponse } from "@/responses";

const columns: ListingColumn<CatalogEditionResponse>[] = [
	{
		id: "id",
		header: "ID",
		width: "10%",
		align: "right",
		sortKey: "id",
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
		width: "60%",
		sortKey: "title",
		cell: (record) => record.title,
	},
	{
		id: "year",
		header: "Year Published",
		width: "15%",
		sortKey: "year_published",
		cell: (record) => record.year_published,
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

export function CatalogEditions() {
	const listing = useListing<CatalogEditionResponse>(
		"/pipeline/api/catalog/editions",
	);

	return (
		<ListingTable
			title="Catalog Edition Records"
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
