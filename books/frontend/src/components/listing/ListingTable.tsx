import { PageIcon } from "@/components/layout/PageIdentity";
import { RelationshipFilterNotice } from "./RelationshipFilterNotice";
import { ArrowDown, ArrowUp, ArrowUpDown } from "lucide-react";
import type { Key, ReactNode } from "react";
import {
	Table,
	TableBody,
	TableCell,
	TableHead,
	TableHeader,
	TableRow,
} from "@/components/ui/table";

export type ListingColumn<T> = {
	id: string;
	header: string;
	cell: (record: T) => ReactNode;
	width?: string;
	align?: "left" | "right";
	sortKey?: string;
};

type ListingTableProps<T> = {
	title: string;
	records: T[];
	columns: ListingColumn<T>[];
	recordKey: (record: T) => Key;
	totalCount?: number;
	pagination?: ReactNode;
	loading?: boolean;
	error?: string;
	sort?: string;
	onSort?: (sortKey: string) => void;
	toolbar?: ReactNode;
};

export function ListingTable<T>({
	title,
	records,
	columns,
	recordKey,
	totalCount = records.length,
	pagination,
	loading = false,
	error,
	sort,
	onSort,
	toolbar,
}: ListingTableProps<T>) {
	return (
		<section
			className="w-[1040px] shrink-0 space-y-6"
			aria-label={title}
			aria-busy={loading}
		>
			<header className="flex items-baseline justify-between gap-6">
				<div className="flex items-center gap-4">
					<PageIcon />
					<h1 className="text-3xl font-semibold tracking-tight text-foreground">
						{title}
					</h1>
				</div>
				<p
					className="text-sm tabular-nums text-muted-foreground"
					aria-live="polite"
				>
					{loading
						? "Loading…"
						: error
							? "Count unavailable"
							: `${totalCount.toLocaleString()} ${totalCount === 1 ? "record" : "records"}`}
				</p>
			</header>

			<RelationshipFilterNotice />
			{toolbar}

			<Table className="table-fixed" aria-label={title}>
				<TableHeader className="bg-muted/70 [&_tr]:border-0">
					<TableRow className="hover:bg-transparent">
						{columns.map((column) => (
							<TableHead
								key={column.id}
								scope="col"
								style={{ width: column.width, textAlign: column.align }}
								aria-sort={
									sort &&
									column.sortKey &&
									sort.replace(/^-/, "") === column.sortKey
										? sort.startsWith("-")
											? "descending"
											: "ascending"
										: undefined
								}
								className="h-11 text-xs font-medium normal-case tracking-normal text-muted-foreground"
							>
								{column.sortKey && onSort ? (
									<button
										type="button"
										className="inline-flex cursor-pointer items-center gap-1.5 hover:text-foreground"
										onClick={() => onSort(column.sortKey!)}
									>
										{column.header}
										{sort === column.sortKey ? (
											<ArrowUp className="size-3.5" />
										) : sort === `-${column.sortKey}` ? (
											<ArrowDown className="size-3.5" />
										) : (
											<ArrowUpDown className="size-3.5 opacity-40" />
										)}
									</button>
								) : (
									column.header
								)}
							</TableHead>
						))}
					</TableRow>
				</TableHeader>
				<TableBody className="[&_tr:nth-child(even):not(:hover)]:bg-transparent!">
					{error || loading || records.length === 0 ? (
						<TableRow className="hover:bg-transparent">
							<TableCell
								colSpan={columns.length}
								className="py-12 text-center text-muted-foreground"
							>
								{error ? (
									<span role="alert">{error}</span>
								) : loading ? (
									"Loading records…"
								) : (
									"No records found."
								)}
							</TableCell>
						</TableRow>
					) : (
						records.map((record) => (
							<TableRow
								key={recordKey(record)}
								className="relative hover:bg-card"
							>
								{columns.map((column) => (
									<TableCell
										key={column.id}
										style={{ textAlign: column.align }}
										className="py-3.5 whitespace-normal break-words text-sm text-body [&_a]:font-medium [&_a]:text-link [&_a]:underline-offset-4 [&_a:hover]:underline [&_a:focus-visible]:outline-2 [&_a:focus-visible]:outline-offset-4 [&_a:focus-visible]:outline-ring"
									>
										{column.cell(record)}
									</TableCell>
								))}
							</TableRow>
						))
					)}
				</TableBody>
			</Table>
			{pagination && (
				<nav
					aria-label={`${title} pagination`}
					className="flex items-center justify-end gap-3"
				>
					{pagination}
				</nav>
			)}
		</section>
	);
}
