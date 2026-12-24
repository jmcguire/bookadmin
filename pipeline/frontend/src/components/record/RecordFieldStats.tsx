import { Fragment } from "react";
import { RecordField } from "./RecordField";

export function RecordFieldStats({
	label,
	stats,
}: {
	label: string;
	stats: Record<string, number>;
}) {
	return (
		<RecordField label={label} fullWidth>
			<div className="grid w-fit grid-cols-[auto_auto] gap-x-8 gap-y-1.5 text-xs">
				{Object.entries(stats).map(([key, value]) => (
					<Fragment key={key}>
						<span className="font-mono text-muted-foreground">{key}</span>
						<span className="text-right tabular-nums">
							{value.toLocaleString()}
						</span>
					</Fragment>
				))}
			</div>
		</RecordField>
	);
}
