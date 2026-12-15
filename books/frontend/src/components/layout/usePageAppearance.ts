import {
	BookCopy,
	BookOpen,
	Download,
	File,
	GitBranch,
	Library,
	UsersRound,
	Workflow,
} from "lucide-react";
import { useLocation } from "react-router";

const appearances = {
	files: {
		icon: File,
		tile: "bg-spot-amber/10 text-spot-amber",
		text: "text-spot-amber",
	},
	imports: {
		icon: Download,
		tile: "bg-spot-teal/10 text-spot-teal",
		text: "text-spot-teal",
	},
	provenance: {
		icon: GitBranch,
		tile: "bg-spot-violet/10 text-spot-violet",
		text: "text-spot-violet",
	},
	processed: {
		icon: Workflow,
		tile: "bg-spot-blue/10 text-spot-blue",
		text: "text-spot-blue",
	},
	authors: {
		icon: UsersRound,
		tile: "bg-spot-rose/10 text-spot-rose",
		text: "text-spot-rose",
	},
	works: {
		icon: BookOpen,
		tile: "bg-spot-amber/10 text-spot-amber",
		text: "text-spot-amber",
	},
	editions: {
		icon: BookCopy,
		tile: "bg-spot-teal/10 text-spot-teal",
		text: "text-spot-teal",
	},
	catalog: {
		icon: Library,
		tile: "bg-spot-rose/10 text-spot-rose",
		text: "text-spot-rose",
	},
};

export function usePageAppearance() {
	const { pathname } = useLocation();
	const [, stage, category] = pathname.split("/");
	const key = stage === "catalog" && category ? category : stage;
	return appearances[key as keyof typeof appearances] ?? appearances.catalog;
}
