import { useState } from "react";
import { Button } from "@/components/ui/button";
import {
	Dialog,
	DialogContent,
	DialogHeader,
	DialogTitle,
} from "@/components/ui/dialog";

export type RecordAction = {
	label: string;
	endpoint: string;
};

type ActionResult = {
	title: string;
	data?: Record<string, unknown> | string;
	error?: string;
};

export function RecordActions({
	actions,
	onSuccess,
}: {
	actions: RecordAction[];
	onSuccess?: () => void;
}) {
	const [running, setRunning] = useState<string | null>(null);
	const [result, setResult] = useState<ActionResult | null>(null);

	async function execute(action: RecordAction) {
		setRunning(action.endpoint);

		try {
			const response = await fetch(action.endpoint, {
				method: "POST",
			});

			if (!response.ok) {
				throw new Error(`HTTP ${response.status}`);
			}

			setResult({
				title: action.label,
				data: await response.json(),
			});

			onSuccess?.();
		} catch (error) {
			setResult({ title: action.label, error: String(error) });
		} finally {
			setRunning(null);
		}
	}

	return (
		<>
			<div className="flex gap-2">
				{actions.map((action) => (
					<Button
						key={action.endpoint}
						variant="outline"
						disabled={running !== null}
						onClick={() => execute(action)}
					>
						{running === action.endpoint ? "Running..." : action.label}
					</Button>
				))}
			</div>

			<Dialog
				open={result !== null}
				onOpenChange={(open) => {
					if (!open) setResult(null);
				}}
			>
				<DialogContent>
					<DialogHeader>
						<DialogTitle>{result?.title}</DialogTitle>
					</DialogHeader>

					{result?.error ? (
						<p className="text-destructive">{result.error}</p>
					) : typeof result?.data === "string" ? (
						<p className="text-sm">{result.data}</p>
					) : (
						<dl className="grid grid-cols-[1fr_auto] gap-x-6 gap-y-2 text-sm">
							{Object.entries(result?.data ?? {}).map(([key, value]) => (
								<div key={key} className="contents">
									<dt className="text-muted-foreground capitalize">
										{key.replaceAll("_", " ")}
									</dt>
									<dd className="text-right tabular-nums">
										{typeof value === "object"
											? JSON.stringify(value)
											: String(value)}
									</dd>
								</div>
							))}
						</dl>
					)}
				</DialogContent>
			</Dialog>
		</>
	);
}
