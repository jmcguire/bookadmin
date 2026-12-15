import {
	ChevronLeft,
	ChevronRight,
	ChevronsLeft,
	ChevronsRight,
} from "lucide-react";
import { Button } from "@/components/ui/button";

type ListingPaginationProps = {
	count: number;
	limit: number;
	offset: number;
	onChange: (limit: number, offset: number) => void;
};

export function ListingPagination({
	count,
	limit,
	offset,
	onChange,
}: ListingPaginationProps) {
	const page = Math.floor(offset / limit) + 1;
	const pages = Math.max(1, Math.ceil(count / limit));

	return (
		<div className="flex items-center gap-3 text-sm">
			<span className="px-2 tabular-nums text-muted-foreground">
				Page {page} of {pages}
			</span>
			<div className="flex gap-1">
				<Button
					variant="outline"
					size="icon-sm"
					aria-label="First page"
					disabled={page <= 1}
					onClick={() => onChange(limit, 0)}
				>
					<ChevronsLeft />
				</Button>
				<Button
					variant="outline"
					size="icon-sm"
					aria-label="Previous page"
					disabled={page <= 1}
					onClick={() => onChange(limit, Math.max(0, offset - limit))}
				>
					<ChevronLeft />
				</Button>
				<Button
					variant="outline"
					size="icon-sm"
					aria-label="Next page"
					disabled={page >= pages}
					onClick={() => onChange(limit, offset + limit)}
				>
					<ChevronRight />
				</Button>
				<Button
					variant="outline"
					size="icon-sm"
					aria-label="Last page"
					disabled={page >= pages}
					onClick={() => onChange(limit, (pages - 1) * limit)}
				>
					<ChevronsRight />
				</Button>
			</div>
		</div>
	);
}
