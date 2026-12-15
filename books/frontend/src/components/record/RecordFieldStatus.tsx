import { StatusDot } from "@/components/ui/status-dot";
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
			<StatusDot tone={check ? "success" : "neutral"}>
				{check ? yes : no}
			</StatusDot>
		</RecordField>
	);
}
