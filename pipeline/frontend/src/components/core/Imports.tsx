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
import {
	formattedDate,
	getFinalFilename,
	type ImportResponse,
} from "@/responses";

const columns: ListingColumn<ImportResponse>[] = [
	{
		id: "id",
		header: "ID",
		width: "10%",
		align: "right",
		sortKey: "id",
		cell: (imp) => (
			<span className="font-mono tabular-nums text-muted-foreground">
				#{imp.id}
			</span>
		),
	},
	{
		id: "provider",
		header: "Provider",
		width: "20%",
		sortKey: "provider",
		cell: (imp) => imp.provider,
	},
	{
		id: "filename",
		header: "Filename",
		width: "50%",
		sortKey: "filename",
		cell: (imp) => (
			<Link
				to={`/imports/${imp.id}`}
				className="after:absolute after:inset-0 font-medium"
			>
				{getFinalFilename(imp.filename)}
			</Link>
		),
	},
	{
		id: "date",
		header: "Imported on",
		width: "20%",
		align: "right",
		sortKey: "imported_on",
		cell: (imp) => <span className="tabular-nums">{formattedDate(imp)}</span>,
	},
];

const filters: ListingFilter[] = [
	{
		name: "q",
		placeholder: "Search...",
	},
	{
		name: "provider",
		placeholder: "All providers",
		options: [
			{ value: "openlibrary", label: "OpenLibrary" },
			{ value: "onix", label: "ONIX" },
		],
	},
];

export function Imports() {
	const listing = useListing<ImportResponse>("/pipeline/api/imports");

	return (
		<ListingTable
			title="Imports"
			records={listing.data.items}
			columns={columns}
			recordKey={(imp) => imp.id}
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
