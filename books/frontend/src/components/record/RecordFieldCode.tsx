import { useState } from "react";
import { Button } from "@/components/ui/button";
import { RecordField } from "./RecordField";

function formatValue(value: unknown): string {
	if (typeof value === "string") {
		try {
			return JSON.stringify(JSON.parse(value), null, 2);
		} catch {
			return value;
		}
	}
	return JSON.stringify(value, null, 2) ?? "";
}

export function RecordFieldCode({
	label,
	value,
	maxLines = 10,
}: {
	label: string;
	value: unknown;
	maxLines?: number;
}) {
	const [expanded, setExpanded] = useState(false);

	const text = formatValue(value);
	const lines = text.split(/\r?\n/);
	const expandable = lines.length > maxLines;

	return (
		<RecordField label={label} fullWidth>
			<pre className="overflow-x-auto rounded-md bg-muted p-3 font-mono text-xs leading-relaxed">
				{expanded ? text : lines.slice(0, maxLines).join("\n")}
			</pre>
			{expandable && (
				<Button
					variant="ghost"
					size="sm"
					onClick={() => setExpanded(!expanded)}
				>
					{expanded
						? "Collapse"
						: `Expand (${lines.length - maxLines} more lines)`}
				</Button>
			)}
		</RecordField>
	);
}
