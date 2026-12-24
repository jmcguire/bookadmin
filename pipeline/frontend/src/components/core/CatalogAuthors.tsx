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
import type { CatalogAuthorResponse } from "@/responses";

const columns: ListingColumn<CatalogAuthorResponse>[] = [
	{
		id: "id",
		header: "ID",
		width: "10%",
		align: "right",
		sortKey: "id",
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
		width: "60%",
		sortKey: "sort_name",
		cell: (record) => record.sort_name,
	},
	{
		id: "birth",
		header: "Birth",
		width: "15%",
		sortKey: "birthyear",
		cell: (record) =>
			record.birthday
				? record.birthday
				: record.birthyear
					? record.birthyear
					: record.century_active
						? `${record.century_active} century`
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

export function CatalogAuthors() {
	const listing = useListing<CatalogAuthorResponse>(
		"/pipeline/api/catalog/authors",
	);

	return (
		<ListingTable
			title="Catalog Author Records"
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
