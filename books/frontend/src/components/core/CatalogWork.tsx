import { useEffect, useState } from "react";
import { useParams } from "react-router";
import { ContributionList } from "@/components/record/ContributionList";
import { RecordContributors } from "@/components/record/RecordContributors";
import { RecordField } from "@/components/record/RecordField";
import { RecordLayout } from "@/components/record/RecordLayout";
import { RecordSection } from "@/components/record/RecordSection";
import { RelatedRecords } from "@/components/record/RelatedRecords";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import type { CatalogWorkDetailResponse } from "@/responses";

export function CatalogWork() {
	const { id } = useParams();
	const [record, setRecord] = useState<CatalogWorkDetailResponse>();

	useEffect(() => {
		fetch(`/books/api/catalog/works/${id}`)
			.then((response) => response.json())
			.then((data) => setRecord(data))
			.catch((error) => console.log(error));
	}, [id]);

	if (!record) {
		return <p>Loading...</p>;
	}

	const inputs = (
		<RelatedRecords
			title="Source records"
			viewAllHref={`/processed?catalog_id=${record.id}&catalog_type=work`}
			records={record.processed_records.map((processed) => ({
				id: processed.id,
				name: processed.record_title,
				href: `/processed/work/${processed.id}`,
				type: "Processed work",
			}))}
		/>
	);
	const outputs = null;
	const actions = null;

	return (
		<RecordLayout
			type="Catalog Work"
			name={record.title}
			id={record.id}
			subtitle={null}
			actions={actions}
			inputs={inputs}
			outputs={outputs}
		>
			<Tabs key={id} defaultValue="details">
				<TabsList aria-label="Author sections">
					<TabsTrigger value="details">Details</TabsTrigger>
					<TabsTrigger value="editions">
						Editions{" "}
						<span className="text-xs tabular-nums text-muted-foreground">
							{record.editions.length}
						</span>
					</TabsTrigger>
				</TabsList>
				<TabsContent value="details">
					<RecordSection>
						<RecordField label="ID">{record.id}</RecordField>
						<RecordField label="Title">{record.title}</RecordField>
						<RecordContributors
							contributors={record.contributors}
							label="Contributors"
							type="authors"
						/>
						<RecordField label="Description" fullWidth>
							{record.description}
						</RecordField>
						<RecordField label="First Published Date">
							{record.first_published_date}
						</RecordField>
						<RecordField label="First Published Year">
							{record.first_published_year}
						</RecordField>
						<RecordField label="First Published Century">
							{record.first_published_century}
						</RecordField>
					</RecordSection>
				</TabsContent>
				<TabsContent value="editions">
					<ContributionList records={record.editions} type="editions" />
				</TabsContent>
			</Tabs>
		</RecordLayout>
	);
}
