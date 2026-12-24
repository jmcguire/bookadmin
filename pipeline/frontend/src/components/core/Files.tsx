import { filesize } from "filesize";
import { Link } from "react-router";
import { ListingPagination } from "@/components/listing/ListingPagination";
import {
	type ListingColumn,
	ListingTable,
} from "@/components/listing/ListingTable";
import { useListing } from "@/components/listing/useListing";
import { StatusDot } from "@/components/ui/status-dot";
import type { FileResponse } from "@/responses";

const columns: ListingColumn<FileResponse>[] = [
	{
		id: "provider",
		header: "Provider",
		width: "21%",
		cell: (file) => file.provider,
	},
	{
		id: "file",
		header: "File",
		width: "46%",
		cell: (file) => (
			<Link
				to={`/files/${encodeURIComponent(file.provider)}/${encodeURIComponent(file.file)}`}
				className="after:absolute after:inset-0"
			>
				{file.file}
			</Link>
		),
	},
	{
		id: "size",
		header: "Size",
		width: "15%",
		align: "right",
		cell: (file) => (
			<span className="tabular-nums">{filesize(file.size, { round: 0 })}</span>
		),
	},
	{
		id: "status",
		header: "Status",
		width: "18%",
		align: "right",
		cell: (file) => (
			<StatusDot tone={file.imp ? "success" : "neutral"}>
				{file.imp ? "Imported" : "Not imported"}
			</StatusDot>
		),
	},
];

export function Files() {
	const listing = useListing<FileResponse>("/pipeline/api/files");

	return (
		<ListingTable
			title="Files"
			records={listing.data.items}
			columns={columns}
			recordKey={(file) => `${file.provider}/${file.file}`}
			totalCount={listing.data.count}
			loading={listing.loading}
			error={listing.error}
			pagination={
				<ListingPagination
					count={listing.data.count}
					limit={listing.limit}
					offset={listing.offset}
					onChange={listing.setPagination}
				/>
			}
		/>
	);
}
