import { Fragment } from "react";
import { ArrowRight } from "lucide-react";
import { NavLink } from "react-router";
import {
	Breadcrumb,
	BreadcrumbItem,
	BreadcrumbLink,
	BreadcrumbList,
	BreadcrumbSeparator,
} from "@/components/ui/breadcrumb";

export function MenuCrumb() {
	const menuChoices = [
		{ name: "files", title: "Files" },
		{ name: "imports", title: "Imports" },
		{ name: "provenance", title: "Provenance" },
		{ name: "processed", title: "Processed" },
		{ name: "mapping", title: "Identity Mapping" },
		{ name: "catalog", title: "Catalog" },
	];

	return (
		<Breadcrumb aria-label="Pipeline" className="w-[960px] shrink-0">
			<BreadcrumbList className="justify-between">
				{menuChoices.map((menuChoice, index, array) => (
					<Fragment key={menuChoice.name}>
						<BreadcrumbItem>
							<BreadcrumbLink
                                className="rounded-md px-3 py-2 text-sm font-medium text-muted-foreground transition-colors hover:bg-muted/50 hover:text-foreground aria-[current=location]:bg-muted aria-[current=location]:text-foreground focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ring"
								render={
									<NavLink
										to={`/${menuChoice.name}`}
										aria-current="location"
									/>
								}
							>
								{menuChoice.title}
							</BreadcrumbLink>
						</BreadcrumbItem>
						{index !== array.length - 1 && <BreadcrumbSeparator className="text-muted-foreground/60"><ArrowRight aria-hidden="true" /></BreadcrumbSeparator>}
					</Fragment>
				))}
			</BreadcrumbList>
		</Breadcrumb>
	);
}
