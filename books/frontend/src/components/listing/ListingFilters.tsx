import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

export type ListingFilter = {
	name: string;
	placeholder: string;
	options?: { value: string; label: string }[];
};

export function ListingFilters({
	filters,
	params,
	onApply,
}: {
	filters: ListingFilter[];
	params: URLSearchParams;
	onApply: (filters: Record<string, string>) => void;
}) {
	return (
		<form
			key={JSON.stringify(filters.map((f) => params.get(f.name)))}
			className="flex flex-wrap items-center gap-2 justify-end"
			onSubmit={(e) => {
				e.preventDefault();

				const data = new FormData(e.currentTarget);
				const values = Object.fromEntries(
					filters.map((f) => [f.name, String(data.get(f.name) ?? "")]),
				);

				onApply(values);
			}}
		>
			{filters.map((filter) =>
				filter.options ? (
					<select
						key={filter.name}
						name={filter.name}
						aria-label={filter.placeholder}
						defaultValue={params.get(filter.name) ?? ""}
						className="h-9 rounded-md border bg-card px-3 text-sm"
					>
						<option value="">{filter.placeholder}</option>
						{filter.options.map((option) => (
							<option key={option.value} value={option.value}>
								{option.label}
							</option>
						))}
					</select>
				) : (
					<Input
						key={filter.name}
						name={filter.name}
						type="text"
						placeholder={filter.placeholder}
						aria-label={filter.placeholder}
						defaultValue={params.get(filter.name) ?? ""}
						className={filter.name === "q" ? "w-64" : "w-32"}
					/>
				),
			)}

			<Button type="submit" variant="outline">
				Apply
			</Button>
			<Button
				type="button"
				variant="ghost"
				onClick={(e) => {
					e.currentTarget.form?.reset();
					onApply(Object.fromEntries(filters.map((f) => [f.name, ""])));
				}}
			>
				Clear
			</Button>
		</form>
	);
}
