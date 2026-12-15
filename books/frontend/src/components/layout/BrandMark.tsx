export function BrandMark() {
	return (
		<span className="flex h-5 w-5 items-end gap-0.5" aria-hidden="true">
			<span className="h-4 w-1 rounded-xs bg-foreground" />
			<span className="h-5 w-1 rounded-xs bg-spot-amber" />
			<span className="h-4 w-1 origin-bottom -rotate-12 rounded-xs bg-spot-rose" />
		</span>
	);
}
