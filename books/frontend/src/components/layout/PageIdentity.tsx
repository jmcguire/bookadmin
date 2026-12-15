import { usePageAppearance } from "./usePageAppearance";

export function PageIcon() {
	const appearance = usePageAppearance();
	const Icon = appearance.icon;
	return (
		<span
			className={`flex size-11 shrink-0 items-center justify-center rounded-xl ${appearance.tile}`}
		>
			<Icon className="size-5" aria-hidden="true" />
		</span>
	);
}
