import { CheckCircle } from "lucide-react";
import { RecordField } from "./RecordField";

export function RecordFieldStatus({
	label,
	yes,
	no,
	check,
}: {
	label: string;
	yes: string;
	no: string;
	check: boolean;
}) {
	return (
		<RecordField label={label}>
			{check ? (
				<span className="inline-flex items-center gap-1.5 rounded-md bg-primary/10 px-2 py-0.5 text-xs font-medium text-primary">
					<CheckCircle aria-hidden="true" className="size-3.5" />
					{yes}
				</span>
			) : (
				<span className="text-muted-foreground">{no}</span>
			)}
		</RecordField>
	);
}
