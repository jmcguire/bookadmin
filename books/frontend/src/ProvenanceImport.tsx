import {
	Card,
	CardContent,
	CardDescription,
	CardFooter,
	CardHeader,
	CardTitle,
} from "@/components/ui/card";

export function ProvenanceImport() {
	return (
		<Card className="w-full max-w-sm">
			<CardHeader>
				<CardTitle>title</CardTitle>
				<CardDescription>desc</CardDescription>
			</CardHeader>
			<CardContent>body</CardContent>
			<CardFooter className="flex-col gap-2">footer</CardFooter>
		</Card>
	);
}
