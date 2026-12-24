import countries from "i18n-iso-countries";
import en from "i18n-iso-countries/langs/en.json";
import { useEffect, useState } from "react";
import { useParams } from "react-router";
import { ContributionList } from "@/components/record/ContributionList";
import { RecordActions } from "@/components/record/RecordActions";
import { RecordField } from "@/components/record/RecordField";
import { RecordLayout } from "@/components/record/RecordLayout";
import { RecordSection } from "@/components/record/RecordSection";
import { RelatedRecords } from "@/components/record/RelatedRecords";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import type { CatalogAuthorDetailResponse } from "@/responses";

countries.registerLocale(en);

export function CatalogAuthor() {
	const { id } = useParams();
	const [record, setRecord] = useState<CatalogAuthorDetailResponse>();
	const [refresh, setRefresh] = useState(0);

	useEffect(() => {
		fetch(`/pipeline/api/catalog/authors/${id}`)
			.then((response) => response.json())
			.then((data) => setRecord(data))
			.catch((error) => console.log(error));
	}, [id, refresh]);

	if (!record) return <p>Loading...</p>;

	const inputs = (
		<RelatedRecords
			title="Source records"
			viewAllHref={`/processed?catalog_id=${record.id}&catalog_type=author`}
			records={record.processed_records.map((processed) => ({
				id: processed.id,
				name: processed.record_title,
				href: `/processed/author/${processed.id}`,
				type: "Processed author",
			}))}
		/>
	);

	const actions = (
		<RecordActions
			actions={[
				{
					label: "Decide Record",
					endpoint: `/pipeline/api/catalog/authors/${id}:decide`,
				},
			]}
			onSuccess={() => setRefresh((n) => n + 1)}
		/>
	);

	return (
		<RecordLayout
			type="Catalog author"
			name={record.print_name}
			id={record.id}
			inputs={inputs}
			actions={actions}
		>
			<Tabs key={id} defaultValue="details">
				<TabsList aria-label="Author sections">
					<TabsTrigger value="details">Details</TabsTrigger>
					<TabsTrigger value="works">
						Works{" "}
						<span className="text-xs tabular-nums text-muted-foreground">
							{record.work_contributions.length}
						</span>
					</TabsTrigger>
					<TabsTrigger value="editions">
						Editions{" "}
						<span className="text-xs tabular-nums text-muted-foreground">
							{record.edition_contributions.length}
						</span>
					</TabsTrigger>
				</TabsList>
				<TabsContent value="details">
					<RecordSection title="Personal information">
						<RecordField label="Given name">{record.given_name}</RecordField>
						<RecordField label="Family name">{record.family_name}</RecordField>
						<RecordField label="Sort name">{record.sort_name}</RecordField>
						<RecordField label="Print name">{record.print_name}</RecordField>
						<RecordField label="Birthday">{record.birthday}</RecordField>
						<RecordField label="Birth year">{record.birthyear}</RecordField>
						<RecordField label="Deathday">{record.deathday}</RecordField>
						<RecordField label="Death year">{record.deathyear}</RecordField>
						<RecordField label="Century active">
							{record.century_active}
						</RecordField>
						<RecordField label="Nationalities">
							{record.nationalities.length > 0 ? (
								record.nationalities.map((nation) => (
									<span key={nation}>{countries.getName(nation, "en")}</span>
								))
							) : (
								<span className="text-muted-foreground">—</span>
							)}
						</RecordField>
						<RecordField label="Biography" fullWidth>
							{record.bio}
						</RecordField>
					</RecordSection>
				</TabsContent>
				<TabsContent value="works">
					<ContributionList records={record.work_contributions} type="works" />
				</TabsContent>
				<TabsContent value="editions">
					<ContributionList
						records={record.edition_contributions}
						type="editions"
					/>
				</TabsContent>
			</Tabs>
		</RecordLayout>
	);
}
