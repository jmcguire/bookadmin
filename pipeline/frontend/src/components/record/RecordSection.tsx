import type { ReactNode } from "react";
import { usePageAppearance } from "@/components/layout/usePageAppearance";

export function RecordSection({
	title,
	children,
}: {
	title?: string;
	children: ReactNode;
}) {
	const appearance = usePageAppearance();
	return (
		<section className="min-w-0 space-y-5">
			{title && (
				<h2
					className={`text-sm font-semibold tracking-tight ${appearance.text}`}
				>
					{title}
				</h2>
			)}
			<dl className="grid grid-cols-2 gap-x-8 gap-y-5">{children}</dl>
		</section>
	);
}
