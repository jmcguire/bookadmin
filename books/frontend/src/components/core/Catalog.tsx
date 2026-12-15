import { BookCopy, BookOpen, UsersRound } from "lucide-react";
import { Link } from "react-router";
import { PageIcon } from "@/components/layout/PageIdentity";

const categories = [
	{
		name: "Authors",
		href: "/catalog/authors",
		icon: UsersRound,
		color: "bg-spot-rose/10 text-spot-rose",
		description: "People and their work and edition contributions.",
	},
	{
		name: "Works",
		href: "/catalog/works",
		icon: BookOpen,
		color: "bg-spot-amber/10 text-spot-amber",
		description: "Works, contributors, and publication details.",
	},
	{
		name: "Editions",
		href: "/catalog/editions",
		icon: BookCopy,
		color: "bg-spot-teal/10 text-spot-teal",
		description: "Published editions and their contributors.",
	},
];
export function Catalog() {
	return (
		<section className="space-y-8">
			<header className="flex items-center gap-4">
				<PageIcon />
				<h1 className="text-3xl font-semibold tracking-tight text-foreground">
					Catalog
				</h1>
			</header>
			<ul className="grid grid-cols-3 gap-6">
				{categories.map((category) => (
					<li key={category.href}>
						<Link
							to={category.href}
							className="group flex h-full items-start gap-4 rounded-xl bg-card p-6 ring-1 ring-border transition-colors hover:ring-muted-foreground/40 focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-ring"
						>
							<span
								className={`flex size-10 shrink-0 items-center justify-center rounded-lg ${category.color}`}
							>
								<category.icon aria-hidden="true" className="size-5" />
							</span>
							<div>
								<h2 className="font-medium text-foreground group-hover:underline">
									{category.name}
								</h2>
								<p className="mt-2 text-sm leading-relaxed text-muted-foreground">
									{category.description}
								</p>
							</div>
						</Link>
					</li>
				))}
			</ul>
		</section>
	);
}
