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
		<RecordField label={label}>
			<div className="grid w-fit grid-cols-[auto_auto] gap-x-6 gap-y-1 text-sm">
				{Object.entries(stats).map(([key, value]) => (
					<Fragment key={key}>
						<span className="text-muted-foreground">{key}</span>
						<span className="text-right tabular-nums">{value}</span>
					</Fragment>
				))}
			</div>
		</RecordField>
	);
}
