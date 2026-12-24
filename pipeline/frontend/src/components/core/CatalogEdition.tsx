import { iso6393 } from "iso-639-3";
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router";
import { RecordActions } from "@/components/record/RecordActions";
import { RecordContributors } from "@/components/record/RecordContributors";
import { RecordField } from "@/components/record/RecordField";
import { RecordLayout } from "@/components/record/RecordLayout";
import { RecordSection } from "@/components/record/RecordSection";
import { RelatedRecords } from "@/components/record/RelatedRecords";
import type { CatalogEditionDetailResponse } from "@/responses";

const languages = new Map(iso6393.map((lang) => [lang.iso6393, lang.name]));

export function CatalogEdition() {
	const { id } = useParams();
	const [record, setRecord] = useState<CatalogEditionDetailResponse>();
	const [refresh, setRefresh] = useState(0);

	useEffect(() => {
		fetch(`/pipeline/api/catalog/editions/${id}`)
			.then((response) => response.json())
			.then((data) => setRecord(data))
			.catch((error) => console.log(error));
	}, [id, refresh]);

	if (!record) {
		return <p>Loading...</p>;
	}

	const inputs = (
		<RelatedRecords
			title="Source records"
			viewAllHref={`/processed?catalog_id=${record.id}&catalog_type=edition`}
			records={record.processed_records.map((processed) => ({
				id: processed.id,
				name: processed.record_title,
				href: `/processed/edition/${processed.id}`,
				type: "Processed edition",
			}))}
		/>
	);

	const actions = (
		<RecordActions
			actions={[
				{
					label: "Decide Record",
					endpoint: `/pipeline/api/catalog/editions/${id}:decide`,
				},
			]}
			onSuccess={() => setRefresh((n) => n + 1)}
		/>
	);

	return (
		<RecordLayout
			type="Catalog Edition"
			name={record.title}
			id={record.id}
			actions={actions}
			inputs={inputs}
		>
			<RecordSection title="Details">
				<RecordField label="ID">{record.id}</RecordField>
				<RecordField label="Title">{record.title}</RecordField>
				<RecordField label="Subtitle">{record.subtitle}</RecordField>
				<RecordContributors
					contributors={record.contributors}
					label="Contributors"
					type="authors"
				/>
				<RecordField label="Description" fullWidth>
					{record.description}
				</RecordField>
				<RecordField label="Year Published">
					{record.year_published}
				</RecordField>
				<RecordField label="Pages">{record.pages}</RecordField>
				<RecordField label="Languages">
					{record.langs.length > 0 ? (
						record.langs.map((lang) => (
							<span key={lang}>{languages.get(lang) ?? lang}</span>
						))
					) : (
						<span className="text-muted-foreground">—</span>
					)}
				</RecordField>
				<RecordField label="Work">
					{record.work ? (
						<Link
							to={`/catalog/works/${record.work.id}`}
							className="hover:underline"
						>
							{record.work.title}
						</Link>
					) : (
						<span className="text-muted-foreground">—</span>
					)}
				</RecordField>
			</RecordSection>
		</RecordLayout>
	);
}
